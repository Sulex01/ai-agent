"""Regime Forecast Engine for predicting macro trajectory."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.regime.models import MarketRegimeSnapshot, RegimeForecast


class RegimeForecastEngine:
    """Predicts the next likely macro regime deterministically."""

    @staticmethod
    def forecast(
        snapshot: MarketRegimeSnapshot, decisions: list[DepartmentDecision]
    ) -> RegimeForecast:
        current = snapshot.economic_regime

        if current == "Expansion":
            next_r = "Late Expansion"
            prob = 74.0
            trigger = "Inflation pressure & central bank tightening"
            duration = "6-12 Months"
            conf = 85.0
            depts = ["macro_inflation", "macro_central_bank"]
        elif current == "Late Expansion":
            next_r = "Slowdown"
            prob = 70.0
            trigger = "Housing cooling & consumer spending deceleration"
            duration = "3-6 Months"
            conf = 82.0
            depts = ["macro_housing", "macro_retail_sales", "macro_pmi"]
        elif current == "Slowdown":
            next_r = "Recession"
            prob = 65.0
            trigger = "Tight credit conditions & labor market contraction"
            duration = "6-9 Months"
            conf = 78.0
            depts = ["macro_employment", "macro_gdp"]
        elif current == "Recession":
            next_r = "Recovery"
            prob = 80.0
            trigger = "Aggressive monetary easing & inventory rebuild"
            duration = "6-12 Months"
            conf = 88.0
            depts = ["macro_central_bank", "macro_pmi"]
        else:  # Recovery
            next_r = "Expansion"
            prob = 85.0
            trigger = "Broad-based earnings growth & hiring expansion"
            duration = "12-24 Months"
            conf = 90.0
            depts = ["macro_gdp", "macro_employment"]

        return RegimeForecast(
            next_regime=next_r,
            probability_pct=prob,
            expected_trigger=trigger,
            expected_duration=duration,
            confidence=conf,
            supporting_departments=depts,
        )
