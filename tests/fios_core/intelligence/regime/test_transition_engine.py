from core.intelligence.regime.models import MarketRegimeSnapshot, RegimeForecast
from core.intelligence.regime.transition_engine import RegimeTransitionEngine


def test_transition_engine():
    snapshot = MarketRegimeSnapshot(
        economic_regime="Expansion",
        inflation_regime="Moderate Inflation",
        monetary_regime="Neutral",
        liquidity_regime="Normal",
        risk_appetite_regime="Risk On",
        credit_regime="Normal Credit",
        volatility_regime="Low",
    )

    forecast = RegimeForecast(
        next_regime="Late Expansion",
        probability_pct=74.0,
        expected_trigger="Inflation pressure",
        expected_duration="6-12 Months",
        confidence=85.0,
        supporting_departments=["macro_inflation"],
    )

    transition = RegimeTransitionEngine.evaluate_transition(snapshot, forecast, [])

    assert transition.from_regime == "Expansion"
    assert transition.to_regime == "Late Expansion"
    assert transition.transition_probability_pct == 74.0
