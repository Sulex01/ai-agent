from core.intelligence.regime.cross_asset_engine import CrossAssetEngine
from core.intelligence.regime.models import MarketRegimeSnapshot


def test_cross_asset_engine():
    snapshot = MarketRegimeSnapshot(
        economic_regime="Late Expansion",
        inflation_regime="High Inflation",
        monetary_regime="Aggressive Tightening",
        liquidity_regime="Tight",
        risk_appetite_regime="Risk Off",
        credit_regime="Tight Credit",
        volatility_regime="Elevated",
    )

    expectations = CrossAssetEngine.generate_expectations(snapshot)

    symbols = [e.asset_symbol for e in expectations]
    assert "USD" in symbols
    assert "Gold" in symbols
    assert "Homebuilders" in symbols
