from core.intelligence.regime.models import MarketRegimeSnapshot
from core.intelligence.regime.probability_engine import RegimeProbabilityEngine


def test_probability_engine_total_sum():
    snapshot = MarketRegimeSnapshot(
        economic_regime="Expansion",
        inflation_regime="Moderate Inflation",
        monetary_regime="Neutral",
        liquidity_regime="Normal",
        risk_appetite_regime="Risk On",
        credit_regime="Normal Credit",
        volatility_regime="Low",
    )

    probs = RegimeProbabilityEngine.calculate_probabilities(snapshot, [])

    total_sum = round(sum(p.probability_pct for p in probs), 1)
    assert total_sum == 100.0
    assert probs[0].regime_name == "Expansion"
    assert probs[0].probability_pct > 50.0
