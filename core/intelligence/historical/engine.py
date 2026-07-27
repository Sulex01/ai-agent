"""Historical Pattern Engine.

The orchestration facade for institutional historical intelligence.
Connects the knowledge store, matcher, similarity engine, confidence engine,
statistics, and timeline generators into a single pipeline.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from .confidence import ConfidenceEngine
from .matcher import HistoricalMatcher
from .models import (
    AnalogCategory,
    HistoricalIntelligenceReport,
    MacroEnvironment,
)
from .pattern_store import BaseHistoricalKnowledgeStore
from .statistics import StatisticsEngine
from .timeline import TimelineEngine

logger = logging.getLogger(__name__)


class HistoricalPatternEngine:
    """Institutional memory engine."""

    def __init__(self, store: BaseHistoricalKnowledgeStore) -> None:
        self._store = store
        self._matcher = HistoricalMatcher()
        self._confidence_engine = ConfidenceEngine()
        self._stats_engine = StatisticsEngine()
        self._timeline_engine = TimelineEngine()

    async def analyze(
        self, current_environment: MacroEnvironment
    ) -> HistoricalIntelligenceReport:
        """Run the complete historical pattern intelligence pipeline."""
        
        # 1. Retrieve all historical events
        # In a real system, we might filter by date or primary indicator first
        events = await self._store.fetch_all_events()
        
        if not events:
            raise ValueError("HistoricalKnowledgeStore returned no events.")

        # 2. Match and categorize events
        all_analogs = self._matcher.match_events(current_environment, events)
        
        primary = next((a for a in all_analogs if a.category == AnalogCategory.PRIMARY), None)
        supporting = [a for a in all_analogs if a.category == AnalogCategory.SUPPORTING]
        contradictory = [a for a in all_analogs if a.category == AnalogCategory.CONTRADICTORY]
        
        # 3. Compute Outcome Confidence
        # We calculate for USD as the base proxy in this framework
        outcome_confidence = self._confidence_engine.calculate_confidence(
            primary_analog=primary,
            all_analogs=all_analogs,
            asset_id="USD"
        )
        
        # 4. Generate Timeline
        timeline = self._timeline_engine.generate_timeline(all_analogs)
        
        # 5. Statistical Aggregations
        avg_reactions = self._stats_engine.calculate_average_reactions(all_analogs)
        win_rates = self._stats_engine.calculate_win_rates(all_analogs)
        
        # 6. Assembly
        return HistoricalIntelligenceReport(
            primary_analog=primary,
            supporting_analogs=supporting,
            contradictory_analogs=contradictory,
            outcome_confidence=outcome_confidence,
            timeline=timeline,
            average_asset_reactions=avg_reactions,
            win_rates=win_rates,
        )
