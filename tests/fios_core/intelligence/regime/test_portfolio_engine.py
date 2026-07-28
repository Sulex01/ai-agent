from core.intelligence.regime.models import MarketRegimeSnapshot
from core.intelligence.regime.portfolio_engine import PortfolioEngine


def test_portfolio_engine():
    snapshot = MarketRegimeSnapshot(
        economic_regime="Late Expansion",
        inflation_regime="High Inflation",
        monetary_regime="Restrictive",
        liquidity_regime="Tight",
        risk_appetite_regime="Neutral",
        credit_regime="Normal Credit",
        volatility_regime="Normal",
    )

    tilts = PortfolioEngine.generate_implications(snapshot)

    targets = [t.target for t in tilts]
    assert "USD" in targets
    assert "Defensive Sectors" in targets
