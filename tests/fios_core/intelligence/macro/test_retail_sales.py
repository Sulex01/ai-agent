import pytest
from unittest.mock import MagicMock
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.macro.departments.retail_sales import (
    RetailSalesDepartment,
    RetailMomentumEngine,
    ConsumerBehaviorAnalyzer,
    ConsumerFinancialHealthAnalyzer,
    ConsumerRegimeEngine,
    GDPContributionAnalyzer,
    CorporateRevenueAnalyzer,
    InflationImpactAnalyzer,
    ConsumerStrengthScoreCalculator,
    RetailSalesConfig,
    ConsumerConfig,
    HouseholdConfig,
    GDPContributionConfig
)
from core.intelligence.analysis.result import SignalDirection

def test_retail_momentum_engine():
    config = RetailSalesConfig()
    m1, m3, m6, m12 = RetailMomentumEngine.calculate(0.9, 0.5, -0.1, -0.5, config)
    assert m1 == "Strong"
    assert m3 == "Expansion"
    assert m6 == "Slowing"
    assert m12 == "Contraction"

def test_consumer_behavior_analyzer():
    config = ConsumerConfig()
    assert ConsumerBehaviorAnalyzer.analyze(1.6, 0.5, 5.0, 1.0, config) == "Luxury Spending / Trading Up"
    assert ConsumerBehaviorAnalyzer.analyze(0.5, 0.5, 12.0, 1.0, config) == "Credit Dependent Spending"
    assert ConsumerBehaviorAnalyzer.analyze(-1.0, 0.5, 5.0, 1.0, config) == "Price Sensitive Consumer / Trading Down"
    assert ConsumerBehaviorAnalyzer.analyze(-1.0, -0.5, 5.0, 1.0, config) == "Financially Stressed Consumer"
    assert ConsumerBehaviorAnalyzer.analyze(0.5, 0.5, 5.0, -3.0, config) == "Savings Supported Spending"

def test_consumer_financial_health_analyzer():
    config = HouseholdConfig()
    assert ConsumerFinancialHealthAnalyzer.evaluate(6.0, 9.0, config) == "Very Strong"
    assert ConsumerFinancialHealthAnalyzer.evaluate(4.5, 9.0, config) == "Healthy"
    assert ConsumerFinancialHealthAnalyzer.evaluate(2.0, 12.0, config) == "Financial Stress"

def test_gdp_contribution_analyzer():
    config = GDPContributionConfig()
    snap = GDPContributionAnalyzer.estimate(1.0, config)
    assert snap.contribution_label == "Strong Positive"
    assert "+0.68%" in snap.estimated_quarterly_gdp_impact

def test_corporate_revenue_analyzer():
    assert CorporateRevenueAnalyzer.evaluate("Luxury Spending / Trading Up", 0.6) == "Broad Margin Expansion & Retail Outperformance"
    assert CorporateRevenueAnalyzer.evaluate("Price Sensitive Consumer / Trading Down", -0.2) == "Margin Compression in Discretionary; Staples Outperform"

def test_inflation_impact_analyzer():
    assert InflationImpactAnalyzer.analyze(1.0, "Healthy Consumer") == "Demand Pull Inflation"
    assert InflationImpactAnalyzer.analyze(-1.0, "Financially Stressed Consumer") == "Deflationary Pressure"
    assert InflationImpactAnalyzer.analyze(0.5, "Credit Dependent Spending") == "Consumption Driven Inflation (Unsustainable)"

def test_consumer_strength_score():
    config_rs = RetailSalesConfig()
    config_hh = HouseholdConfig()
    score = ConsumerStrengthScoreCalculator.calculate(0.9, 5.5, 0.9, 6.0, 9.0, config_rs, config_hh)
    assert score >= 90
    score_weak = ConsumerStrengthScoreCalculator.calculate(-0.5, 0.5, -0.5, 2.0, 12.0, config_rs, config_hh)
    assert score_weak < 40

def test_consumer_regime_engine():
    assert ConsumerRegimeEngine.determine(90, "Luxury Spending / Trading Up") == "Consumer Boom"
    assert ConsumerRegimeEngine.determine(30, "Price Sensitive Consumer / Trading Down") == "Consumer Slowdown"

@pytest.mark.asyncio
async def test_retail_sales_department_full_lifecycle():
    dept = RetailSalesDepartment()
    context = MagicMock(spec=IntelligenceContext)
    
    decision = await dept.analyze(context)
    
    assert decision.department_id == "macro_retail_sales"
    assert decision.confidence >= 80.0
    assert len(decision.signals) > 0
    assert len(decision.reasoning_chain) >= 8
    assert "retail_sales_snapshot" in decision.metadata
    
    snapshot = decision.metadata["retail_sales_snapshot"]
    assert "consumer_strength_score" in snapshot
    assert "consumer_behavior" in snapshot
    assert "gdp_contribution" in snapshot
