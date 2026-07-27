"""Tests for AnalysisExecutor — concurrent execution, failure isolation, timeouts."""

from __future__ import annotations

import asyncio
import time

import pytest
import pytest_asyncio

from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.exceptions import AnalysisTimeoutError
from core.intelligence.analysis.executor import AnalysisExecutor
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.context.models import IntelligenceContext, MarketSnapshotSummary


# ---------------------------------------------------------------------------
# Helpers: build a minimal IntelligenceContext for tests
# ---------------------------------------------------------------------------


def _make_context(query: str = "Test query") -> IntelligenceContext:
    return IntelligenceContext(
        query=query,
        market=MarketSnapshotSummary(regime="TRENDING"),
    )


def _make_decision(dept_id: str, confidence: float = 75.0) -> DepartmentDecision:
    return DepartmentDecision(
        department_id=dept_id,
        department_name=f"Dept {dept_id}",
        department_weight=0.80,
        market_bias=SignalDirection.BULLISH,
        confidence=confidence,
        priority=50,
    )


# ---------------------------------------------------------------------------
# Stub departments
# ---------------------------------------------------------------------------


class _SuccessDepartment(BaseAnalysisDepartment):
    def __init__(self, dept_id: str = "success_v1", confidence: float = 75.0, delay: float = 0.0) -> None:
        self._id = dept_id
        self._confidence = confidence
        self._delay = delay

    @property
    def department_id(self) -> str:
        return self._id

    @property
    def department_name(self) -> str:
        return f"Success Dept ({self._id})"

    @property
    def department_weight(self) -> float:
        return 0.80

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        if self._delay > 0:
            await asyncio.sleep(self._delay)
        return _make_decision(self._id, self._confidence)


class _FailingDepartment(BaseAnalysisDepartment):
    def __init__(self, dept_id: str = "failing_v1") -> None:
        self._id = dept_id

    @property
    def department_id(self) -> str:
        return self._id

    @property
    def department_name(self) -> str:
        return "Failing Dept"

    @property
    def department_weight(self) -> float:
        return 0.50

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        raise RuntimeError("Simulated department failure.")


class _SlowDepartment(BaseAnalysisDepartment):
    """Always sleeps beyond any reasonable timeout."""

    @property
    def department_id(self) -> str:
        return "slow_v1"

    @property
    def department_name(self) -> str:
        return "Slow Dept"

    @property
    def department_weight(self) -> float:
        return 0.60

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        await asyncio.sleep(60)  # will always be cancelled by timeout
        return _make_decision("slow_v1")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_registry(*departments: BaseAnalysisDepartment) -> AnalysisRegistry:
    registry = AnalysisRegistry()
    for dept in departments:
        registry.register(dept)
    return registry


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_executor_runs_single_department():
    registry = _make_registry(_SuccessDepartment("macro_v1", confidence=80.0))
    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)
    report = await executor.execute(_make_context())
    assert report.success_count == 1
    assert report.failure_count == 0
    assert report.decisions[0].department_id == "macro_v1"
    assert report.decisions[0].confidence == 80.0


@pytest.mark.asyncio
async def test_executor_runs_departments_concurrently():
    """Three departments each sleep 0.1s — total should be <<0.3s if parallel."""
    registry = _make_registry(
        _SuccessDepartment("d1", delay=0.1),
        _SuccessDepartment("d2", delay=0.1),
        _SuccessDepartment("d3", delay=0.1),
    )
    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)
    start = time.perf_counter()
    report = await executor.execute(_make_context())
    elapsed = time.perf_counter() - start
    assert report.success_count == 3
    # If run sequentially, elapsed would be ~0.3s+; parallel should be ~0.1s
    assert elapsed < 0.25, f"Execution took {elapsed:.2f}s — departments may not be running concurrently."


@pytest.mark.asyncio
async def test_failing_department_does_not_stop_others():
    """One failing department must not prevent the other two from succeeding."""
    registry = _make_registry(
        _SuccessDepartment("macro_v1"),
        _FailingDepartment("failing_v1"),
        _SuccessDepartment("correlation_v1"),
    )
    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)
    report = await executor.execute(_make_context())
    assert report.success_count == 2
    assert report.failure_count == 1
    assert report.partial_execution is True
    successful_ids = {d.department_id for d in report.decisions}
    assert "macro_v1" in successful_ids
    assert "correlation_v1" in successful_ids
    failed_ids = {f.department_id for f in report.failures}
    assert "failing_v1" in failed_ids


@pytest.mark.asyncio
async def test_timeout_is_recorded_as_failure():
    registry = _make_registry(_SlowDepartment())
    executor = AnalysisExecutor(registry=registry, timeout_seconds=0.1)
    report = await executor.execute(_make_context())
    assert report.success_count == 0
    assert report.failure_count == 1
    failure = report.failures[0]
    assert failure.department_id == "slow_v1"
    assert "Timeout" in failure.error_type or "timeout" in failure.error_message.lower()


@pytest.mark.asyncio
async def test_empty_registry_returns_empty_report():
    registry = AnalysisRegistry()
    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)
    report = await executor.execute(_make_context())
    assert report.success_count == 0
    assert report.failure_count == 0
    assert report.partial_execution is False


@pytest.mark.asyncio
async def test_execution_report_contains_timings():
    registry = _make_registry(_SuccessDepartment("macro_v1"))
    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)
    report = await executor.execute(_make_context())
    assert report.total_duration_ms >= 0.0
    assert report.started_at <= report.completed_at


@pytest.mark.asyncio
async def test_all_departments_fail_returns_empty_decisions():
    registry = _make_registry(
        _FailingDepartment("fail_a"),
        _FailingDepartment("fail_b"),
    )
    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)
    report = await executor.execute(_make_context())
    assert report.success_count == 0
    assert report.failure_count == 2
    assert report.decisions == []


def test_executor_rejects_non_positive_timeout():
    registry = AnalysisRegistry()
    with pytest.raises(ValueError, match="positive"):
        AnalysisExecutor(registry=registry, timeout_seconds=0.0)


@pytest.mark.asyncio
async def test_metrics_attached_to_decisions():
    """Decisions returned by the executor should have metrics populated."""
    registry = _make_registry(_SuccessDepartment("macro_v1"))
    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)
    report = await executor.execute(_make_context())
    decision = report.decisions[0]
    assert decision.metrics is not None
    assert decision.metrics.duration_ms >= 0.0
    assert decision.metrics.department_id == "macro_v1"
