"""Macro Analysis Department adapter.

Wraps the new native MacroIntelligenceEngine but retains the legacy
class name and department ID for backward compatibility with the global
DepartmentRegistry and InstitutionalDecisionEngine.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.macro.engine import MacroIntelligenceEngine

logger = logging.getLogger(__name__)


class MacroAnalysisDepartment(BaseAnalysisDepartment):
    """Macroeconomic Research Department (Legacy Adapter) — institutional weight 0.95.

    Now delegates to the native deterministic MacroIntelligenceEngine
    instead of the legacy LLM agent, ensuring zero breaking changes to
    the global pipeline.
    """

    def __init__(self) -> None:
        self._native_engine = MacroIntelligenceEngine()

    @property
    def department_id(self) -> str:
        # Keep original ID for registry compatibility
        return "macro_v1"

    @property
    def department_name(self) -> str:
        return "Macroeconomic Research"

    @property
    def department_weight(self) -> float:
        return 0.95

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        """Run macro analysis via the native Domain Engine."""
        start = datetime.now(timezone.utc)
        
        # Delegate to the new deterministic engine
        decision = await self._native_engine.analyze(context)

        end = datetime.now(timezone.utc)
        duration_ms = (end - start).total_seconds() * 1000.0

        # We inject the legacy department metadata to ensure the outer system
        # still sees this as 'macro_v1', but we preserve the new fields
        # (reasoning_chain, affected_assets, TimeHorizons, ReasoningTrace)
        
        # Pydantic v2 allows copy with update via model_copy(update={})
        return decision.model_copy(
            update={
                "department_id": self.department_id,
                "department_name": self.department_name,
                "department_weight": self.department_weight,
            }
        )
