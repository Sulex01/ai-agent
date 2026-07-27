"""Tests for InstitutionalDecisionEngine — weighting, conflicts, confidence, escalation."""

from __future__ import annotations

import pytest

from core.intelligence.analysis.institutional_decision_engine import InstitutionalDecisionEngine
from core.intelligence.analysis.result import (
    AnalysisRisk,
    ConflictType,
    DepartmentDecision,
    RiskSeverity,
    SignalDirection,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_decision(
    dept_id: str,
    bias: SignalDirection,
    confidence: float,
    weight: float,
    priority: int = 50,
    narrative: str = "",
    risks: list[AnalysisRisk] | None = None,
) -> DepartmentDecision:
    return DepartmentDecision(
        department_id=dept_id,
        department_name=f"Dept {dept_id}",
        department_weight=weight,
        market_bias=bias,
        bias_target="USD",
        confidence=confidence,
        priority=priority,
        narrative=narrative,
        risks=risks or [],
    )


# ---------------------------------------------------------------------------
# Weighted confidence
# ---------------------------------------------------------------------------


def test_weighted_confidence_is_not_simple_average():
    """Central bank (weight=1.00, confidence=90) vs sentiment (weight=0.40, confidence=50).
    Simple avg = 70.0; weighted = (90×1.0 + 50×0.4)/(1.0+0.4) = 110/1.4 ≈ 78.57
    """
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("central_bank_v1", SignalDirection.BULLISH, 90.0, weight=1.00),
        _make_decision("sentiment_v1", SignalDirection.BULLISH, 50.0, weight=0.40),
    ]
    result = engine.decide(decisions)
    simple_average = 70.0
    assert result.weighted_confidence != simple_average
    assert abs(result.weighted_confidence - 78.57) < 0.5, (
        f"Expected ~78.57, got {result.weighted_confidence}"
    )


def test_single_department_confidence_equals_that_department():
    engine = InstitutionalDecisionEngine()
    decisions = [_make_decision("macro_v1", SignalDirection.BULLISH, 85.0, weight=0.95)]
    result = engine.decide(decisions)
    assert result.weighted_confidence == pytest.approx(85.0, abs=0.01)


def test_all_zero_weights_returns_zero_confidence():
    engine = InstitutionalDecisionEngine()
    decisions = [_make_decision("d1", SignalDirection.NEUTRAL, 80.0, weight=0.0)]
    result = engine.decide(decisions)
    assert result.weighted_confidence == 0.0


# ---------------------------------------------------------------------------
# Bias aggregation
# ---------------------------------------------------------------------------


def test_majority_bullish_wins():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("d1", SignalDirection.BULLISH, 80.0, weight=0.90),
        _make_decision("d2", SignalDirection.BULLISH, 75.0, weight=0.95),
        _make_decision("d3", SignalDirection.BEARISH, 70.0, weight=0.80),
    ]
    result = engine.decide(decisions)
    assert result.market_bias == SignalDirection.BULLISH


def test_majority_bearish_wins():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("d1", SignalDirection.BEARISH, 85.0, weight=1.00),
        _make_decision("d2", SignalDirection.BEARISH, 80.0, weight=0.95),
        _make_decision("d3", SignalDirection.BULLISH, 70.0, weight=0.40),
    ]
    result = engine.decide(decisions)
    assert result.market_bias == SignalDirection.BEARISH


def test_balanced_bullish_bearish_returns_mixed():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("d1", SignalDirection.BULLISH, 75.0, weight=0.80),
        _make_decision("d2", SignalDirection.BEARISH, 75.0, weight=0.80),
    ]
    result = engine.decide(decisions)
    assert result.market_bias == SignalDirection.MIXED


def test_all_neutral_returns_neutral():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("d1", SignalDirection.NEUTRAL, 60.0, weight=0.80),
        _make_decision("d2", SignalDirection.NEUTRAL, 65.0, weight=0.70),
    ]
    result = engine.decide(decisions)
    assert result.market_bias == SignalDirection.NEUTRAL


# ---------------------------------------------------------------------------
# Conflict detection
# ---------------------------------------------------------------------------


def test_directional_conflict_detected():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("macro_v1", SignalDirection.BULLISH, 80.0, weight=0.95),
        _make_decision("central_bank_v1", SignalDirection.BEARISH, 85.0, weight=1.00),
    ]
    result = engine.decide(decisions)
    directional_conflicts = [
        c for c in result.detected_conflicts if c.conflict_type == ConflictType.DIRECTIONAL
    ]
    assert len(directional_conflicts) >= 1
    assert "macro_v1" in result.conflicting_departments or "central_bank_v1" in result.conflicting_departments


def test_policy_conflict_detected_from_narrative():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("d1", SignalDirection.BULLISH, 80.0, weight=0.95,
                       narrative="Clearly hawkish tightening regime expected."),
        _make_decision("d2", SignalDirection.NEUTRAL, 75.0, weight=0.80,
                       narrative="Strong dovish signal from rate cut expectations."),
    ]
    result = engine.decide(decisions)
    policy_conflicts = [
        c for c in result.detected_conflicts if c.conflict_type == ConflictType.POLICY
    ]
    assert len(policy_conflicts) >= 1


def test_no_conflict_when_all_agree():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("d1", SignalDirection.BULLISH, 80.0, weight=0.95),
        _make_decision("d2", SignalDirection.BULLISH, 85.0, weight=1.00),
        _make_decision("d3", SignalDirection.BULLISH, 75.0, weight=0.80),
    ]
    result = engine.decide(decisions)
    directional_conflicts = [
        c for c in result.detected_conflicts if c.conflict_type == ConflictType.DIRECTIONAL
    ]
    assert len(directional_conflicts) == 0
    assert result.conflicting_departments == []


# ---------------------------------------------------------------------------
# Priority ranking
# ---------------------------------------------------------------------------


def test_priority_ranking_highest_weight_first():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("sentiment_v1", SignalDirection.BULLISH, 70.0, weight=0.40),
        _make_decision("central_bank_v1", SignalDirection.BULLISH, 85.0, weight=1.00),
        _make_decision("macro_v1", SignalDirection.BULLISH, 80.0, weight=0.95),
    ]
    result = engine.decide(decisions)
    # central_bank has highest weight × confidence → should rank first
    assert result.priority_ranking[0] == "central_bank_v1"
    assert result.priority_ranking[1] == "macro_v1"
    assert result.priority_ranking[2] == "sentiment_v1"


# ---------------------------------------------------------------------------
# Risk escalation
# ---------------------------------------------------------------------------


def test_critical_risks_are_escalated():
    engine = InstitutionalDecisionEngine()
    critical_risk = AnalysisRisk(
        department_id="macro_v1",
        description="Systemic bank failure risk detected.",
        severity=RiskSeverity.CRITICAL,
        probability=0.30,
    )
    medium_risk = AnalysisRisk(
        department_id="macro_v1",
        description="Minor data revision risk.",
        severity=RiskSeverity.MEDIUM,
        probability=0.50,
    )
    decisions = [
        _make_decision("macro_v1", SignalDirection.BULLISH, 80.0, weight=0.95,
                       risks=[critical_risk, medium_risk]),
    ]
    result = engine.decide(decisions)
    escalated_severities = {r.severity for r in result.major_risks}
    assert RiskSeverity.CRITICAL in escalated_severities
    # MEDIUM risks should NOT appear in escalated list
    assert RiskSeverity.MEDIUM not in escalated_severities


def test_high_risks_are_escalated():
    engine = InstitutionalDecisionEngine()
    high_risk = AnalysisRisk(
        department_id="central_bank_v1",
        description="Surprise Fed rate decision risk.",
        severity=RiskSeverity.HIGH,
        probability=0.45,
    )
    decisions = [
        _make_decision("central_bank_v1", SignalDirection.NEUTRAL, 70.0, weight=1.00,
                       risks=[high_risk]),
    ]
    result = engine.decide(decisions)
    assert any(r.severity == RiskSeverity.HIGH for r in result.major_risks)


def test_critical_risks_appear_before_high_risks():
    engine = InstitutionalDecisionEngine()
    high_risk = AnalysisRisk(
        department_id="d1",
        description="High risk.",
        severity=RiskSeverity.HIGH,
        probability=0.80,
    )
    critical_risk = AnalysisRisk(
        department_id="d1",
        description="Critical risk.",
        severity=RiskSeverity.CRITICAL,
        probability=0.20,
    )
    decisions = [
        _make_decision("d1", SignalDirection.BULLISH, 70.0, weight=0.80,
                       risks=[high_risk, critical_risk]),
    ]
    result = engine.decide(decisions)
    assert result.major_risks[0].severity == RiskSeverity.CRITICAL


# ---------------------------------------------------------------------------
# Insufficient data
# ---------------------------------------------------------------------------


def test_empty_decisions_returns_neutral_decision():
    engine = InstitutionalDecisionEngine()
    result = engine.decide([])
    assert result.market_bias == SignalDirection.NEUTRAL
    assert result.weighted_confidence == 0.0
    assert result.contributing_departments == []
    assert "Insufficient" in result.why_this_decision


def test_contributing_departments_populated():
    engine = InstitutionalDecisionEngine()
    decisions = [
        _make_decision("macro_v1", SignalDirection.BULLISH, 80.0, weight=0.95),
        _make_decision("central_bank_v1", SignalDirection.BULLISH, 85.0, weight=1.00),
    ]
    result = engine.decide(decisions)
    assert "macro_v1" in result.contributing_departments
    assert "central_bank_v1" in result.contributing_departments


# ---------------------------------------------------------------------------
# Explainability
# ---------------------------------------------------------------------------


def test_why_this_decision_is_populated():
    engine = InstitutionalDecisionEngine()
    decisions = [_make_decision("macro_v1", SignalDirection.BULLISH, 80.0, weight=0.95)]
    result = engine.decide(decisions)
    assert len(result.why_this_decision) > 50
    assert "Macroeconomic" in result.why_this_decision or "macro_v1" in result.why_this_decision


# ---------------------------------------------------------------------------
# UnifiedAnalysis / build_unified_analysis
# ---------------------------------------------------------------------------


def test_build_unified_analysis_produces_reasoning_context():
    from core.intelligence.analysis.result import ExecutionReport

    engine = InstitutionalDecisionEngine()
    decisions = [_make_decision("macro_v1", SignalDirection.BULLISH, 80.0, weight=0.95)]
    report = ExecutionReport(query="test query", decisions=decisions)
    unified = engine.build_unified_analysis("test query", report)

    context_str = unified.to_reasoning_context()
    assert "QUERY:" in context_str
    assert "INSTITUTIONAL BIAS:" in context_str
    assert "WEIGHTED CONFIDENCE:" in context_str
