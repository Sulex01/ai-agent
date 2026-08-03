"""Performance Engine — computes high-level institutional KPIs."""

from __future__ import annotations

from core.intelligence.validation.models import PerformanceMetrics
from core.intelligence.validation.pnl_engine import PnLEngine


class PerformanceEngine:
    """Computes aggregate performance statistics across the entire system."""

    @staticmethod
    def compute_overall_performance(predictions: list) -> PerformanceMetrics:
        """
        Computes the overall performance metrics for the system.
        """
        return PnLEngine.compute_performance(predictions)
