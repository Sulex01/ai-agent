import pytest
from unittest.mock import MagicMock
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.macro.departments.employment import (
    EmploymentDepartment,
    EmploymentEventSynthesizer,
    HeatScoreAnalyzer,
    LaborMarketBalanceAnalyzer,
    PayrollRevisionAnalyzer,
    RecessionProbabilityAnalyzer,
    FedDualMandateAnalyzer,
    LaborCycleAnalyzer,
)
from core.intelligence.analysis.result import SignalDirection


def test_payroll_revision_analyzer():
    # Significant downward revision
    res1 = PayrollRevisionAnalyzer.analyze({
        "nfp_actual": 200,
        "nfp_previous_initial": 200,
        "nfp_previous_revised": 130
    })
    assert res1 == "Significant Downward Revisions"

    # Minor revision
    res2 = PayrollRevisionAnalyzer.analyze({
        "nfp_actual": 200,
        "nfp_previous_initial": 200,
        "nfp_previous_revised": 190
    })
    assert res2 == "Minor Revisions"


def test_labor_market_balance_analyzer():
    demand, supply, balance = LaborMarketBalanceAnalyzer.analyze({
        "jolts_openings": 9000,
        "participation_rate": 61.5
    })
    assert demand == "High"
    assert supply == "Low"
    assert balance == "Labor Shortage"


def test_heat_score_analyzer():
    score, category = HeatScoreAnalyzer.calculate({
        "nfp_actual": 300,
        "ahe_actual": 4.5,
        "unemployment_actual": 3.4
    }, "Labor Shortage")
    assert score >= 80
    assert category in ["Overheated", "Extremely Overheated"]


def test_recession_probability_analyzer():
    near, med = RecessionProbabilityAnalyzer.analyze({
        "unemployment_actual": 4.5,
        "unemployment_previous": 3.8,
        "claims_actual": 320
    }, 20)
    assert near == "High"


def test_fed_dual_mandate_analyzer():
    fed_bias, desc = FedDualMandateAnalyzer.analyze("Overheated", "High")
    assert "Hawkish" in fed_bias

    fed_bias_ease, desc_ease = FedDualMandateAnalyzer.analyze("Very Cold", "Falling")
    assert "Ease" in fed_bias_ease


def test_labor_cycle_analyzer():
    cycle = LaborCycleAnalyzer.analyze(85, "Low")
    assert cycle == "Peak Employment"

    cycle_rec = LaborCycleAnalyzer.analyze(20, "High")
    assert cycle_rec == "Recession"


@pytest.mark.asyncio
async def test_employment_department_full_lifecycle():
    dept = EmploymentDepartment()
    context = MagicMock(spec=IntelligenceContext)
    
    decision = await dept.analyze(context)
    
    assert decision.department_id == "macro_employment"
    assert decision.market_bias == SignalDirection.BULLISH
    assert decision.confidence == 85.0
    assert len(decision.signals) > 0
    assert len(decision.reasoning_chain) >= 5
    assert "employment_snapshot" in decision.metadata
    
    snapshot = decision.metadata["employment_snapshot"]
    assert "labor_heat_score" in snapshot
    assert "labor_cycle_phase" in snapshot
