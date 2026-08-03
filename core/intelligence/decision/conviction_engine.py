"""Conviction Engine — separates confidence from position sizing conviction."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.decision.conflict_engine import DEPARTMENT_WEIGHTS, DEFAULT_WEIGHT
from core.intelligence.decision.models import ConvictionProfile


class ConvictionEngine:
    """Computes institutional conviction — how much to bet, separate from confidence.

    Confidence: How certain are we?
    Conviction: How large should we bet?
    """

    @staticmethod
    def calculate_conviction(
        decisions: list[DepartmentDecision],
        confidence: float,
        historical_similarity: float = 80.0,
        expectations_alignment: float = 75.0,
        regime_stability: float = 80.0,
    ) -> ConvictionProfile:
        if not decisions:
            return ConvictionProfile(
                conviction_score=30.0,
                conviction_tier="Minimal",
                confidence_score=confidence,
                divergence=confidence - 30.0,
                sizing_recommendation="Preserve Capital",
                reasoning="No department decisions available.",
            )

        # Agreement ratio
        biases = [d.market_bias for d in decisions]
        dominant = max(set(biases), key=biases.count)
        agreement = biases.count(dominant) / len(biases)

        # Weight-adjusted agreement
        weighted_agree = sum(
            DEPARTMENT_WEIGHTS.get(d.department_id, DEFAULT_WEIGHT)
            for d in decisions if d.market_bias == dominant
        ) / max(1, sum(DEPARTMENT_WEIGHTS.get(d.department_id, DEFAULT_WEIGHT) for d in decisions))

        # Conviction score integrates multiple factors
        conviction = (
            weighted_agree * 40.0 +
            (historical_similarity / 100.0) * 25.0 +
            (expectations_alignment / 100.0) * 20.0 +
            (regime_stability / 100.0) * 15.0
        )
        conviction = min(100.0, max(0.0, conviction))

        if conviction >= 85.0:
            tier = "Extreme"
            sizing = "Aggressive"
        elif conviction >= 70.0:
            tier = "High"
            sizing = "Moderate"
        elif conviction >= 50.0:
            tier = "Moderate"
            sizing = "Moderate"
        elif conviction >= 30.0:
            tier = "Low"
            sizing = "Defensive"
        else:
            tier = "Minimal"
            sizing = "Preserve Capital"

        divergence = round(confidence - conviction, 1)

        reasoning = (
            f"Department agreement: {agreement * 100:.1f}% ({weighted_agree * 100:.1f}% weighted). "
            f"Historical similarity: {historical_similarity:.1f}%. "
            f"Expectations alignment: {expectations_alignment:.1f}%. "
            f"Regime stability: {regime_stability:.1f}%. "
            f"Confidence-Conviction gap: {divergence:+.1f} points."
        )

        return ConvictionProfile(
            conviction_score=round(conviction, 1),
            conviction_tier=tier,
            confidence_score=round(confidence, 1),
            divergence=divergence,
            sizing_recommendation=sizing,
            reasoning=reasoning,
        )
