"""Expectation Divergence Engine for quantifying market divergence."""

from __future__ import annotations

from core.intelligence.expectations.models import ExpectationDivergence, SurpriseAnalysis


class ExpectationDivergenceEngine:
    """Measures divergence between market pricing, economic reality, Fed comms, and historical analogs."""

    @staticmethod
    def calculate_divergence(surprise: SurpriseAnalysis) -> ExpectationDivergence:
        z = surprise.standardized_surprise_zscore

        mkt_vs_reality = abs(z) * 25.0
        fed_vs_mkt = abs(z) * 20.0
        analog_div = abs(z) * 15.0

        score = min(100.0, (mkt_vs_reality * 0.5) + (fed_vs_mkt * 0.3) + (analog_div * 0.2))

        if score >= 70.0:
            tier = "Extreme Divergence"
        elif score >= 40.0:
            tier = "Moderate Divergence"
        else:
            tier = "Low Divergence"

        drivers = [
            f"Market vs Reality Gap: {mkt_vs_reality:.1f}",
            f"Central Bank Policy Divergence: {fed_vs_mkt:.1f}",
            f"Historical Analog Variance: {analog_div:.1f}",
        ]

        return ExpectationDivergence(
            divergence_score=round(score, 1),
            divergence_tier=tier,
            market_vs_reality_gap=round(mkt_vs_reality, 1),
            fed_vs_market_gap=round(fed_vs_mkt, 1),
            analog_divergence_gap=round(analog_div, 1),
            key_drivers=drivers,
        )
