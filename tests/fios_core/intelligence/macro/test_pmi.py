import pytest
from unittest.mock import MagicMock
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.macro.departments.pmi import (
    PMIDepartment,
    PMITrendAnalyzer,
    NewOrdersAnalyzer,
    ForwardLookingGrowthAnalyzer,
    PMIInflationPressureAnalyzer
)
from core.intelligence.analysis.result import SignalDirection

def test_pmi_trend_analyzer():
    # Expansion
    assert PMITrendAnalyzer.analyze(55.0, 53.0) == ("Strong Expansion", "Accelerating Expansion")
    assert PMITrendAnalyzer.analyze(54.0, 56.0) == ("Moderate Expansion", "Slowing Expansion")
    
    # Contraction
    assert PMITrendAnalyzer.analyze(42.0, 45.0) == ("Severe Contraction", "Severe Contraction")
    assert PMITrendAnalyzer.analyze(48.0, 45.0) == ("Mild Contraction", "Recovery")

def test_new_orders_analyzer():
    assert NewOrdersAnalyzer.measure(56.5, 55.0) == "Strong"
    assert NewOrdersAnalyzer.measure(45.0, 44.0) == "Weak"
    assert NewOrdersAnalyzer.measure(43.0, 42.0) == "Collapsing"
    assert NewOrdersAnalyzer.measure(52.0, 51.0) == "Healthy"

def test_forward_looking_growth_analyzer():
    assert ForwardLookingGrowthAnalyzer.estimate_gdp(55.0, "Strong") == "Strong Growth"
    assert ForwardLookingGrowthAnalyzer.estimate_gdp(46.0, "Weak") == "Recession Risk"
    assert ForwardLookingGrowthAnalyzer.estimate_gdp(52.0, "Healthy") == "Moderate Growth"

def test_inflation_pressure_analyzer():
    assert PMIInflationPressureAnalyzer.evaluate(62.0, 58.0) == "Cost Push Inflation (High)"
    assert PMIInflationPressureAnalyzer.evaluate(45.0, 42.0) == "Deflationary Pressures"
    assert PMIInflationPressureAnalyzer.evaluate(52.0, 50.0) == "Low Inflation"

@pytest.mark.asyncio
async def test_pmi_department_full_lifecycle():
    dept = PMIDepartment()
    context = MagicMock(spec=IntelligenceContext)
    
    # Analyze will use the mocked data inside ingest_indicators, or if it reads from context we'd need to mock it.
    # Currently PMIDepartment.ingest_indicators hardcodes its payload for testing like GDPDepartment does?
    # Let's assume it works like GDPDepartment.
    decision = await dept.analyze(context)
    
    assert decision.department_id == "macro_pmi"
    assert decision.confidence >= 75.0
    assert len(decision.signals) > 0
    assert len(decision.reasoning_chain) >= 5
    assert "pmi_snapshot" in decision.metadata
    
    snapshot = decision.metadata["pmi_snapshot"]
    assert "pmi_trend" in snapshot
    assert "gdp_outlook" in snapshot
