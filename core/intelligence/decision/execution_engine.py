"""Execution Engine — packages the execution signal."""

from __future__ import annotations

from core.intelligence.decision.models import ExecutionSignal
from core.intelligence.decision.timing_engine import TimingEngine


class ExecutionEngine:
    """Delegates to TimingEngine to produce execution signal."""

    @staticmethod
    def get_signal(
        conviction_score: float,
        conflict_level: str,
        expectation_state: str,
        regime: str,
    ) -> ExecutionSignal:
        return TimingEngine.determine_timing(
            conviction_score=conviction_score,
            conflict_level=conflict_level,
            expectation_state=expectation_state,
            regime=regime,
        )
