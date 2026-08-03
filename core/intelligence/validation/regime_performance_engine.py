"""Regime Performance Engine — evaluates accuracy by macro regime."""

from __future__ import annotations

from core.intelligence.validation.models import RegimePerformance


class RegimePerformanceEngine:
    """Tracks accuracy isolated to specific macro regimes."""

    @staticmethod
    def evaluate_regime(regime_name: str, accuracy: float, sample_size: int) -> RegimePerformance:
        weakness = None
        if accuracy < 60.0 and sample_size >= 5:
            weakness = f"Systematic underperformance during {regime_name}. Suggests flawed historical analogs."

        return RegimePerformance(
            regime=regime_name,
            accuracy_pct=round(accuracy, 1),
            sample_size=sample_size,
            weakness_identified=weakness
        )
