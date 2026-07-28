import pytest
from unittest.mock import MagicMock
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.macro.departments.gdp import (
    GDPDepartment,
    GrowthTrendAnalyzer,
    GDPCompositionAnalyzer,
    DemandQualityAnalyzer,
    BusinessCycleAnalyzer,
    ProductivityAnalyzer,
    EconomicMomentumAnalyzer,
    GrowthSustainabilityAnalyzer,
    GDPRecessionProbabilityAnalyzer,
)
from core.intelligence.analysis.result import SignalDirection


def test_growth_trend_analyzer():
    assert GrowthTrendAnalyzer.analyze(2.8, 2.1) == "Accelerating"
    assert GrowthTrendAnalyzer.analyze(-1.0, -0.5) == "Recession"
    assert GrowthTrendAnalyzer.analyze(1.2, 2.5) == "Decelerating"


def test_gdp_composition_analyzer():
    contributions, top = GDPCompositionAnalyzer.analyze(1.8, 0.6, 0.3, -0.1, 0.2)
    assert top == "Consumer Spending"
    assert contributions["Consumer Spending"] == 1.8


def test_demand_quality_analyzer():
    contributions = {"Consumer Spending": 1.8, "Business Investment": 0.9}
    quality = DemandQualityAnalyzer.classify("Consumer Spending", contributions)
    assert quality == "Balanced Growth"


def test_business_cycle_analyzer():
    cycle = BusinessCycleAnalyzer.determine(2.8, "Accelerating", "Consumer Spending")
    assert cycle == "Mid Expansion"


def test_productivity_analyzer():
    prod = ProductivityAnalyzer.evaluate(2.8, 2.2)
    assert "High Efficiency" in prod


def test_recession_probability_analyzer():
    prob, regime = GDPRecessionProbabilityAnalyzer.evaluate(-0.5, -1.0, "Recession")
    assert prob == 90
    assert regime == "Technical Recession"


@pytest.mark.asyncio
async def test_gdp_department_full_lifecycle():
    dept = GDPDepartment()
    context = MagicMock(spec=IntelligenceContext)

    decision = await dept.analyze(context)

    assert decision.department_id == "macro_gdp"
    assert decision.market_bias == SignalDirection.BULLISH
    assert decision.confidence >= 75.0
    assert len(decision.signals) > 0
    assert len(decision.reasoning_chain) >= 8
    assert "gdp_snapshot" in decision.metadata

    snapshot = decision.metadata["gdp_snapshot"]
    assert snapshot["gdp_growth_qoq"] == 2.8
    assert snapshot["growth_quality"] == "Consumption Driven"
    assert "recession_probability" in snapshot
