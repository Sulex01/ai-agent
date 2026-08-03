"""Surprise Engine for calculating standardized economic surprises and surprise scores."""

from __future__ import annotations

from core.intelligence.expectations.models import SurpriseAnalysis


class SurpriseEngine:
    """Calculates economic surprises and institutional surprise scores."""

    @staticmethod
    def calculate_surprise(
        actual: float,
        forecast: float,
        historical_std_dev: float = 0.5,
    ) -> SurpriseAnalysis:
        abs_surprise = actual - forecast
        pct_surprise = (abs_surprise / abs(forecast) * 100.0) if forecast != 0 else 0.0
        z_score = abs_surprise / max(0.01, historical_std_dev)

        # Institutional Surprise Score (0-100)
        abs_z = abs(z_score)
        score = min(100.0, max(0.0, 50.0 + (z_score * 20.0)))

        # Classification
        if z_score >= 2.0:
            classification = "Extreme Upside Surprise"
            tier = "Extremely Unexpected"
        elif z_score >= 1.0:
            classification = "Huge Positive"
            tier = "Unexpected"
        elif z_score > 0.2:
            classification = "Positive"
            tier = "Unexpected"
        elif z_score >= -0.2:
            classification = "Inline"
            tier = "Expected"
        elif z_score >= -1.0:
            classification = "Negative"
            tier = "Unexpected"
        elif z_score >= -2.0:
            classification = "Huge Negative"
            tier = "Unexpected"
        else:
            classification = "Extreme Downside"
            tier = "Extremely Unexpected"

        percentile = min(99.9, max(0.1, 50.0 + (z_score * 15.0)))

        return SurpriseAnalysis(
            actual_value=round(actual, 2),
            forecast_value=round(forecast, 2),
            absolute_surprise=round(abs_surprise, 2),
            percentage_surprise=round(pct_surprise, 2),
            standardized_surprise_zscore=round(z_score, 2),
            historical_percentile=round(percentile, 1),
            institutional_surprise_score=round(score, 1),
            surprise_classification=classification,
            unexpectedness_tier=tier,
        )
