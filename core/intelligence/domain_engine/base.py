"""Base architecture for Domain Intelligence Engines (Macro, Central Bank, Risk, etc.).

A Domain Engine looks like a single Analysis Department to the outside world,
but internally orchestrates multiple parallel specialist departments and
synthesizes their outputs.
"""

from __future__ import annotations

import abc
import asyncio
import logging
from typing import Any, Generic, TypeVar

from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.executor import AnalysisExecutor
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.context.models import IntelligenceContext

logger = logging.getLogger(__name__)

# T is the domain-specific aggregate decision (e.g., MacroDecision)
T_DomainDecision = TypeVar("T_DomainDecision")


class BaseSynthesisEngine(abc.ABC, Generic[T_DomainDecision]):
    """Synthesizes multiple specialist decisions into a unified domain view.

    This replaces hardcoded aggregation. Subclasses must define how to merge
    domain-specific signals into a unified institutional DepartmentDecision.
    """

    @abc.abstractmethod
    def synthesize(
        self,
        specialist_decisions: list[DepartmentDecision],
    ) -> tuple[T_DomainDecision, DepartmentDecision]:
        """Merge specialist decisions.

        Parameters
        ----------
        specialist_decisions:
            The raw decisions output by the internal specialist departments.

        Returns
        -------
        tuple[T_DomainDecision, DepartmentDecision]
            The domain-specific aggregate model (e.g. MacroDecision) and
            the final DepartmentDecision to be sent to the Institutional Engine.
        """
        pass


class BaseDomainEngine(BaseAnalysisDepartment, Generic[T_DomainDecision]):
    """A high-level intelligence engine that orchestrates internal specialists.

    To the Institutional Decision Engine, this looks like a normal department.
    Internally, it runs a private registry of specialists in parallel and
    synthesizes their results.
    """

    def __init__(self, synthesis_engine: BaseSynthesisEngine[T_DomainDecision]) -> None:
        """Initialize the domain engine with a synthesis engine.
        
        Subclasses must populate `self._internal_registry` with their
        specialist departments.
        """
        self._synthesis_engine = synthesis_engine
        self._internal_registry = AnalysisRegistry()

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        """Execute all internal specialists in parallel and synthesize results."""
        departments = self._internal_registry.list_all()
        if not departments:
            logger.warning(f"{self.department_name} has no internal specialists registered.")
            # Return a neutral empty decision
            from core.intelligence.analysis.result import SignalDirection
            return DepartmentDecision(
                department_id=self.department_id,
                department_name=self.department_name,
                department_weight=self.department_weight,
                market_bias=SignalDirection.NEUTRAL,
                confidence=0.0,
                priority=50,
                narrative=f"{self.department_name} executed with no active sub-departments.",
            )

        # Execute internal specialists
        executor = AnalysisExecutor(registry=self._internal_registry, max_concurrent=len(departments))
        
        # We pass the same context to the internal specialists. 
        # Future enhancement: domain-specific sub-context.
        execution_report = await executor.execute(context)

        # Log any failures
        if execution_report.failure_count > 0:
            for failure in execution_report.failures:
                logger.error(
                    f"Internal specialist {failure.department_id} failed: "
                    f"{failure.error_type} - {failure.error_message}"
                )

        if execution_report.success_count == 0:
            logger.error(f"All internal specialists failed for {self.department_name}.")
            raise RuntimeError(f"{self.department_name} failed: all internal specialists failed.")

        # Synthesize results
        domain_decision, final_department_decision = self._synthesis_engine.synthesize(
            specialist_decisions=execution_report.decisions
        )

        return final_department_decision
