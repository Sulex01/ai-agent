from core.intelligence.regime.confidence_engine import RegimeConfidenceEngine, RegimeHealthEngine
from core.intelligence.regime.models import MarketRegimeSnapshot


def test_confidence_and_health_engines():
    snapshot = MarketRegimeSnapshot(
        economic_regime="Expansion",
        inflation_regime="Moderate Inflation",
        monetary_regime="Neutral",
        liquidity_regime="Normal",
        risk_appetite_regime="Risk On",
        credit_regime="Normal Credit",
        volatility_regime="Low",
    )

    stability, explanation = RegimeConfidenceEngine.calculate_stability(snapshot, [])
    assert stability.stability_score == 50.0

    health = RegimeHealthEngine.calculate_health(snapshot, [])
    assert health.health_score >= 80.0
    assert health.health_label == "Robust"
