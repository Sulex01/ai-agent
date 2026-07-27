"""Historical Matcher & Divergence Detection.

Identifies the best historical analogs and explicitly highlights divergences
between the current environment and historical events.
"""

from __future__ import annotations

from .models import AnalogCategory, Divergence, HistoricalAnalog, HistoricalEvent, MacroEnvironment
from .similarity import HistoricalAnalogEngine


class HistoricalMatcher:
    """Matches environments and assigns Primary/Supporting/Contradictory categories."""

    def __init__(self) -> None:
        self._analog_engine = HistoricalAnalogEngine()

    def match_events(
        self, current: MacroEnvironment, events: list[HistoricalEvent]
    ) -> list[HistoricalAnalog]:
        """Rank and categorize historical events against the current environment."""
        
        scored_events = []
        for event in events:
            score = self._analog_engine.compute_match_quality(current, event.environment)
            divergences = self._detect_divergences(current, event.environment)
            scored_events.append((score, divergences, event))

        # Sort by highest score first
        scored_events.sort(key=lambda x: x[0], reverse=True)

        analogs = []
        for i, (score, divergences, event) in enumerate(scored_events):
            # Very simplistic categorization for the framework
            if i == 0 and score >= 0.70:
                category = AnalogCategory.PRIMARY
            elif score >= 0.50:
                category = AnalogCategory.SUPPORTING
            else:
                category = AnalogCategory.CONTRADICTORY

            analogs.append(HistoricalAnalog(
                event=event,
                category=category,
                similarity_score=score,
                match_quality=score,
                divergences=divergences
            ))

        return analogs

    def _detect_divergences(
        self, current: MacroEnvironment, historical: MacroEnvironment
    ) -> list[Divergence]:
        """Explicitly highlight where today's environment differs from the analog."""
        divergences = []
        
        attributes = [
            "inflation_trend", "employment_trend", "gdp_growth",
            "policy_stance", "market_regime", "risk_sentiment",
            "yield_structure", "dollar_strength"
        ]
        
        for attr in attributes:
            curr_val = getattr(current, attr)
            hist_val = getattr(historical, attr)
            
            if curr_val != hist_val:
                # Naive impact calculation for framework
                impact = "Reduces confidence in rate path similarity." if attr == "policy_stance" else "Minor drag on correlation."
                divergences.append(Divergence(
                    factor=attr.replace("_", " ").title(),
                    current_value=curr_val,
                    historical_value=hist_val,
                    impact_on_confidence=impact
                ))
                
        return divergences
