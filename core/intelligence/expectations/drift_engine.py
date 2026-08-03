"""Drift Engine for measuring expectation evolution over time."""

from __future__ import annotations

from core.intelligence.expectations.models import ExpectationDrift


class ExpectationDriftEngine:
    """Measures pre-release expectation drift across multiple time horizons."""

    @staticmethod
    def measure_drift(
        forecast_median: float,
        previous_value: float,
        drift_24h: float = 0.1,
        drift_1w: float = 0.3,
        drift_1m: float = 0.5,
        drift_1q: float = 0.8,
    ) -> ExpectationDrift:
        since_prev = forecast_median - previous_value

        if drift_24h > 0.5 or drift_1w > 1.0:
            direction = "Rapid Repricing"
        elif drift_1w > 0.2:
            direction = "Expectations Rising"
        elif drift_1w < -0.2:
            direction = "Expectations Falling"
        elif abs(since_prev) > 1.5:
            direction = "Narrative Shift"
        else:
            direction = "Stable Expectations"

        return ExpectationDrift(
            drift_24h=round(drift_24h, 2),
            drift_1w=round(drift_1w, 2),
            drift_1m=round(drift_1m, 2),
            drift_1q=round(drift_1q, 2),
            drift_since_previous=round(since_prev, 2),
            drift_direction=direction,
        )
