"""Calendar Intelligence Engine — orchestrator for Sprint 19."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from uuid import uuid4

from core.intelligence.calendar.models import (
    EconomicEvent,
    CalendarEvent,
    CalendarDashboard,
    CalendarReport,
    EventTimeline,
    EventTimelineStage,
)
from core.intelligence.calendar.importance_engine   import EventImportanceEngine
from core.intelligence.calendar.dependency_engine   import EventDependencyEngine
from core.intelligence.calendar.risk_engine         import EventRiskEngine
from core.intelligence.calendar.impact_engine       import EventImpactEngine
from core.intelligence.calendar.expectation_engine  import EventExpectationEngine
from core.intelligence.calendar.scenario_engine     import EventScenarioEngine
from core.intelligence.calendar.timeline_engine     import EventTimelineEngine
from core.intelligence.calendar.conflict_engine     import CalendarConflictEngine
from core.intelligence.calendar.clustering_engine   import EventClusteringEngine
from core.intelligence.calendar.probability_engine  import ReleaseProbabilityEngine
from core.intelligence.calendar.alert_engine        import EventAlertEngine

logger = logging.getLogger(__name__)


class CalendarIntelligenceEngine:
    """
    The top-level orchestrator for the Economic Calendar Intelligence Engine.

    Turns a raw list of EconomicEvent objects into a full institutional
    CalendarReport with importance scores, risk assessments, scenario analyses,
    timeline tracking, conflict detection, and pre-release alerts.
    """

    def __init__(self) -> None:
        self.timeline_engine  = EventTimelineEngine()
        self.conflict_engine  = CalendarConflictEngine(window_minutes=90)
        self.clustering_engine = EventClusteringEngine()

    def enrich_event(self, event: EconomicEvent) -> CalendarEvent:
        """
        Fully enriches a single EconomicEvent into a CalendarEvent
        with all intelligence layers applied.
        """
        importance  = EventImportanceEngine.score(event.indicator)
        risk        = EventRiskEngine.assess(event.indicator)
        dependency  = EventDependencyEngine.get_dependency(event.indicator)
        impact      = EventImpactEngine.assess(event.indicator)
        expectation = EventExpectationEngine.build(event.indicator, event.forecast)
        scenarios   = EventScenarioEngine.generate(event.indicator)
        probability = ReleaseProbabilityEngine.assess(event.indicator)

        # Initialize timeline
        raw_timeline = EventTimeline(
            event_id=event.event_id,
            indicator=event.indicator,
            current_stage=EventTimelineStage.T_MINUS_7D,
            scheduled_release=event.scheduled_time,
        )
        timeline = self.timeline_engine.initialize(raw_timeline)

        # Generate T-7 alert
        alert = EventAlertEngine.generate(importance, timeline.current_stage)

        logger.info(
            f"Enriched {event.indicator} | "
            f"Importance: {importance.level.value} | "
            f"Risk: {risk.overall_risk}/100"
        )

        return CalendarEvent(
            event=event,
            importance=importance,
            risk=risk,
            dependency=dependency,
            impact=impact,
            expectation=expectation,
            scenarios=scenarios,
            timeline=timeline,
            probability=probability,
            alerts=[alert],
        )

    def generate_report(
        self,
        events: list[EconomicEvent],
        week_label: str,
        regime_context: str = "Unknown Regime",
        historical_analog: str = "No analog available.",
    ) -> CalendarReport:
        """Generates a full institutional CalendarReport for a list of events."""

        enriched = [self.enrich_event(e) for e in events]
        conflicts = self.conflict_engine.detect(events)
        cluster   = self.clustering_engine.classify(events, week_label)

        # Summarise
        critical_count = sum(1 for e in enriched if e.importance.level.value == "Critical")
        high_count     = sum(1 for e in enriched if e.importance.level.value == "High")

        summary = (
            f"{cluster.summary} | "
            f"{critical_count} critical events, {high_count} high-importance events. "
            f"{len(conflicts)} conflict(s) detected."
        )

        dashboard = CalendarDashboard(
            upcoming_events=enriched,
            active_conflicts=conflicts,
            week_cluster=cluster,
            total_critical=critical_count,
            total_high=high_count,
            summary=summary,
        )

        institutional_rec = self._build_recommendation(cluster, critical_count, len(conflicts))

        return CalendarReport(
            dashboard=dashboard,
            historical_analog=historical_analog,
            macro_regime_context=regime_context,
            institutional_recommendation=institutional_rec,
        )

    @staticmethod
    def _build_recommendation(cluster, critical_count: int, conflict_count: int) -> str:
        from core.intelligence.calendar.models import WeekType
        if cluster.week_type == WeekType.HIGH_VOLATILITY:
            return (
                "⚠️  HIGH VOLATILITY WEEK: Reduce speculative exposure before key releases. "
                f"{critical_count} critical events require full departmental briefing. "
                f"{conflict_count} scheduling conflict(s) demand heightened monitoring. "
                "Prefer options strategies over directional outright positions."
            )
        elif cluster.week_type == WeekType.MEDIUM_VOLATILITY:
            return (
                "🟡 MEDIUM VOLATILITY WEEK: Maintain core positions but tighten stop-losses. "
                "Monitor key releases for narrative confirmation or disruption."
            )
        else:
            return (
                "🟢 LOW VOLATILITY WEEK: Markets likely range-bound. "
                "Suitable for carrying positions through the calendar."
            )
