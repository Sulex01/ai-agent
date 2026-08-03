from core.intelligence.expectations.positioning_engine import PositioningEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_positioning_engine():
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)
    positioning = PositioningEngine.evaluate_positioning(surprise)

    assert positioning.positioning_state == "Short Covering"
    assert positioning.positioning_risk_score == 85.0
