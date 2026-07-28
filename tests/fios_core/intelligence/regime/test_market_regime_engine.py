import pytest
from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.regime.engine import MarketRegimeEngine


def create_mock_decision(dept_id: str, name: str, bias: SignalDirection) -> DepartmentDecision:
    return DepartmentDecision(
        department_id=dept_id,
        department_name=name,
        department_weight=1.0,
        market_bias=bias,
        confidence=85.0,
        priority=80,
    )


@pytest.mark.asyncio
async def test_market_regime_engine_full_lifecycle():
    engine = MarketRegimeEngine()

    decisions = [
        create_mock_decision("macro_gdp", "GDP Department", SignalDirection.BULLISH),
        create_mock_decision("macro_pmi", "PMI Department", SignalDirection.BULLISH),
        create_mock_decision("macro_employment", "Employment Department", SignalDirection.BULLISH),
        create_mock_decision("macro_retail_sales", "Retail Sales Department", SignalDirection.BULLISH),
        create_mock_decision("macro_housing", "Housing Department", SignalDirection.NEUTRAL),
        create_mock_decision("macro_inflation", "Inflation Department", SignalDirection.BULLISH),
        create_mock_decision("macro_central_bank", "Central Bank Department", SignalDirection.BULLISH),
    ]

    report, dashboard = await engine.analyze(decisions)

    # Test report properties
    assert report.current_regime == "Expansion"
    assert report.health.health_score > 50.0
    assert len(report.cross_asset_expectations) > 0
    assert len(report.portfolio_implications) > 0
    assert report.reasoning_graph is not None

    # Test dashboard contract properties
    assert dashboard.current_regime == "Expansion"
    assert dashboard.health_score == report.health.health_score
    assert "USD" in dashboard.cross_asset_biases
    assert len(dashboard.top_portfolio_tilts) > 0
