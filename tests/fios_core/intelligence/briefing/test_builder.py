"""Tests for ExecutiveBriefBuilder — deterministic transformation, no LLM."""

from __future__ import annotations

import pytest

from core.intelligence.analysis.result import (
    AnalysisFinding,
    AnalysisRisk,
    AnalysisSignal,
    DepartmentConflict,
    DepartmentDecision,
    ExecutionReport,
    ExecutiveDecision,
    ConflictType,
    FailedDepartmentRecord,
    RiskSeverity,
    SignalDirection,
)
from core.intelligence.briefing.builder import ExecutiveBriefBuilder
from core.intelligence.briefing.exceptions import (
    BriefingBuildError,
    InsufficientIntelligenceError,
)
from core.intelligence.briefing.models import ExecutiveBrief
from core.intelligence.context.models import IntelligenceContext, MarketSnapshotSummary


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_context(query: str = "What is driving USD?") -> IntelligenceContext:
    return IntelligenceContext(
        query=query,
        market=MarketSnapshotSummary(regime="TRENDING"),
    )


def _make_decision(
    bias: SignalDirection = SignalDirection.BULLISH,
    confidence: float = 80.0,
    weight: float = 0.95,
    dept_id: str = "macro_v1",
    dept_name: str = "Macroeconomic Research",
    narrative: str = "USD is bullish driven by hawkish Fed.",
    findings: list | None = None,
    risks: list | None = None,
    signals: list | None = None,
) -> DepartmentDecision:
    return DepartmentDecision(
        department_id=dept_id,
        department_name=dept_name,
        department_weight=weight,
        market_bias=bias,
        bias_target="USD",
        confidence=confidence,
        priority=90,
        narrative=narrative,
        findings=findings or [],
        risks=risks or [],
        signals=signals or [],
    )


def _make_executive_decision(
    bias: SignalDirection = SignalDirection.BULLISH,
    confidence: float = 80.0,
    conflicts: list | None = None,
    risks: list | None = None,
    signals: list | None = None,
    contributing: list | None = None,
    conflicting: list | None = None,
    why: str = "Central Bank leads with hawkish stance.",
) -> ExecutiveDecision:
    return ExecutiveDecision(
        market_bias=bias,
        bias_target="USD",
        weighted_confidence=confidence,
        contributing_departments=contributing or ["macro_v1", "central_bank_v1"],
        conflicting_departments=conflicting or [],
        top_supporting_evidence=["Fed hawkish, USD bullish."],
        major_risks=risks or [],
        all_signals=signals or [],
        detected_conflicts=conflicts or [],
        why_this_decision=why,
    )


def _make_report(
    decisions: list[DepartmentDecision] | None = None,
    failures: list[FailedDepartmentRecord] | None = None,
    query: str = "What is driving USD?",
) -> ExecutionReport:
    return ExecutionReport(
        query=query,
        decisions=decisions or [],
        failures=failures or [],
    )


# ---------------------------------------------------------------------------
# Core build
# ---------------------------------------------------------------------------


def test_builder_returns_executive_brief():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision()
    report = _make_report(decisions=[_make_decision()])
    context = _make_context()
    brief = builder.build(decision, report, context)
    assert isinstance(brief, ExecutiveBrief)


def test_builder_preserves_query():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision()
    report = _make_report(decisions=[_make_decision()])
    context = _make_context("What is driving EURUSD?")
    brief = builder.build(decision, report, context)
    assert brief.query == "What is driving EURUSD?"


def test_builder_sets_market_bias_from_decision():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision(bias=SignalDirection.BEARISH)
    report = _make_report(decisions=[_make_decision(bias=SignalDirection.BEARISH)])
    brief = builder.build(decision, report, _make_context())
    assert brief.market_bias == SignalDirection.BEARISH


def test_builder_sets_confidence_from_decision():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision(confidence=88.5)
    report = _make_report(decisions=[_make_decision(confidence=88.5)])
    brief = builder.build(decision, report, _make_context())
    assert brief.confidence == pytest.approx(88.5)


# ---------------------------------------------------------------------------
# Headline generation
# ---------------------------------------------------------------------------


def test_headline_contains_bias():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision(bias=SignalDirection.BULLISH)
    report = _make_report(decisions=[_make_decision()])
    brief = builder.build(decision, report, _make_context())
    assert "BULLISH" in brief.headline or "Bullish" in brief.headline


def test_headline_contains_department_count():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision()
    d1 = _make_decision(dept_id="macro_v1", dept_name="Macro")
    d2 = _make_decision(dept_id="cb_v1", dept_name="CentralBank", weight=1.0, confidence=85.0)
    report = _make_report(decisions=[d1, d2])
    brief = builder.build(decision, report, _make_context())
    assert "2" in brief.headline


def test_headline_contains_confidence_tier():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision(confidence=85.0)
    report = _make_report(decisions=[_make_decision(confidence=85.0)])
    brief = builder.build(decision, report, _make_context())
    assert "HIGH" in brief.headline


def test_headline_conflict_note_when_conflicts():
    builder = ExecutiveBriefBuilder()
    conflict = DepartmentConflict(
        conflict_type=ConflictType.DIRECTIONAL,
        department_a="macro_v1",
        department_b="correlation_v1",
        description="Macro bullish vs Correlation bearish.",
        severity=RiskSeverity.MEDIUM,
    )
    decision = _make_executive_decision(
        conflicts=[conflict],
        conflicting=["correlation_v1"],
    )
    report = _make_report(decisions=[_make_decision()])
    brief = builder.build(decision, report, _make_context())
    assert "Conflict" in brief.headline or "conflict" in brief.headline.lower()


# ---------------------------------------------------------------------------
# Executive summary
# ---------------------------------------------------------------------------


def test_executive_summary_mentions_department_count():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision()
    report = _make_report(decisions=[_make_decision()])
    brief = builder.build(decision, report, _make_context())
    assert "1" in brief.executive_summary


def test_executive_summary_mentions_partial_when_failures():
    builder = ExecutiveBriefBuilder()
    failure = FailedDepartmentRecord(
        department_id="failing_v1",
        department_name="Failing",
        error_type="RuntimeError",
        error_message="Simulated.",
    )
    decision = _make_executive_decision()
    report = _make_report(decisions=[_make_decision()], failures=[failure])
    brief = builder.build(decision, report, _make_context())
    assert "partial" in brief.executive_summary.lower() or "failed" in brief.executive_summary.lower()


# ---------------------------------------------------------------------------
# Confidence explanation
# ---------------------------------------------------------------------------


def test_confidence_explanation_contains_formula():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision()
    report = _make_report(decisions=[_make_decision()])
    brief = builder.build(decision, report, _make_context())
    assert "weight" in brief.confidence_explanation.lower()


# ---------------------------------------------------------------------------
# Evidence partitioning
# ---------------------------------------------------------------------------


def test_supporting_evidence_populated_from_findings():
    builder = ExecutiveBriefBuilder()
    finding = AnalysisFinding(
        department_id="macro_v1",
        headline="USD strength confirmed.",
        detail="Strong NFP data supports USD.",
        importance=0.9,
    )
    dept = _make_decision(bias=SignalDirection.BULLISH, findings=[finding])
    decision = _make_executive_decision(bias=SignalDirection.BULLISH)
    report = _make_report(decisions=[dept])
    brief = builder.build(decision, report, _make_context())
    assert len(brief.supporting_evidence) >= 1
    assert "USD strength confirmed." in brief.supporting_evidence[0].headline


def test_conflicting_evidence_separated():
    builder = ExecutiveBriefBuilder()
    bullish_dept = _make_decision(
        dept_id="macro_v1",
        bias=SignalDirection.BULLISH,
        narrative="USD bullish on hawkish Fed.",
    )
    bearish_dept = _make_decision(
        dept_id="correlation_v1",
        dept_name="Correlation",
        weight=0.80,
        bias=SignalDirection.BEARISH,
        narrative="Risk-off regime suggests USD sell.",
    )
    decision = _make_executive_decision(
        bias=SignalDirection.BULLISH,
        conflicting=["correlation_v1"],
    )
    report = _make_report(decisions=[bullish_dept, bearish_dept])
    brief = builder.build(decision, report, _make_context())
    # Supporting should contain macro (bullish = supports consensus)
    supporting_depts = {e.source_department for e in brief.supporting_evidence}
    assert "Macroeconomic Research" in supporting_depts


# ---------------------------------------------------------------------------
# Department contributions
# ---------------------------------------------------------------------------


def test_contributions_sorted_by_weighted_score_desc():
    builder = ExecutiveBriefBuilder()
    d_high = _make_decision(dept_id="cb_v1", dept_name="CentralBank", weight=1.00, confidence=90.0)
    d_low  = _make_decision(dept_id="macro_v1", dept_name="Macro", weight=0.95, confidence=60.0)
    decision = _make_executive_decision(
        contributing=["cb_v1", "macro_v1"]
    )
    report = _make_report(decisions=[d_low, d_high])  # intentionally unordered
    brief = builder.build(decision, report, _make_context())
    # cb_v1: 1.00 × 0.90 = 0.90 > macro: 0.95 × 0.60 = 0.57
    assert brief.department_contributions[0].department_id == "cb_v1"
    assert brief.department_contributions[1].department_id == "macro_v1"


# ---------------------------------------------------------------------------
# Trade implications
# ---------------------------------------------------------------------------


def test_trade_implication_derived_from_signals():
    signal = AnalysisSignal(
        department_id="cb_v1",
        direction=SignalDirection.BULLISH,
        asset_or_pair="USD",
        strength=0.90,
        conviction=88.0,
        rationale="Fed hawkish — USD bullish.",
    )
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision(signals=[signal])
    report = _make_report(decisions=[_make_decision()])
    brief = builder.build(decision, report, _make_context())
    usd_implications = [i for i in brief.trade_implications if i.asset_or_pair == "USD"]
    assert len(usd_implications) >= 1
    assert usd_implications[0].direction == SignalDirection.BULLISH


def test_trade_implication_fallback_when_no_signals():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision(
        bias=SignalDirection.BULLISH,
        signals=[],
    )
    report = _make_report(decisions=[_make_decision()])
    brief = builder.build(decision, report, _make_context())
    # Should emit generic implication from bias target
    assert len(brief.trade_implications) >= 1
    assert brief.trade_implications[0].asset_or_pair == "USD"


# ---------------------------------------------------------------------------
# Alternative scenarios
# ---------------------------------------------------------------------------


def test_alternative_scenarios_from_conflicts():
    conflict = DepartmentConflict(
        conflict_type=ConflictType.DIRECTIONAL,
        department_a="macro_v1",
        department_b="correlation_v1",
        description="Correlation signals bearish while Macro signals bullish.",
        severity=RiskSeverity.MEDIUM,
    )
    bearish_dept = _make_decision(
        dept_id="correlation_v1",
        dept_name="Correlation",
        weight=0.80,
        bias=SignalDirection.BEARISH,
    )
    decision = _make_executive_decision(
        conflicts=[conflict],
        conflicting=["correlation_v1"],
    )
    report = _make_report(decisions=[_make_decision(), bearish_dept])
    builder = ExecutiveBriefBuilder()
    brief = builder.build(decision, report, _make_context())
    assert len(brief.alternative_scenarios) >= 1
    assert "DIRECTIONAL" in brief.alternative_scenarios[0]


# ---------------------------------------------------------------------------
# Insufficient intelligence
# ---------------------------------------------------------------------------


def test_raises_insufficient_when_no_departments_and_zero_confidence():
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision(confidence=0.0)
    decision = ExecutiveDecision(
        market_bias=SignalDirection.NEUTRAL,
        weighted_confidence=0.0,
        contributing_departments=[],
        conflicting_departments=[],
        top_supporting_evidence=[],
        major_risks=[],
        all_signals=[],
        detected_conflicts=[],
        why_this_decision="Insufficient data.",
    )
    report = _make_report(decisions=[])
    with pytest.raises(InsufficientIntelligenceError):
        builder.build(decision, report, _make_context())


# ---------------------------------------------------------------------------
# Metadata
# ---------------------------------------------------------------------------


def test_brief_department_count_matches_decisions():
    builder = ExecutiveBriefBuilder()
    d1 = _make_decision(dept_id="macro_v1")
    d2 = _make_decision(dept_id="cb_v1", weight=1.00, confidence=85.0)
    decision = _make_executive_decision()
    report = _make_report(decisions=[d1, d2])
    brief = builder.build(decision, report, _make_context())
    assert brief.department_count == 2


def test_brief_is_partial_when_failures_exist():
    builder = ExecutiveBriefBuilder()
    failure = FailedDepartmentRecord(
        department_id="failing_v1",
        department_name="Failing",
        error_type="RuntimeError",
        error_message="Simulated.",
    )
    decision = _make_executive_decision()
    report = _make_report(decisions=[_make_decision()], failures=[failure])
    brief = builder.build(decision, report, _make_context())
    assert brief.is_partial is True
    assert brief.failed_department_count == 1


def test_brief_conflict_count_matches_detected_conflicts():
    conflict = DepartmentConflict(
        conflict_type=ConflictType.DIRECTIONAL,
        department_a="a",
        department_b="b",
        description="Conflict.",
    )
    builder = ExecutiveBriefBuilder()
    decision = _make_executive_decision(conflicts=[conflict])
    report = _make_report(decisions=[_make_decision()])
    brief = builder.build(decision, report, _make_context())
    assert brief.conflict_count == 1
