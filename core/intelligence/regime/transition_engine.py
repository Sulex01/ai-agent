"""Transition engine for macro regimes."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.regime.models import MarketRegimeSnapshot, RegimeForecast, RegimeTransition


class RegimeTransitionEngine:
    """Models step-by-step regime transitions."""

    @staticmethod
    def evaluate_transition(
        snapshot: MarketRegimeSnapshot,
        forecast: RegimeForecast,
        decisions: list[DepartmentDecision],
    ) -> RegimeTransition:
        dept_ids = [d.department_id for d in decisions]

        return RegimeTransition(
            from_regime=snapshot.economic_regime,
            to_regime=forecast.next_regime,
            confidence=forecast.confidence,
            supporting_departments=forecast.supporting_departments,
            reasoning=f"Transitioning from {snapshot.economic_regime} to {forecast.next_regime} triggered by {forecast.expected_trigger}.",
            estimated_duration=forecast.expected_duration,
            transition_probability_pct=forecast.probability_pct,
        )
