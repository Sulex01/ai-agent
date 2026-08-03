"""Consensus Engine for aggregating and analyzing market forecasts."""

from __future__ import annotations

from typing import Any
from core.intelligence.expectations.models import ConsensusProfile


class ConsensusEngine:
    """Aggregates market forecasts and measures consensus strength, stability, and revisions."""

    @staticmethod
    def analyze_consensus(
        forecast_median: float,
        previous_value: float,
        estimates: list[float] | None = None,
        forecast_mean: float | None = None,
        revision: float = 0.0,
    ) -> ConsensusProfile:
        if estimates and len(estimates) > 0:
            highest = max(estimates)
            lowest = min(estimates)
            mean_val = sum(estimates) / len(estimates)
            dispersion = max(0.01, highest - lowest)
        else:
            highest = forecast_median * 1.05
            lowest = forecast_median * 0.95
            mean_val = forecast_mean if forecast_mean is not None else forecast_median
            dispersion = abs(highest - lowest)

        # Estimate dispersion metrics
        dispersion_pct = (dispersion / abs(forecast_median)) * 100.0 if forecast_median != 0 else 5.0

        if dispersion_pct < 5.0:
            quality = "Strong Consensus"
            confidence = 90.0
            stability = 88.0
        elif dispersion_pct < 15.0:
            quality = "Weak Consensus"
            confidence = 75.0
            stability = 70.0
        elif abs(revision) > 0.5:
            quality = "Consensus Shift"
            confidence = 65.0
            stability = 50.0
        elif dispersion_pct > 30.0:
            quality = "Consensus Breakdown"
            confidence = 40.0
            stability = 30.0
        else:
            quality = "Highly Uncertain Consensus"
            confidence = 55.0
            stability = 45.0

        return ConsensusProfile(
            forecast_median=round(forecast_median, 2),
            forecast_mean=round(mean_val, 2),
            highest_estimate=round(highest, 2),
            lowest_estimate=round(lowest, 2),
            previous_value=round(previous_value, 2),
            revision=round(revision, 2),
            estimate_dispersion=round(dispersion, 2),
            forecast_confidence=round(confidence, 1),
            forecast_stability=round(stability, 1),
            consensus_quality=quality,
        )
