import pytest
from core.intelligence.regime.historical_regime_engine import HistoricalRegimeEngine
from core.intelligence.regime.models import MarketRegimeSnapshot


@pytest.mark.asyncio
async def test_historical_regime_engine():
    engine = HistoricalRegimeEngine()

    snapshot = MarketRegimeSnapshot(
        economic_regime="Expansion",
        inflation_regime="High Inflation",
        monetary_regime="Aggressive Tightening",
        liquidity_regime="Tight",
        risk_appetite_regime="Risk Off",
        credit_regime="Tight Credit",
        volatility_regime="Elevated",
    )

    match_name, similarity, lesson = await engine.find_analog(snapshot)

    assert isinstance(match_name, str)
    assert similarity > 50.0
    assert len(lesson) > 0
