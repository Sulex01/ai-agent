from core.intelligence.analysis.result import SignalDirection
from core.intelligence.expectations.reaction_engine import ReactionEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_reaction_engine():
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)
    reaction = ReactionEngine.model_reaction(surprise)

    assert reaction.expected_direction == SignalDirection.BULLISH
    assert reaction.reaction_speed == "Immediate"
    assert reaction.reaction_persistence == "Multi-Day"
    assert reaction.fade_probability_pct == 15.0
