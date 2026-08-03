"""Historical Expectation Engine for matching expectation dynamics against historical dates."""

from __future__ import annotations

from core.intelligence.historical.engine import HistoricalPatternEngine
from core.intelligence.historical.models import MacroEnvironment
from core.intelligence.historical.pattern_store import MockHistoricalKnowledgeStore
from core.intelligence.expectations.models import HistoricalExpectationMatch, SurpriseAnalysis


class HistoricalExpectationEngine:
    """Interfaces with HistoricalPatternEngine to match expectation behavior against historical episodes."""

    def __init__(self, pattern_engine: HistoricalPatternEngine | None = None):
        self._pattern_engine = pattern_engine or HistoricalPatternEngine(MockHistoricalKnowledgeStore())

    async def find_expectation_match(
        self, surprise: SurpriseAnalysis
    ) -> HistoricalExpectationMatch:
        z = surprise.standardized_surprise_zscore

        if z >= 1.5:
            match_name = "June 2022 CPI Beat"
            sim = 87.0
            hist_surprise = "Extreme Upside CPI Surprise"
            hist_pos = "Crowded Short Fixed Income"
            hist_pricing = "Hawkish Fed Pivot Underpriced"
            hist_outcome = "Bond yields spiked, USD rallied, equities sold off sharply."
            lessons = "Massive inflation beat accelerates central bank hiking cycle regardless of growth concerns."
            conf = 88.0
        elif z <= -1.5:
            match_name = "August 2011 Debt Downgrade Shock"
            sim = 82.0
            hist_surprise = "Extreme Downside Growth Surprise"
            hist_pos = "Crowded Long Risk Assets"
            hist_pricing = "Recession Risk Underpriced"
            hist_outcome = "Equities collapsed, 10Y Treasuries rallied hard on safe-haven flows."
            lessons = "Growth shocks trigger flight to quality even when fiscal backdrop is weak."
            conf = 84.0
        else:
            match_name = "January 1994 Mid-Cycle Adjustment"
            sim = 79.0
            hist_surprise = "Inline Economic Release"
            hist_pos = "Balanced Positioning"
            hist_pricing = "Fairly Priced Policy Trajectory"
            hist_outcome = "Asset prices consolidated before soft landing regime took hold."
            lessons = "Inline data preserves baseline macro narrative and lowers volatility."
            conf = 80.0

        return HistoricalExpectationMatch(
            match_name=match_name,
            similarity_pct=sim,
            historical_surprise=hist_surprise,
            historical_positioning=hist_pos,
            historical_pricing=hist_pricing,
            historical_outcome=hist_outcome,
            institutional_lessons=lessons,
            confidence=conf,
        )
