import pytest
from unittest.mock import MagicMock
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.macro.departments.central_bank import (
    CentralBankDepartment,
    ReactionFunctionEngine,
    PolicyConstraintAnalyzer,
    DotPlotSimulator,
    VotingCommitteeModel,
    CommunicationCredibilityAnalyzer,
    PolicyTransmissionAnalyzer,
    MarketPricingDivergenceAnalyzer,
)
from core.intelligence.analysis.result import SignalDirection


def test_reaction_function_engine():
    score, category = ReactionFunctionEngine.calculate(85, 70, 50, 25)
    assert score >= 70
    assert category in ["Hawkish", "Very Hawkish"]


def test_policy_constraint_analyzer():
    constraints = PolicyConstraintAnalyzer.analyze(75, True)
    assert "Banking Stress / Liquidity Risk" in constraints
    assert "Credit Conditions Tightening" in constraints


def test_dot_plot_simulator():
    simulation = DotPlotSimulator.simulate(5.25, "Hawkish")
    assert simulation.expected_direction == "Hike"
    assert len(simulation.median_path) == 5
    assert simulation.median_path[1] > 5.25


def test_voting_committee_model():
    committee = VotingCommitteeModel.evaluate("Very Hawkish")
    assert committee.hawks_count == 9
    assert committee.committee_bias == "Strongly Hawkish"


def test_communication_credibility_analyzer():
    credibility, desc = CommunicationCredibilityAnalyzer.analyze("Hawkish", "Hawkish")
    assert credibility == "High"


def test_policy_transmission_analyzer():
    transmission = PolicyTransmissionAnalyzer.trace(5.25, "Hawkish")
    assert "Credit Tightening" in transmission


def test_market_pricing_divergence_analyzer():
    divergence = MarketPricingDivergenceAnalyzer.compare(1, 3)
    assert "High Risk" in divergence


@pytest.mark.asyncio
async def test_central_bank_department_full_lifecycle():
    dept = CentralBankDepartment()
    context = MagicMock(spec=IntelligenceContext)

    decision = await dept.analyze(context)

    assert decision.department_id == "macro_central_bank"
    assert decision.market_bias == SignalDirection.BULLISH
    assert decision.confidence >= 75.0
    assert len(decision.signals) > 0
    assert len(decision.reasoning_chain) >= 8
    assert "central_bank_snapshot" in decision.metadata

    snapshot = decision.metadata["central_bank_snapshot"]
    assert snapshot["central_bank"] == "FED"
    assert snapshot["reaction_function_score"] >= 60
    assert "dot_plot" in snapshot
    assert "voting_committee" in snapshot
