from core.intelligence.expectations.expectation_state import ExpectationStateMachine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_expectation_state_machine():
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)
    state = ExpectationStateMachine.transition_state(surprise, current_state="Building")

    assert state.current_state == "Repricing"
    assert state.previous_state == "Building"
    assert state.next_probable_state == "Capitulation"
