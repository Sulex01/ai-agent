"""Historical Regime Engine connecting regime states to historical macro analogs."""

from __future__ import annotations

from core.intelligence.historical.pattern_store import MockHistoricalKnowledgeStore
from core.intelligence.historical.engine import HistoricalPatternEngine
from core.intelligence.historical.models import MacroEnvironment
from core.intelligence.regime.models import MarketRegimeSnapshot


class HistoricalRegimeEngine:
    """Interfaces with HistoricalPatternEngine to extract historical regime matches."""

    def __init__(self, pattern_engine: HistoricalPatternEngine | None = None):
        self._pattern_engine = pattern_engine or HistoricalPatternEngine(MockHistoricalKnowledgeStore())

    async def find_analog(self, snapshot: MarketRegimeSnapshot) -> tuple[str, float, str]:
        """Returns historical match name, similarity score %, and lesson learned."""
        env = MacroEnvironment(
            inflation_trend="HIGH" if snapshot.inflation_regime == "High Inflation" else "STABLE",
            employment_trend="STRONG" if snapshot.economic_regime in ["Expansion", "Late Expansion"] else "WEAK",
            gdp_growth="EXPANSION" if snapshot.economic_regime == "Expansion" else "SLOWDOWN",
            policy_stance="HAWKISH" if snapshot.monetary_regime in ["Aggressive Tightening", "Restrictive"] else "DOVISH",
            market_regime="RISK_ON" if snapshot.risk_appetite_regime == "Risk On" else "RISK_OFF",
            risk_sentiment=snapshot.risk_appetite_regime.upper().replace(" ", "_"),
            yield_structure="INVERTED" if snapshot.monetary_regime == "Aggressive Tightening" else "NORMAL",
            dollar_strength="STRONG" if snapshot.monetary_regime in ["Aggressive Tightening", "Restrictive"] else "WEAK",
        )

        report = await self._pattern_engine.analyze(env)
        if report.primary_analog:
            event_name = report.primary_analog.event.name
            similarity = report.primary_analog.similarity_score * 100.0
            lesson = report.primary_analog.key_lesson
            return event_name, round(similarity, 1), lesson

        # Default canonical fallbacks
        if snapshot.inflation_regime == "High Inflation" and snapshot.monetary_regime == "Aggressive Tightening":
            return "2022 Inflation Shock", 89.5, "Aggressive rate hikes compress asset multiples before inflation cools."
        elif snapshot.economic_regime == "Late Expansion":
            return "1994 Tightening Cycle", 85.0, "Fed soft landing achieved via mid-cycle adjustment."
        elif snapshot.economic_regime == "Recession":
            return "2008 Financial Crisis", 82.0, "Credit market freeze accelerates economic contraction."
        
        return "2018 Hiking Cycle", 78.0, "Quantitative tightening combined with rate hikes increases volatility."
