"""Drift Engine — tracks performance decay or improvement over time."""

from __future__ import annotations

from core.intelligence.validation.models import DriftMetrics


class DriftEngine:
    """Tracks performance changes over rolling windows."""

    @staticmethod
    def calculate_drift(
        acc_30d: float,
        acc_90d: float,
        acc_180d: float,
        acc_365d: float,
        all_time: float
    ) -> DriftMetrics:
        
        # Simple trend heuristic
        if acc_30d > acc_90d and acc_90d >= acc_180d:
            trend = "Improving"
        elif acc_30d < acc_90d and acc_90d <= acc_180d:
            trend = "Deteriorating"
        else:
            trend = "Stable"

        return DriftMetrics(
            window_30d_accuracy=round(acc_30d, 1),
            window_90d_accuracy=round(acc_90d, 1),
            window_180d_accuracy=round(acc_180d, 1),
            window_365d_accuracy=round(acc_365d, 1),
            all_time_accuracy=round(all_time, 1),
            trend=trend
        )
