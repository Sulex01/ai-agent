"""Recommendation Performance Engine — evaluates specific strategy plays."""

from __future__ import annotations

from core.intelligence.validation.models import RecommendationPerformance, PerformanceMetrics
from core.intelligence.validation.pnl_engine import PnLEngine


class RecommendationPerformanceEngine:
    """Evaluates the success rate of specific categories of recommendations."""

    @staticmethod
    def evaluate_strategy(
        strategy_name: str,
        predictions: list,
        accuracy: float,
        sample_size: int
    ) -> RecommendationPerformance:
        
        # In real system, predictions list would be filtered by strategy_name
        perf = PnLEngine.compute_performance(predictions)
        
        return RecommendationPerformance(
            recommendation_category=strategy_name,
            accuracy_pct=round(accuracy, 1),
            sample_size=sample_size,
            performance=perf
        )
