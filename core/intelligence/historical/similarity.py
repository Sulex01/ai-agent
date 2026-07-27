"""Macro Environment Comparison & Similarity Scoring.

This module evolves beyond simple indicator similarity to evaluate the complete
macroeconomic environment.
"""

from __future__ import annotations

from .models import MacroEnvironment


class HistoricalAnalogEngine:
    """Computes similarity between the current environment and historical events."""

    def compute_match_quality(
        self, current: MacroEnvironment, historical: MacroEnvironment
    ) -> float:
        """Calculate the match quality (0.0 to 1.0) between two environments.
        
        Institutional investors compare environments, not isolated indicators.
        """
        score = 0.0
        total_weight = 0.0

        # Define weights for different factors
        weights = {
            "inflation_trend": 1.5,
            "employment_trend": 1.0,
            "gdp_growth": 1.0,
            "policy_stance": 2.0,       # Fed stance is heavily weighted
            "market_regime": 1.0,
            "risk_sentiment": 1.0,
            "yield_structure": 1.5,
            "dollar_strength": 1.0,
        }

        for attr, weight in weights.items():
            total_weight += weight
            curr_val = getattr(current, attr)
            hist_val = getattr(historical, attr)
            
            if curr_val == hist_val:
                score += weight
            elif self._is_partial_match(curr_val, hist_val):
                score += (weight * 0.5)

        if total_weight == 0:
            return 0.0
            
        return score / total_weight

    def _is_partial_match(self, val1: str, val2: str) -> bool:
        """Determine if two states are adjacent/partial matches."""
        # Extremely simplified logic for the framework build.
        # e.g., ACCELERATING vs STABLE is partial, ACCELERATING vs DECELERATING is 0.
        partial_pairs = [
            {"ACCELERATING", "STABLE"},
            {"DECELERATING", "STABLE"},
            {"HAWKISH", "GRADUAL_HIKING"},
            {"DOVISH", "ACCOMMODATIVE"},
        ]
        return {val1, val2} in partial_pairs
