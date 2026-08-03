"""Tests for the Economic Calendar Intelligence Engine (Sprint 19)."""

from __future__ import annotations

import pytest
from datetime import datetime, timezone, timedelta
from uuid import uuid4

from core.intelligence.calendar.models import (
    EconomicEvent,
    EventImportanceLevel,
    EventTimelineStage,
    ScenarioType,
    WeekType,
    AlertSeverity,
)
from core.intelligence.calendar.importance_engine  import EventImportanceEngine
from core.intelligence.calendar.dependency_engine  import EventDependencyEngine
from core.intelligence.calendar.risk_engine        import EventRiskEngine
from core.intelligence.calendar.impact_engine      import EventImpactEngine
from core.intelligence.calendar.expectation_engine import EventExpectationEngine
from core.intelligence.calendar.scenario_engine    import EventScenarioEngine
from core.intelligence.calendar.timeline_engine    import EventTimelineEngine
from core.intelligence.calendar.conflict_engine    import CalendarConflictEngine
from core.intelligence.calendar.clustering_engine  import EventClusteringEngine
from core.intelligence.calendar.probability_engine import ReleaseProbabilityEngine
from core.intelligence.calendar.alert_engine       import EventAlertEngine
from core.intelligence.calendar.engine             import CalendarIntelligenceEngine
from core.intelligence.calendar.registry           import get_calendar_engine, reset_calendar_engine
from core.intelligence.calendar.exceptions         import InvalidEventTransitionError


def _make_event(indicator: str, hours_from_now: float = 24.0, forecast: float | None = None) -> EconomicEvent:
    return EconomicEvent(
        indicator=indicator,
        source_agency="Test",
        scheduled_time=datetime.now(timezone.utc) + timedelta(hours=hours_from_now),
        forecast=forecast,
    )


# ──────────────────────────────────────────────
# EventImportanceEngine
# ──────────────────────────────────────────────

class TestEventImportanceEngine:
    def test_fomc_is_critical(self):
        imp = EventImportanceEngine.score("FOMC")
        assert imp.level == EventImportanceLevel.CRITICAL
        assert imp.score == 100.0

    def test_cpi_score(self):
        imp = EventImportanceEngine.score("CPI")
        assert imp.score == 98.0
        assert imp.level == EventImportanceLevel.CRITICAL

    def test_nfp_score(self):
        imp = EventImportanceEngine.score("NFP")
        assert imp.score == 96.0

    def test_gdp_is_high(self):
        imp = EventImportanceEngine.score("GDP")
        assert imp.level == EventImportanceLevel.HIGH

    def test_housing_is_medium(self):
        imp = EventImportanceEngine.score("Housing_Starts")
        assert imp.level == EventImportanceLevel.MEDIUM

    def test_unknown_indicator_defaults_to_low(self):
        imp = EventImportanceEngine.score("UNKNOWN_SURVEY_XYZ")
        assert imp.level == EventImportanceLevel.LOW
        assert imp.score == 50.0

    def test_rationale_not_empty(self):
        imp = EventImportanceEngine.score("NFP")
        assert len(imp.rationale) > 10

    def test_all_known_indicators_return_valid_model(self):
        for indicator in ["FOMC", "CPI", "NFP", "PCE", "GDP", "Retail_Sales", "PMI", "Housing_Starts"]:
            imp = EventImportanceEngine.score(indicator)
            assert 0.0 <= imp.score <= 100.0


# ──────────────────────────────────────────────
# EventDependencyEngine
# ──────────────────────────────────────────────

class TestEventDependencyEngine:
    def test_cpi_triggers_inflation_department(self):
        dep = EventDependencyEngine.get_dependency("CPI")
        assert "macro_inflation" in dep.affected_departments

    def test_cpi_propagation_chain_is_ordered(self):
        dep = EventDependencyEngine.get_dependency("CPI")
        chain = dep.propagation_chain
        assert chain.index("macro_inflation") < chain.index("expectations")
        assert chain.index("expectations") < chain.index("regime")
        assert chain.index("regime") < chain.index("decision")

    def test_nfp_triggers_employment_department(self):
        dep = EventDependencyEngine.get_dependency("NFP")
        assert "macro_employment" in dep.affected_departments

    def test_fomc_triggers_central_bank(self):
        dep = EventDependencyEngine.get_dependency("FOMC")
        assert "macro_central_bank" in dep.affected_departments

    def test_fomc_high_asset_exposure(self):
        dep = EventDependencyEngine.get_dependency("FOMC")
        assert "USD" in dep.affected_assets
        assert len(dep.affected_assets) > 4

    def test_unknown_indicator_has_fallback_chain(self):
        dep = EventDependencyEngine.get_dependency("UNKNOWN_XYZ")
        assert "decision" in dep.propagation_chain


# ──────────────────────────────────────────────
# EventRiskEngine
# ──────────────────────────────────────────────

class TestEventRiskEngine:
    def test_fomc_has_highest_policy_risk(self):
        risk = EventRiskEngine.assess("FOMC")
        assert risk.policy_risk == 100.0

    def test_cpi_overall_risk_above_80(self):
        risk = EventRiskEngine.assess("CPI")
        assert risk.overall_risk >= 80.0

    def test_all_dimensions_in_range(self):
        risk = EventRiskEngine.assess("NFP")
        for val in [risk.surprise_risk, risk.volatility_risk, risk.positioning_risk,
                    risk.narrative_risk, risk.policy_risk, risk.overall_risk]:
            assert 0.0 <= val <= 100.0

    def test_dominant_risk_not_empty(self):
        risk = EventRiskEngine.assess("CPI")
        assert len(risk.dominant_risk) > 0

    def test_explanation_mentions_indicator(self):
        risk = EventRiskEngine.assess("NFP")
        assert "NFP" in risk.explanation

    def test_unknown_indicator_has_low_risk(self):
        risk = EventRiskEngine.assess("UNKNOWN_XYZ")
        assert risk.overall_risk < 50.0


# ──────────────────────────────────────────────
# EventScenarioEngine
# ──────────────────────────────────────────────

class TestEventScenarioEngine:
    def test_cpi_has_five_scenarios(self):
        scenarios = EventScenarioEngine.generate("CPI")
        assert len(scenarios) == 5

    def test_nfp_includes_all_scenario_types(self):
        scenarios = EventScenarioEngine.generate("NFP")
        types = {s.scenario_type for s in scenarios}
        assert ScenarioType.BASE_CASE in types
        assert ScenarioType.BULL_CASE in types
        assert ScenarioType.BEAR_CASE in types
        assert ScenarioType.TAIL_RISK in types
        assert ScenarioType.BLACK_SWAN in types

    def test_probabilities_sum_to_100(self):
        scenarios = EventScenarioEngine.generate("CPI")
        total = sum(s.probability_pct for s in scenarios)
        assert abs(total - 100.0) < 1.0

    def test_base_case_probability_is_highest(self):
        scenarios = EventScenarioEngine.generate("CPI")
        base = next(s for s in scenarios if s.scenario_type == ScenarioType.BASE_CASE)
        tail = next(s for s in scenarios if s.scenario_type == ScenarioType.TAIL_RISK)
        assert base.probability_pct > tail.probability_pct

    def test_unknown_indicator_returns_default_scenarios(self):
        scenarios = EventScenarioEngine.generate("UNKNOWN_XYZ")
        assert len(scenarios) >= 3


# ──────────────────────────────────────────────
# EventTimelineEngine
# ──────────────────────────────────────────────

class TestEventTimelineEngine:
    def _make_timeline(self):
        from core.intelligence.calendar.models import EventTimeline
        eid = uuid4()
        return EventTimeline(
            event_id=eid,
            indicator="CPI",
            current_stage=EventTimelineStage.T_MINUS_7D,
            scheduled_release=datetime.now(timezone.utc) + timedelta(days=7),
        )

    def test_initialize_at_t_minus_7d(self):
        engine = EventTimelineEngine()
        tl = engine.initialize(self._make_timeline())
        assert tl.current_stage == EventTimelineStage.T_MINUS_7D

    def test_advance_through_full_lifecycle(self):
        engine = EventTimelineEngine()
        tl = engine.initialize(self._make_timeline())
        stages = [
            EventTimelineStage.T_MINUS_3D,
            EventTimelineStage.T_MINUS_24H,
            EventTimelineStage.T_MINUS_1H,
            EventTimelineStage.RELEASED,
            EventTimelineStage.POST_ANALYSIS,
            EventTimelineStage.ARCHIVED,
        ]
        for expected in stages:
            tl = engine.advance(tl.event_id)
            assert tl.current_stage == expected

    def test_advance_past_archived_raises(self):
        engine = EventTimelineEngine()
        tl = engine.initialize(self._make_timeline())
        for _ in range(6):
            tl = engine.advance(tl.event_id)
        with pytest.raises(InvalidEventTransitionError):
            engine.advance(tl.event_id)

    def test_history_records_all_stages(self):
        engine = EventTimelineEngine()
        tl = engine.initialize(self._make_timeline())
        engine.advance(tl.event_id)
        engine.advance(tl.event_id)
        updated = engine.get(tl.event_id)
        assert len(updated.stage_history) == 3  # init + 2 advances


# ──────────────────────────────────────────────
# CalendarConflictEngine
# ──────────────────────────────────────────────

class TestCalendarConflictEngine:
    def _base_time(self) -> datetime:
        return datetime(2026, 8, 1, 8, 30, tzinfo=timezone.utc)

    def test_detects_conflict_within_window(self):
        base = self._base_time()
        events = [
            _make_event("CPI", 0),
            _make_event("ECB_Rate", 0),  # Both at same relative time
        ]
        # Override scheduled_time directly
        events = [
            EconomicEvent(indicator="CPI", source_agency="BLS", scheduled_time=base),
            EconomicEvent(indicator="ECB_Rate", source_agency="ECB", scheduled_time=base + timedelta(minutes=30)),
        ]
        engine = CalendarConflictEngine(window_minutes=90)
        conflicts = engine.detect(events)
        assert len(conflicts) == 1
        assert "CPI" in conflicts[0].events

    def test_no_conflict_outside_window(self):
        base = self._base_time()
        events = [
            EconomicEvent(indicator="CPI", source_agency="BLS", scheduled_time=base),
            EconomicEvent(indicator="Housing_Starts", source_agency="Census", scheduled_time=base + timedelta(hours=3)),
        ]
        engine = CalendarConflictEngine(window_minutes=90)
        conflicts = engine.detect(events)
        assert len(conflicts) == 0

    def test_conflict_warning_message_not_empty(self):
        base = self._base_time()
        events = [
            EconomicEvent(indicator="CPI", source_agency="BLS", scheduled_time=base),
            EconomicEvent(indicator="NFP", source_agency="BLS", scheduled_time=base + timedelta(minutes=10)),
        ]
        engine = CalendarConflictEngine(window_minutes=90)
        conflicts = engine.detect(events)
        assert conflicts[0].warning_message != ""


# ──────────────────────────────────────────────
# EventClusteringEngine
# ──────────────────────────────────────────────

class TestEventClusteringEngine:
    def _wednesday(self) -> datetime:
        # Wednesday = weekday 2
        base = datetime(2026, 8, 5, 8, 30, tzinfo=timezone.utc)
        return base

    def test_high_volatility_week(self):
        wed = self._wednesday()
        events = [
            EconomicEvent(indicator="CPI", source_agency="BLS", scheduled_time=wed),
            EconomicEvent(indicator="NFP", source_agency="BLS", scheduled_time=wed + timedelta(days=1)),
            EconomicEvent(indicator="FOMC", source_agency="Fed", scheduled_time=wed + timedelta(days=2)),
        ]
        cluster = EventClusteringEngine.classify(events, "2026-W32")
        assert cluster.week_type == WeekType.HIGH_VOLATILITY

    def test_quiet_week(self):
        wed = self._wednesday()
        events = [
            EconomicEvent(indicator="UNKNOWN_SURVEY", source_agency="Regional", scheduled_time=wed),
        ]
        cluster = EventClusteringEngine.classify(events, "2026-W32")
        assert cluster.week_type == WeekType.QUIET

    def test_events_categorised_by_day(self):
        wed = self._wednesday()
        events = [
            EconomicEvent(indicator="CPI", source_agency="BLS", scheduled_time=wed),
        ]
        cluster = EventClusteringEngine.classify(events, "2026-W32")
        assert "Wednesday" in cluster.events_by_day
        assert "CPI" in cluster.events_by_day["Wednesday"]


# ──────────────────────────────────────────────
# ReleaseProbabilityEngine
# ──────────────────────────────────────────────

class TestReleaseProbabilityEngine:
    def test_probabilities_sum_to_100(self):
        prob = ReleaseProbabilityEngine.assess("CPI")
        total = prob.prob_beat_pct + prob.prob_inline_pct + prob.prob_miss_pct
        assert abs(total - 100.0) < 1.0

    def test_fomc_has_high_vol_expansion(self):
        prob = ReleaseProbabilityEngine.assess("FOMC")
        assert prob.prob_volatility_expansion_pct >= 80.0

    def test_all_values_in_range(self):
        prob = ReleaseProbabilityEngine.assess("NFP")
        for val in [prob.prob_beat_pct, prob.prob_inline_pct, prob.prob_miss_pct,
                    prob.prob_revision_pct, prob.prob_volatility_expansion_pct]:
            assert 0.0 <= val <= 100.0

    def test_explanation_not_empty(self):
        prob = ReleaseProbabilityEngine.assess("GDP")
        assert len(prob.explanation) > 10


# ──────────────────────────────────────────────
# EventAlertEngine
# ──────────────────────────────────────────────

class TestEventAlertEngine:
    def test_fomc_t_minus_1h_is_critical(self):
        importance = EventImportanceEngine.score("FOMC")
        alert = EventAlertEngine.generate(importance, EventTimelineStage.T_MINUS_1H)
        assert alert.severity == AlertSeverity.CRITICAL

    def test_low_importance_is_info(self):
        importance = EventImportanceEngine.score("UNKNOWN_XYZ")
        alert = EventAlertEngine.generate(importance, EventTimelineStage.T_MINUS_7D)
        assert alert.severity == AlertSeverity.INFO

    def test_alert_contains_affected_departments(self):
        importance = EventImportanceEngine.score("CPI")
        alert = EventAlertEngine.generate(importance, EventTimelineStage.RELEASED)
        assert len(alert.affected_departments) > 0

    def test_action_required_not_empty_for_all_stages(self):
        importance = EventImportanceEngine.score("NFP")
        for stage in EventTimelineStage:
            alert = EventAlertEngine.generate(importance, stage)
            assert len(alert.action_required) > 0


# ──────────────────────────────────────────────
# CalendarIntelligenceEngine (integration)
# ──────────────────────────────────────────────

class TestCalendarIntelligenceEngine:
    def _make_week(self) -> list[EconomicEvent]:
        base = datetime(2026, 8, 5, 8, 30, tzinfo=timezone.utc)
        return [
            EconomicEvent(indicator="CPI",   source_agency="BLS", scheduled_time=base, forecast=3.1),
            EconomicEvent(indicator="NFP",   source_agency="BLS", scheduled_time=base + timedelta(days=1), forecast=180_000),
            EconomicEvent(indicator="FOMC",  source_agency="Fed", scheduled_time=base + timedelta(days=2)),
            EconomicEvent(indicator="PMI",   source_agency="ISM", scheduled_time=base + timedelta(days=3)),
        ]

    def test_enrich_event_returns_calendar_event(self):
        engine = CalendarIntelligenceEngine()
        event = _make_event("CPI", forecast=3.1)
        cal = engine.enrich_event(event)
        assert cal.importance.level == EventImportanceLevel.CRITICAL
        assert len(cal.scenarios) >= 3
        assert cal.timeline.current_stage == EventTimelineStage.T_MINUS_7D

    def test_generate_report_returns_calendar_report(self):
        engine = CalendarIntelligenceEngine()
        report = engine.generate_report(self._make_week(), "2026-W32")
        assert report.dashboard.total_critical >= 2
        assert report.dashboard.week_cluster.week_type == WeekType.HIGH_VOLATILITY

    def test_report_contains_recommendation(self):
        engine = CalendarIntelligenceEngine()
        report = engine.generate_report(self._make_week(), "2026-W32")
        assert len(report.institutional_recommendation) > 10

    def test_conflict_detection_fires_on_close_events(self):
        base = datetime(2026, 8, 5, 8, 30, tzinfo=timezone.utc)
        events = [
            EconomicEvent(indicator="CPI",      source_agency="BLS", scheduled_time=base),
            EconomicEvent(indicator="ECB_Rate", source_agency="ECB", scheduled_time=base + timedelta(minutes=30)),
        ]
        engine = CalendarIntelligenceEngine()
        report = engine.generate_report(events, "2026-W32")
        assert len(report.dashboard.active_conflicts) >= 1

    def test_expectation_whisper_computed_from_forecast(self):
        engine = CalendarIntelligenceEngine()
        event = EconomicEvent(indicator="CPI", source_agency="BLS",
                              scheduled_time=datetime.now(timezone.utc), forecast=3.2)
        cal = engine.enrich_event(event)
        # CPI whisper delta is +0.1 → whisper should be 3.3
        assert cal.expectation.whisper_number is not None
        assert abs(cal.expectation.whisper_number - 3.3) < 0.01

    def test_registry_returns_singleton(self):
        reset_calendar_engine()
        a = get_calendar_engine()
        b = get_calendar_engine()
        assert a is b
        reset_calendar_engine()
