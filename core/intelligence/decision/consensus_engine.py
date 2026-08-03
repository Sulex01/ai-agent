"""Decision Consensus Engine — aggregates all upstream context into a consensus view."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.decision.conflict_engine import ConflictResolutionEngine
from core.intelligence.decision.models import ConflictResolution


class DecisionConsensusEngine:
    """Aggregates department decisions and upstream context into a coherent consensus."""

    def __init__(self) -> None:
        self._conflict_engine = ConflictResolutionEngine()

    def compute_consensus(
        self,
        decisions: list[DepartmentDecision],
        regime_bias: str = "Expansion",
        expectation_alignment: float = 75.0,
    ) -> tuple[SignalDirection, float, str]:
        """Returns (bias, confidence, summary) consensus from all inputs."""
        conflict = self._conflict_engine.resolve(decisions)

        # Adjust confidence by regime & expectations alignment
        adj_confidence = (conflict.weighted_confidence * 0.6) + (expectation_alignment * 0.4)

        summary = (
            f"Consensus bias is {conflict.resolved_bias.value} at {adj_confidence:.1f}% confidence. "
            f"Regime context: {regime_bias}. Expectation alignment: {expectation_alignment:.1f}%. "
            f"{conflict.explanation}"
        )

        return conflict.resolved_bias, round(adj_confidence, 1), summary
