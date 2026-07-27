"""Parallel analysis executor — runs all registered departments concurrently.

The :class:`AnalysisExecutor` is responsible for:

1. Retrieving all departments from the :class:`~core.intelligence.analysis.registry.AnalysisRegistry`.
2. Launching every department concurrently via :func:`asyncio.gather` with
   ``return_exceptions=True`` — a single department failure never stops others.
3. Enforcing per-department timeouts via :func:`asyncio.wait_for`.
4. Separating successful :class:`~core.intelligence.analysis.result.DepartmentDecision`
   objects from failed department records.
5. Returning a fully typed :class:`~core.intelligence.analysis.result.ExecutionReport`
   with per-department timing, successes, and failures.

No business logic lives here.  The executor only runs, collects, and reports.
All weighting, conflict detection, and decision-making lives in the
:class:`~core.intelligence.analysis.institutional_decision_engine.InstitutionalDecisionEngine`.

Usage::

    registry = AnalysisRegistry()
    registry.register(MacroAnalysisDepartment())
    registry.register(CentralBankAnalysisDepartment())

    executor = AnalysisExecutor(registry=registry, timeout_seconds=30.0)
    report = await executor.execute(context)
"""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime, timezone

from core.intelligence.analysis.exceptions import AnalysisTimeoutError
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.analysis.result import (
    AnalysisMetrics,
    DepartmentDecision,
    ExecutionReport,
    FailedDepartmentRecord,
)
from core.intelligence.context.models import IntelligenceContext

logger = logging.getLogger(__name__)


class AnalysisExecutor:
    """Concurrent analysis executor with failure isolation and telemetry.

    Parameters
    ----------
    registry:
        The populated :class:`AnalysisRegistry` to draw departments from.
    timeout_seconds:
        Per-department timeout.  Departments that exceed this are recorded
        as :class:`FailedDepartmentRecord` with ``error_type='timeout'``.
        Default: ``30.0`` seconds.
    max_concurrent:
        Maximum number of departments to run simultaneously.  ``None`` means
        no limit (all departments run at once).  Default: ``None``.
    """

    def __init__(
        self,
        registry: AnalysisRegistry,
        timeout_seconds: float = 30.0,
        max_concurrent: int | None = None,
    ) -> None:
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive.")
        self._registry = registry
        self._timeout_seconds = timeout_seconds
        self._semaphore = (
            asyncio.Semaphore(max_concurrent) if max_concurrent else None
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def execute(self, context: IntelligenceContext) -> ExecutionReport:
        """Execute all registered departments concurrently.

        Parameters
        ----------
        context:
            The assembled :class:`IntelligenceContext` passed to every department.

        Returns
        -------
        ExecutionReport
            Contains successful :class:`DepartmentDecision` objects, failed
            department records, and full timing telemetry.
        """
        departments = self._registry.list_all()
        started_at = datetime.now(timezone.utc)
        wall_start = time.perf_counter()

        if not departments:
            logger.warning("AnalysisExecutor: no departments registered — returning empty report.")
            return ExecutionReport(
                query=context.query,
                started_at=started_at,
                completed_at=datetime.now(timezone.utc),
                total_duration_ms=0.0,
            )

        logger.info(
            "AnalysisExecutor: starting parallel execution of %d department(s) "
            "(timeout=%.1fs).",
            len(departments),
            self._timeout_seconds,
        )

        # Launch all departments concurrently; exceptions are captured, not raised.
        tasks = [
            self._run_one_department(dept, context)
            for dept in departments
        ]
        raw_results: list[DepartmentDecision | BaseException] = await asyncio.gather(
            *tasks, return_exceptions=True
        )

        wall_end = time.perf_counter()
        completed_at = datetime.now(timezone.utc)
        total_ms = (wall_end - wall_start) * 1000.0

        decisions: list[DepartmentDecision] = []
        failures: list[FailedDepartmentRecord] = []

        for dept, result in zip(departments, raw_results):
            if isinstance(result, DepartmentDecision):
                decisions.append(result)
                logger.info(
                    "AnalysisExecutor: department '%s' succeeded "
                    "(confidence=%.1f, bias=%s).",
                    dept.department_id,
                    result.confidence,
                    result.market_bias.value,
                )
            else:
                # result is a BaseException captured by gather
                error = result if isinstance(result, BaseException) else Exception("unknown")
                error_type = type(error).__name__
                error_msg = str(error)
                failures.append(
                    FailedDepartmentRecord(
                        department_id=dept.department_id,
                        department_name=dept.department_name,
                        error_type=error_type,
                        error_message=error_msg,
                    )
                )
                logger.error(
                    "AnalysisExecutor: department '%s' FAILED — %s: %s",
                    dept.department_id,
                    error_type,
                    error_msg,
                )

        report = ExecutionReport(
            query=context.query,
            started_at=started_at,
            completed_at=completed_at,
            total_duration_ms=round(total_ms, 2),
            decisions=decisions,
            failures=failures,
        )
        logger.info(
            "AnalysisExecutor: completed — %d succeeded, %d failed, %.1fms total.",
            report.success_count,
            report.failure_count,
            total_ms,
        )
        return report

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    async def _run_one_department(
        self,
        dept: "core.intelligence.analysis.base.BaseAnalysisDepartment",  # type: ignore[name-defined]
        context: IntelligenceContext,
    ) -> DepartmentDecision:
        """Run a single department with timeout and optional semaphore throttling."""
        if self._semaphore:
            async with self._semaphore:
                return await self._execute_with_timeout(dept, context)
        return await self._execute_with_timeout(dept, context)

    async def _execute_with_timeout(
        self,
        dept: "core.intelligence.analysis.base.BaseAnalysisDepartment",  # type: ignore[name-defined]
        context: IntelligenceContext,
    ) -> DepartmentDecision:
        """Wrap a department coroutine in asyncio.wait_for for timeout enforcement."""
        dept_start = time.perf_counter()
        try:
            decision: DepartmentDecision = await asyncio.wait_for(
                dept.analyze(context),
                timeout=self._timeout_seconds,
            )
        except asyncio.TimeoutError as exc:
            duration_ms = (time.perf_counter() - dept_start) * 1000.0
            raise AnalysisTimeoutError(dept.department_id, self._timeout_seconds) from exc
        else:
            duration_ms = (time.perf_counter() - dept_start) * 1000.0
            # Attach timing metrics if not already present
            if decision.metrics is None:
                decision = decision.model_copy(
                    update={
                        "metrics": AnalysisMetrics(
                            department_id=dept.department_id,
                            duration_ms=round(duration_ms, 2),
                        )
                    }
                )
            return decision
