"""Alignment Engine for quantifying cross-signal institutional alignment."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.expectations.models import SurpriseAnalysis


class AlignmentEngine:
    """Calculates institutional alignment scores across data, pricing, positioning, and regime."""

    @staticmethod
    def calculate_alignment(
        decisions: list[DepartmentDecision],
        surprise: SurpriseAnalysis,
    ) -> float:
        if not decisions:
            return 50.0

        biases = [d.market_bias for d in decisions]
        dominant_bias = max(set(biases), key=biases.count)
        agreement_ratio = biases.count(dominant_bias) / len(biases)

        # Base alignment score
        score = agreement_ratio * 100.0

        # Adjust for surprise consistency
        z = surprise.standardized_surprise_zscore
        if (z > 0 and dominant_bias == SignalDirection.BULLISH) or (z < 0 and dominant_bias == SignalDirection.BEARISH):
            score = min(100.0, score + 10.0)
        elif (z > 1.0 and dominant_bias == SignalDirection.BEARISH) or (z < -1.0 and dominant_bias == SignalDirection.BULLISH):
            score = max(0.0, score - 20.0)

        return round(score, 1)
