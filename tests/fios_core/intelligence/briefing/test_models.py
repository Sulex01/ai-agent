"""Tests for ExecutiveBrief model — construction, validation, to_presentation_context()."""

from __future__ import annotations

import pytest
from uuid import UUID
from datetime import timezone

from core.intelligence.analysis.result import (
    AnalysisRisk,
    AnalysisSignal,
    DepartmentConflict,
    ExecutiveDecision,
    ConflictType,
    RiskSeverity,
    SignalDirection,
)
from core.intelligence.briefing.models import (
    DepartmentContribution,
    EvidenceItem,
    ExecutiveBrief,
    TradeImplication,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_executive_decision(
    bias: SignalDirection = SignalDirection.BULLISH,
    confidence: float = 75.0,
) -> ExecutiveDecision:
    return ExecutiveDecision(
        market_bias=bias,
        bias_target="USD",
        weighted_confidence=confidence,
        contributing_departments=["macro_v1", "central_bank_v1"],
        conflicting_departments=[],
        top_supporting_evidence=["USD strength driven by hawkish Fed."],
        major_risks=[],
        all_signals=[],
        detected_conflicts=[],
        why_this_decision="Two departments align on USD bullish view.",
    )


def _make_minimal_brief(
    bias: SignalDirection = SignalDirection.BULLISH,
    confidence: float = 75.0,
) -> ExecutiveBrief:
    decision = _make_executive_decision(bias, confidence)
    return ExecutiveBrief(
        query="What is driving USD higher?",
        headline="USD Bullish [HIGH CONFIDENCE] — Central Bank Intelligence Leads Across 2 Departments",
        executive_summary="FIOS assessed 2 departments and produced a Bullish bias.",
        market_bias=bias,
        bias_target="USD",
        confidence=confidence,
        confidence_explanation="Weighted confidence based on CentralBank (1.00) and Macro (0.95).",
        executive_decision=decision,
    )


# ---------------------------------------------------------------------------
# Model construction
# ---------------------------------------------------------------------------


def test_executive_brief_has_uuid():
    brief = _make_minimal_brief()
    assert isinstance(brief.brief_id, UUID)


def test_executive_brief_version_is_10():
    brief = _make_minimal_brief()
    assert brief.version == "1.0"


def test_generated_at_is_utc():
    brief = _make_minimal_brief()
    assert brief.generated_at.tzinfo is not None


def test_brief_is_immutable():
    brief = _make_minimal_brief()
    with pytest.raises(Exception):
        brief.confidence = 50.0  # type: ignore[misc]


def test_confidence_clamped_at_100():
    decision = _make_executive_decision(confidence=100.0)
    brief = ExecutiveBrief(
        query="test",
        headline="H",
        executive_summary="S",
        market_bias=SignalDirection.BULLISH,
        confidence=100.0,
        confidence_explanation="Full confidence.",
        executive_decision=decision,
    )
    assert brief.confidence == 100.0


def test_confidence_cannot_exceed_100():
    decision = _make_executive_decision()
    with pytest.raises(Exception):
        ExecutiveBrief(
            query="test",
            headline="H",
            executive_summary="S",
            market_bias=SignalDirection.BULLISH,
            confidence=101.0,  # invalid
            confidence_explanation="CE",
            executive_decision=decision,
        )


def test_default_collections_are_empty():
    brief = _make_minimal_brief()
    assert brief.supporting_evidence == []
    assert brief.conflicting_evidence == []
    assert brief.major_risks == []
    assert brief.trade_implications == []
    assert brief.alternative_scenarios == []
    assert brief.key_events_to_watch == []
    assert brief.department_contributions == []


def test_is_partial_defaults_false():
    brief = _make_minimal_brief()
    assert brief.is_partial is False


# ---------------------------------------------------------------------------
# EvidenceItem
# ---------------------------------------------------------------------------


def test_evidence_item_immutable():
    item = EvidenceItem(
        source_department="Macro",
        headline="USD bullish.",
        weight=0.95,
        supports_consensus=True,
    )
    with pytest.raises(Exception):
        item.weight = 0.5  # type: ignore[misc]


def test_evidence_item_weight_range():
    with pytest.raises(Exception):
        EvidenceItem(
            source_department="Macro",
            headline="test",
            weight=1.5,  # invalid
            supports_consensus=True,
        )


# ---------------------------------------------------------------------------
# TradeImplication
# ---------------------------------------------------------------------------


def test_trade_implication_direction():
    impl = TradeImplication(
        asset_or_pair="EURUSD",
        direction=SignalDirection.BEARISH,
        rationale="USD strength vs EUR weakness.",
        conviction=80.0,
        time_horizon="SHORT_TERM",
    )
    assert impl.direction == SignalDirection.BEARISH


# ---------------------------------------------------------------------------
# DepartmentContribution
# ---------------------------------------------------------------------------


def test_department_contribution_weighted_score():
    contrib = DepartmentContribution(
        department_id="macro_v1",
        department_name="Macroeconomic Research",
        department_weight=0.95,
        market_bias=SignalDirection.BULLISH,
        confidence=80.0,
        weighted_score=0.95 * 0.80,
    )
    assert contrib.weighted_score == pytest.approx(0.76, abs=0.001)


# ---------------------------------------------------------------------------
# to_presentation_context()
# ---------------------------------------------------------------------------


def test_to_presentation_context_contains_query():
    brief = _make_minimal_brief()
    ctx = brief.to_presentation_context()
    assert "What is driving USD higher?" in ctx


def test_to_presentation_context_contains_bias():
    brief = _make_minimal_brief(bias=SignalDirection.BULLISH)
    ctx = brief.to_presentation_context()
    assert "BULLISH" in ctx


def test_to_presentation_context_contains_confidence():
    brief = _make_minimal_brief(confidence=82.5)
    ctx = brief.to_presentation_context()
    assert "82.5" in ctx


def test_to_presentation_context_contains_headline():
    brief = _make_minimal_brief()
    ctx = brief.to_presentation_context()
    assert "HEADLINE:" in ctx


def test_to_presentation_context_includes_risks():
    decision = _make_executive_decision()
    risk = AnalysisRisk(
        department_id="macro_v1",
        description="Systemic banking crisis risk.",
        severity=RiskSeverity.CRITICAL,
        probability=0.25,
    )
    brief = ExecutiveBrief(
        query="Risk test",
        headline="H",
        executive_summary="S",
        market_bias=SignalDirection.BULLISH,
        confidence=75.0,
        confidence_explanation="CE",
        major_risks=[risk],
        executive_decision=decision,
    )
    ctx = brief.to_presentation_context()
    assert "MAJOR RISKS" in ctx
    assert "Systemic banking crisis risk." in ctx


def test_to_presentation_context_partial_note_when_partial():
    decision = _make_executive_decision()
    brief = ExecutiveBrief(
        query="Partial test",
        headline="H",
        executive_summary="S",
        market_bias=SignalDirection.NEUTRAL,
        confidence=60.0,
        confidence_explanation="CE",
        is_partial=True,
        failed_department_count=1,
        executive_decision=decision,
    )
    ctx = brief.to_presentation_context()
    assert "partial" in ctx.lower() or "failed" in ctx.lower()


def test_to_presentation_context_includes_trade_implications():
    decision = _make_executive_decision()
    impl = TradeImplication(
        asset_or_pair="EURUSD",
        direction=SignalDirection.BEARISH,
        rationale="Fed vs ECB divergence.",
        conviction=80.0,
        time_horizon="SHORT_TERM",
    )
    brief = ExecutiveBrief(
        query="Trade test",
        headline="H",
        executive_summary="S",
        market_bias=SignalDirection.BEARISH,
        confidence=80.0,
        confidence_explanation="CE",
        trade_implications=[impl],
        executive_decision=decision,
    )
    ctx = brief.to_presentation_context()
    assert "TRADE IMPLICATIONS" in ctx
    assert "EURUSD" in ctx
