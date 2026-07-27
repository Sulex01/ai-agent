from tools.decision_engine import decision_engine


def test_scenario_assessment_not_trade_execution():
    result = decision_engine.build_decision(
        signal_data={"bias": "BULLISH", "score": 3, "reasons": []},
        regime_data={"regime": "TRENDING_BULL"},
        risk_data={"risk_level": "LOW"},
    )
    assert result["assessment"] in ("HIGH CONVICTION", "MODERATE CONVICTION", "LOW CONVICTION")
    assert "EXECUTE" not in result["assessment"]
    assert "action" in result
