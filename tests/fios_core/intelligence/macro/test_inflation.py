import pytest
from unittest.mock import patch

from core.intelligence.analysis.result import SignalDirection
from core.domain.enums import RiskSeverityLevel
from core.intelligence.context.models import IntelligenceContext, MarketSnapshotSummary
from core.intelligence.macro.departments.inflation import InflationDepartment
from core.intelligence.macro.departments.base import SurpriseDirection, TrendDirection


@pytest.fixture
def empty_context():
    return IntelligenceContext(
        query="Analyze inflation.",
        market=MarketSnapshotSummary()
    )


@pytest.fixture
def dept():
    return InflationDepartment()


@pytest.mark.asyncio
async def test_high_inflation_upside_surprise(dept, empty_context):
    mock_data = {
        "actual": 4.1,
        "forecast": 3.5,
        "previous": 3.2,
        "core_cpi": 4.5,
        "ppi_actual": 3.0,
        "wage_growth": 5.0,
        "target": 2.0,
    }
    with patch.object(dept, 'ingest_indicators', return_value=mock_data):
        decision = await dept.analyze(empty_context)
        
        # Expect Hawkish/Bullish for USD
        assert decision.market_bias == SignalDirection.BULLISH
        
        # Scenarios included in metadata
        assert "scenarios" in decision.metadata
        
        # Check risk severity (core CPI > 3.5 -> High Risk)
        assert len(decision.risks) > 0
        assert decision.risks[0].severity == RiskSeverityLevel.HIGH
        
        # Check signals
        assert any(sig.asset_or_pair == "USD" and sig.direction == SignalDirection.BULLISH for sig in decision.signals)
        assert any(sig.asset_or_pair == "GOLD" and sig.direction == SignalDirection.BEARISH for sig in decision.signals)


@pytest.mark.asyncio
async def test_deflation_downside_surprise(dept, empty_context):
    mock_data = {
        "actual": 1.5,
        "forecast": 2.0,
        "previous": 2.2,
        "core_cpi": 1.8,
        "ppi_actual": 1.0,
        "wage_growth": 2.5,
        "target": 2.0,
    }
    with patch.object(dept, 'ingest_indicators', return_value=mock_data):
        decision = await dept.analyze(empty_context)
        
        # Expect Dovish/Bearish for USD
        assert decision.market_bias == SignalDirection.BEARISH
        assert any(sig.asset_or_pair == "USD" and sig.direction == SignalDirection.BEARISH for sig in decision.signals)
        assert any(sig.asset_or_pair == "GOLD" and sig.direction == SignalDirection.BULLISH for sig in decision.signals)


@pytest.mark.asyncio
async def test_inline_sticky_inflation(dept, empty_context):
    mock_data = {
        "actual": 3.0,
        "forecast": 3.0,
        "previous": 3.0,
        "core_cpi": 3.1,
        "ppi_actual": 2.5,
        "wage_growth": 3.5,
        "target": 2.0,
    }
    with patch.object(dept, 'ingest_indicators', return_value=mock_data):
        decision = await dept.analyze(empty_context)
        
        assert decision.market_bias == SignalDirection.NEUTRAL
        
        # Surprise should be inline
        surprise = dept.analyze_surprise(mock_data)
        assert surprise.direction == SurpriseDirection.INLINE
        
        # Trend should be stable
        history = dept.analyze_historical_context(mock_data)
        assert history.trend == TrendDirection.STABLE


def test_confidence_calculation_conflicting_indicators(dept):
    # CPI is rising, but PPI is very low (conflicting)
    mock_data = {
        "actual": 3.5,
        "previous": 3.0,
        "ppi_actual": 1.0,  # Divergence
    }
    confidence = dept.calculate_confidence(mock_data)
    
    # 30(evidence) + 15(poor agreement) + 20(reliability) + 15(completeness) = 80
    assert confidence == 80.0
    
    # If PPI was high (agreement)
    mock_data["ppi_actual"] = 3.5
    confidence_high = dept.calculate_confidence(mock_data)
    assert confidence_high == 95.0
