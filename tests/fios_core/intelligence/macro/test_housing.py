import pytest
from unittest.mock import MagicMock
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.macro.departments.housing import (
    HousingDepartment,
    HousingActivityConfig,
    HousingDemandConfig,
    HousingSupplyConfig,
    HousingPriceConfig,
    MortgageConfig,
    AffordabilityConfig,
    FinancialStressConfig,
    ConstructionActivityAnalyzer,
    HousingDemandAnalyzer,
    HousingSupplyAnalyzer,
    HousingPriceAnalyzer,
    MortgageMarketAnalyzer,
    HousingAffordabilityAnalyzer,
    WealthEffectAnalyzer,
    HousingFinancialStressAnalyzer,
    HousingCycleAnalyzer,
    HousingMomentumEngine,
    HousingStrengthScoreCalculator,
    HousingRegimeEngine,
    HousingCrossAssetImpactAnalyzer,
    HousingTransmissionEngine,
)
from core.intelligence.validation.cross_department import CrossDepartmentValidator


def test_construction_activity_analyzer():
    config = HousingActivityConfig()
    assert ConstructionActivityAnalyzer.evaluate(2.5, 1.0, config) == "Strong"
    assert ConstructionActivityAnalyzer.evaluate(-1.5, -0.5, config) == "Contracting"
    assert ConstructionActivityAnalyzer.evaluate(-0.5, 1.0, config) == "Weak"
    assert ConstructionActivityAnalyzer.evaluate(1.0, 1.0, config) == "Moderate"

def test_housing_demand_analyzer():
    config = HousingDemandConfig()
    assert HousingDemandAnalyzer.analyze(4.0, 2.0, 1.0, config) == "Strong Demand"
    assert HousingDemandAnalyzer.analyze(-3.0, -2.0, -1.0, config) == "Demand Collapse"
    assert HousingDemandAnalyzer.analyze(-1.0, -1.0, 1.0, config) == "Weak Demand"
    assert HousingDemandAnalyzer.analyze(1.0, 1.0, 1.0, config) == "Balanced"

def test_housing_supply_analyzer():
    config = HousingSupplyConfig()
    assert HousingSupplyAnalyzer.evaluate(3.0, config) == "Supply Shortage"
    assert HousingSupplyAnalyzer.evaluate(8.0, config) == "Oversupply"
    assert HousingSupplyAnalyzer.evaluate(5.0, config) == "Balanced"

def test_housing_price_analyzer():
    config = HousingPriceConfig()
    assert HousingPriceAnalyzer.analyze(9.0, config) == "Rapid Appreciation"
    assert HousingPriceAnalyzer.analyze(5.0, config) == "Healthy Appreciation"
    assert HousingPriceAnalyzer.analyze(1.0, config) == "Stable"
    assert HousingPriceAnalyzer.analyze(-0.5, config) == "Declining"
    assert HousingPriceAnalyzer.analyze(-1.5, config) == "Housing Crash"
    assert HousingPriceAnalyzer.analyze(-5.0, config) == "Housing Crash"

def test_mortgage_market_analyzer():
    config = MortgageConfig()
    assert MortgageMarketAnalyzer.analyze(7.5, config) == "Highly Restrictive"
    assert MortgageMarketAnalyzer.analyze(6.0, config) == "Restrictive"
    assert MortgageMarketAnalyzer.analyze(3.0, config) == "Easy"
    assert MortgageMarketAnalyzer.analyze(4.5, config) == "Normal"

def test_housing_affordability_analyzer():
    config = AffordabilityConfig()
    assert HousingAffordabilityAnalyzer.evaluate(85.0, config) == "Unaffordable"
    assert HousingAffordabilityAnalyzer.evaluate(95.0, config) == "Expensive"
    assert HousingAffordabilityAnalyzer.evaluate(145.0, config) == "Highly Affordable"
    assert HousingAffordabilityAnalyzer.evaluate(125.0, config) == "Affordable"
    assert HousingAffordabilityAnalyzer.evaluate(110.0, config) == "Neutral"

def test_wealth_effect_analyzer():
    assert WealthEffectAnalyzer.determine("Rapid Appreciation") == "Positive Wealth Effect"
    assert WealthEffectAnalyzer.determine("Housing Crash") == "Negative Wealth Effect"
    assert WealthEffectAnalyzer.determine("Stable") == "Neutral"

def test_financial_stress_analyzer():
    config = FinancialStressConfig()
    assert HousingFinancialStressAnalyzer.evaluate(4.0, config) == "Systemic"
    assert HousingFinancialStressAnalyzer.evaluate(3.0, config) == "Elevated"
    assert HousingFinancialStressAnalyzer.evaluate(2.0, config) == "Moderate"
    assert HousingFinancialStressAnalyzer.evaluate(1.0, config) == "Low"

def test_housing_cycle_analyzer():
    assert HousingCycleAnalyzer.determine("Strong", "Strong Demand", "Rapid Appreciation") == "Expansion"
    assert HousingCycleAnalyzer.determine("Contracting", "Demand Collapse", "Declining") == "Recession"
    assert HousingCycleAnalyzer.determine("Moderate", "Balanced", "Stable") == "Peak"
    assert HousingCycleAnalyzer.determine("Weak", "Balanced", "Stable") == "Recovery"
    assert HousingCycleAnalyzer.determine("Moderate", "Weak Demand", "Stable") == "Correction"

def test_housing_momentum_engine():
    m1, m3, m6, m12 = HousingMomentumEngine.compute(2.5, 1.0, -0.5, -1.5)
    assert m1 == "Strong"
    assert m3 == "Expansion"
    assert m6 == "Slowing"
    assert m12 == "Contraction"

def test_housing_strength_score():
    score = HousingStrengthScoreCalculator.calculate("Strong", "Strong Demand", "Healthy Appreciation", "Affordable")
    assert score == 100
    
    score_weak = HousingStrengthScoreCalculator.calculate("Contracting", "Demand Collapse", "Declining", "Unaffordable")
    assert score_weak == 0

def test_housing_regime_engine():
    assert HousingRegimeEngine.produce(95) == "Housing Boom"
    assert HousingRegimeEngine.produce(80) == "Expansion"
    assert HousingRegimeEngine.produce(60) == "Balanced"
    assert HousingRegimeEngine.produce(45) == "Cooling"
    assert HousingRegimeEngine.produce(30) == "Correction"
    assert HousingRegimeEngine.produce(10) == "Housing Recession"

def test_transmission_engine():
    chain = HousingTransmissionEngine.model_chain("Highly Restrictive", "Unaffordable", "Demand Collapse", "Contracting", "Negative Wealth Effect")
    assert len(chain) == 5
    assert "Mortgage Rates increase" in chain[0]
    assert "declines" in chain[1]
    assert "decline" in chain[2]
    assert "decline" in chain[3]
    assert "falls" in chain[4]

def test_cross_department_validator():
    # Test confluence (both strong)
    conf, notes = CrossDepartmentValidator.validate(
        primary_department_name="Housing Department",
        primary_regime="Expansion",
        base_confidence=80.0,
        retail_sales_context={"consumer_strength_score": 85},
        employment_context={"employment_trend": "STRONG"}
    )
    assert conf == 90.0
    assert len(notes) == 2
    assert "Confluence" in notes[0]

    # Test conflict (housing strong, consumer weak)
    conf_conflict, notes_conflict = CrossDepartmentValidator.validate(
        primary_department_name="Housing Department",
        primary_regime="Expansion",
        base_confidence=80.0,
        retail_sales_context={"consumer_strength_score": 30}
    )
    assert conf_conflict == 65.0
    assert "Conflict" in notes_conflict[0]

@pytest.mark.asyncio
async def test_housing_department_lifecycle():
    dept = HousingDepartment()
    
    # Mock context to return proper cross-department metadata
    context = MagicMock(spec=IntelligenceContext)
    context.retail_sales_context = {"consumer_strength_score": 85}
    context.employment_context = {"employment_trend": "STRONG"}
    
    decision = await dept.analyze(context)
    
    assert decision.department_id == "macro_housing"
    assert "housing_research_report" in decision.metadata
    
    report = decision.metadata["housing_research_report"]
    assert "housing_snapshot" in report
    assert "transmission_chain" in report
    assert len(report["transmission_chain"]) == 5
    assert report["housing_strength_score"] >= 50
    assert len(decision.signals) > 0
    assert decision.confidence >= 80.0  # Base confidence or boosted
