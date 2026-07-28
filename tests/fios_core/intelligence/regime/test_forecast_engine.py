from core.intelligence.regime.forecast_engine import RegimeForecastEngine
from core.intelligence.regime.models import MarketRegimeSnapshot


def test_regime_forecast_engine():
    snapshot = MarketRegimeSnapshot(
        economic_regime="Late Expansion",
        inflation_regime="High Inflation",
        monetary_regime="Restrictive",
        liquidity_regime="Tight",
        risk_appetite_regime="Neutral",
        credit_regime="Normal Credit",
        volatility_regime="Normal",
    )

    forecast = RegimeForecastEngine.forecast(snapshot, [])

    assert forecast.next_regime == "Slowdown"
    assert forecast.probability_pct == 70.0
    assert "macro_housing" in forecast.supporting_departments
