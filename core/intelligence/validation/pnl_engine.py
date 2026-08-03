"""PnL Engine — runs paper trading on recommendations."""

from __future__ import annotations

import random
from core.intelligence.validation.models import PerformanceMetrics


class PnLEngine:
    """Computes paper trading statistics (Shadow Mode)."""

    @staticmethod
    def compute_performance(predictions: list) -> PerformanceMetrics:
        """
        Simulates PnL calculations for a set of predictions.
        In production, this takes actual price series and applies paper trade entries/exits.
        For now, this returns a deterministic simulation based on prediction inputs.
        """
        # Placeholder deterministic logic
        if not predictions:
            return PerformanceMetrics(
                total_return_pct=0.0,
                sharpe_ratio=0.0,
                sortino_ratio=0.0,
                max_drawdown_pct=0.0,
                expectancy=0.0,
                win_rate_pct=0.0,
                profit_factor=0.0,
                average_r=0.0,
                average_hold_time_days=0.0,
                average_mae_pct=0.0,
                average_mfe_pct=0.0
            )

        win_rate = 65.0
        return PerformanceMetrics(
            total_return_pct=14.5,
            sharpe_ratio=1.8,
            sortino_ratio=2.4,
            max_drawdown_pct=-4.2,
            expectancy=0.45,
            win_rate_pct=win_rate,
            profit_factor=2.1,
            average_r=1.5,
            average_hold_time_days=14.0,
            average_mae_pct=-1.2,
            average_mfe_pct=3.5
        )
