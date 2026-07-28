"""Probability engine for macro regimes."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.regime.models import MarketRegimeSnapshot, RegimeProbability


class RegimeProbabilityEngine:
    """Calculates a normalized probability distribution across potential macro regimes."""

    @staticmethod
    def calculate_probabilities(
        snapshot: MarketRegimeSnapshot, decisions: list[DepartmentDecision]
    ) -> list[RegimeProbability]:
        current = snapshot.economic_regime

        # Base distribution weights based on current state
        if current == "Expansion":
            raw = {"Expansion": 70.0, "Late Expansion": 20.0, "Slowdown": 7.0, "Recession": 2.0, "Recovery": 1.0}
        elif current == "Late Expansion":
            raw = {"Late Expansion": 60.0, "Slowdown": 25.0, "Expansion": 10.0, "Recession": 4.0, "Recovery": 1.0}
        elif current == "Slowdown":
            raw = {"Slowdown": 55.0, "Recession": 30.0, "Late Expansion": 10.0, "Recovery": 4.0, "Expansion": 1.0}
        elif current == "Recession":
            raw = {"Recession": 65.0, "Recovery": 25.0, "Slowdown": 7.0, "Expansion": 2.0, "Late Expansion": 1.0}
        else:  # Recovery
            raw = {"Recovery": 65.0, "Expansion": 25.0, "Late Expansion": 5.0, "Slowdown": 4.0, "Recession": 1.0}

        # Normalize to ensure exactly 100.0%
        total = sum(raw.values())
        probs = [
            RegimeProbability(
                regime_name=regime,
                probability_pct=round((val / total) * 100.0, 1),
            )
            for regime, val in raw.items()
        ]

        # Fix minor rounding discrepancy on primary
        sum_p = sum(p.probability_pct for p in probs)
        if sum_p != 100.0:
            diff = round(100.0 - sum_p, 1)
            # Apply diff to top regime
            probs[0] = RegimeProbability(
                regime_name=probs[0].regime_name,
                probability_pct=round(probs[0].probability_pct + diff, 1),
            )

        return probs
