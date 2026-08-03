"""Tests for department adapters — macro, central_bank, correlation.

These tests verify the adapter mapping layer (dict → DepartmentDecision)
without hitting the real LLM. The legacy ``run_*`` functions are mocked.
"""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from core.intelligence.analysis.departments.central_bank_department import CentralBankAnalysisDepartment
from core.intelligence.analysis.departments.correlation_department import CorrelationAnalysisDepartment
from core.intelligence.analysis.departments.macro_department import MacroAnalysisDepartment
from core.intelligence.analysis.result import (
    AnalysisFinding,
    AnalysisRisk,
    DepartmentDecision,
    RiskSeverity,
    SignalDirection,
)
from core.intelligence.context.models import IntelligenceContext, MarketSnapshotSummary


# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------


def _make_context(query: str = "What is driving USD?") -> IntelligenceContext:
    return IntelligenceContext(
        query=query,
        market=MarketSnapshotSummary(regime="TRENDING"),
    )


def _mock_raw(report: str = "Markets are bullish.", confidence: float = 75.0) -> dict:
    return {
        "department": "Test Dept",
        "agent_id": "test_v1",
        "report": report,
        "confidence": confidence,
    }


# ---------------------------------------------------------------------------
# MacroAnalysisDepartment
# ---------------------------------------------------------------------------


class TestMacroAnalysisDepartment:

    def test_department_id_and_name(self):
        dept = MacroAnalysisDepartment()
        assert dept.department_id == "macro_v1"
        assert "Macro" in dept.department_name

    def test_department_weight_is_095(self):
        dept = MacroAnalysisDepartment()
        assert dept.department_weight == pytest.approx(0.95)

    @pytest.mark.asyncio
    async def test_analyze_returns_department_decision(self):
        dept = MacroAnalysisDepartment()
        context = _make_context()
        mock_decision = DepartmentDecision(
            department_id="macro_intelligence_engine",
            department_name="Macro Intelligence Engine",
            department_weight=0.95,
            market_bias=SignalDirection.BULLISH,
            confidence=80.0,
            priority=1,
            evidence=["Bullish macro conditions"],
        )
        with patch.object(dept._native_engine, "analyze", new_callable=AsyncMock, return_value=mock_decision):
            decision = await dept.analyze(context)

        assert isinstance(decision, DepartmentDecision)
        assert decision.department_id == "macro_v1"
        assert decision.confidence == 80.0
        assert decision.department_weight == pytest.approx(0.95)

    @pytest.mark.asyncio
    async def test_bullish_narrative_infers_bullish_bias(self):
        dept = MacroAnalysisDepartment()
        context = _make_context()
        mock_decision = DepartmentDecision(
            department_id="macro_intelligence_engine",
            department_name="Macro Intelligence Engine",
            department_weight=0.95,
            market_bias=SignalDirection.BULLISH,
            confidence=80.0,
            priority=1,
            evidence=["Strong bullish momentum"],
        )
        with patch.object(dept._native_engine, "analyze", new_callable=AsyncMock, return_value=mock_decision):
            decision = await dept.analyze(context)
        assert decision.market_bias == SignalDirection.BULLISH

    @pytest.mark.asyncio
    async def test_bearish_narrative_infers_bearish_bias(self):
        dept = MacroAnalysisDepartment()
        context = _make_context()
        mock_decision = DepartmentDecision(
            department_id="macro_intelligence_engine",
            department_name="Macro Intelligence Engine",
            department_weight=0.95,
            market_bias=SignalDirection.BEARISH,
            confidence=70.0,
            priority=1,
            evidence=["Bearish conditions"],
        )
        with patch.object(dept._native_engine, "analyze", new_callable=AsyncMock, return_value=mock_decision):
            decision = await dept.analyze(context)
        assert decision.market_bias == SignalDirection.BEARISH

    @pytest.mark.asyncio
    async def test_low_confidence_generates_medium_risk(self):
        dept = MacroAnalysisDepartment()
        context = _make_context()
        mock_decision = DepartmentDecision(
            department_id="macro_intelligence_engine",
            department_name="Macro Intelligence Engine",
            department_weight=0.95,
            market_bias=SignalDirection.NEUTRAL,
            confidence=55.0,
            priority=1,
            risks=[AnalysisRisk(department_id="macro_intelligence_engine", severity=RiskSeverity.MEDIUM, description="Low confidence")],
        )
        with patch.object(dept._native_engine, "analyze", new_callable=AsyncMock, return_value=mock_decision):
            decision = await dept.analyze(context)
        assert any(r.severity == RiskSeverity.MEDIUM for r in decision.risks)

    @pytest.mark.asyncio
    async def test_findings_populated_from_narrative(self):
        dept = MacroAnalysisDepartment()
        context = _make_context()
        mock_decision = DepartmentDecision(
            department_id="macro_intelligence_engine",
            department_name="Macro Intelligence Engine",
            department_weight=0.95,
            market_bias=SignalDirection.BULLISH,
            confidence=80.0,
            priority=1,
            findings=[AnalysisFinding(department_id="macro_intelligence_engine", headline="US economy outperforming", detail="strong GDP growth")],
        )
        with patch.object(dept._native_engine, "analyze", new_callable=AsyncMock, return_value=mock_decision):
            decision = await dept.analyze(context)
        assert len(decision.findings) >= 1
        assert "US economy" in decision.findings[0].headline


# ---------------------------------------------------------------------------
# CentralBankAnalysisDepartment
# ---------------------------------------------------------------------------


class TestCentralBankAnalysisDepartment:

    def test_department_id_and_name(self):
        dept = CentralBankAnalysisDepartment()
        assert dept.department_id == "central_bank_v1"
        assert "Central Bank" in dept.department_name

    def test_department_weight_is_100(self):
        """Central bank has the highest institutional weight."""
        dept = CentralBankAnalysisDepartment()
        assert dept.department_weight == pytest.approx(1.00)

    @pytest.mark.asyncio
    async def test_analyze_returns_department_decision(self):
        dept = CentralBankAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw("Fed signals hawkish stance with rate hike expectations.", 85.0)
        with patch(
            "core.intelligence.analysis.departments.central_bank_department.run_central_bank_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)

        assert isinstance(decision, DepartmentDecision)
        assert decision.department_id == "central_bank_v1"
        assert decision.department_weight == pytest.approx(1.00)
        assert decision.priority == 100

    @pytest.mark.asyncio
    async def test_hawkish_narrative_infers_bullish_bias(self):
        dept = CentralBankAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw("Hawkish Fed with rate hike imminent, tightening cycle.", 88.0)
        with patch(
            "core.intelligence.analysis.departments.central_bank_department.run_central_bank_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)
        assert decision.market_bias == SignalDirection.BULLISH

    @pytest.mark.asyncio
    async def test_dovish_narrative_infers_bearish_bias(self):
        dept = CentralBankAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw("Dovish pivot expected. Rate cut probability rising.", 80.0)
        with patch(
            "core.intelligence.analysis.departments.central_bank_department.run_central_bank_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)
        assert decision.market_bias == SignalDirection.BEARISH

    @pytest.mark.asyncio
    async def test_hawkish_narrative_emits_usd_bullish_signal(self):
        dept = CentralBankAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw("Clearly hawkish tightening cycle confirmed.", 85.0)
        with patch(
            "core.intelligence.analysis.departments.central_bank_department.run_central_bank_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)
        usd_signals = [s for s in decision.signals if s.asset_or_pair == "USD"]
        assert len(usd_signals) >= 1
        assert usd_signals[0].direction == SignalDirection.BULLISH

    @pytest.mark.asyncio
    async def test_uncertainty_escalates_high_risk(self):
        dept = CentralBankAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw("Fed policy direction is uncertain and conflicting signals persist.", 75.0)
        with patch(
            "core.intelligence.analysis.departments.central_bank_department.run_central_bank_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)
        high_risks = [r for r in decision.risks if r.severity == RiskSeverity.HIGH]
        assert len(high_risks) >= 1


# ---------------------------------------------------------------------------
# CorrelationAnalysisDepartment
# ---------------------------------------------------------------------------


class TestCorrelationAnalysisDepartment:

    def test_department_id_and_name(self):
        dept = CorrelationAnalysisDepartment()
        assert dept.department_id == "correlation_v1"
        assert "Correlation" in dept.department_name

    def test_department_weight_is_080(self):
        dept = CorrelationAnalysisDepartment()
        assert dept.department_weight == pytest.approx(0.80)

    @pytest.mark.asyncio
    async def test_analyze_returns_department_decision(self):
        dept = CorrelationAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw("Risk-on regime confirmed across multiple asset classes.", 75.0)
        with patch(
            "core.intelligence.analysis.departments.correlation_department.run_correlation_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)

        assert isinstance(decision, DepartmentDecision)
        assert decision.department_id == "correlation_v1"

    @pytest.mark.asyncio
    async def test_risk_on_narrative_emits_bullish_signal(self):
        dept = CorrelationAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw("Clear risk-on regime with equities, oil, and EM assets rallying.", 78.0)
        with patch(
            "core.intelligence.analysis.departments.correlation_department.run_correlation_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)
        risk_signals = [s for s in decision.signals if "Risk Assets" in s.asset_or_pair]
        assert any(s.direction == SignalDirection.BULLISH for s in risk_signals)

    @pytest.mark.asyncio
    async def test_divergence_escalates_high_risk(self):
        dept = CorrelationAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw("Significant divergence detected between bonds and equities.", 70.0)
        with patch(
            "core.intelligence.analysis.departments.correlation_department.run_correlation_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)
        high_risks = [r for r in decision.risks if r.severity == RiskSeverity.HIGH]
        assert len(high_risks) >= 1

    @pytest.mark.asyncio
    async def test_metrics_are_populated(self):
        dept = CorrelationAnalysisDepartment()
        context = _make_context()
        raw = _mock_raw()
        with patch(
            "core.intelligence.analysis.departments.correlation_department.run_correlation_department",
            return_value=raw,
        ):
            decision = await dept.analyze(context)
        assert decision.metrics is not None
        assert decision.metrics.duration_ms >= 0.0


# ---------------------------------------------------------------------------
# BaseAnalysisDepartment contract enforcement
# ---------------------------------------------------------------------------


def test_cannot_instantiate_base_department_directly():
    """BaseAnalysisDepartment is abstract and cannot be instantiated."""
    from core.intelligence.analysis.base import BaseAnalysisDepartment
    with pytest.raises(TypeError):
        BaseAnalysisDepartment()  # type: ignore[abstract]


def test_get_metadata_returns_correct_values():
    dept = MacroAnalysisDepartment()
    meta = dept.get_metadata()
    assert meta.department_id == "macro_v1"
    assert meta.department_name == dept.department_name
    assert meta.department_weight == pytest.approx(0.95)
