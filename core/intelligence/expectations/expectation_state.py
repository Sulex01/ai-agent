"""Expectation State Machine for managing expectation state transitions."""

from __future__ import annotations

from core.intelligence.expectations.models import ExpectationState, SurpriseAnalysis


class ExpectationStateMachine:
    """Manages deterministic transitions across 8 expectation states."""

    @staticmethod
    def transition_state(
        surprise: SurpriseAnalysis,
        current_state: str = "Building",
    ) -> ExpectationState:
        z = surprise.standardized_surprise_zscore

        if z >= 2.0:
            next_state = "Repricing"
            probable_next = "Capitulation"
            stability = 40.0
        elif z <= -2.0:
            next_state = "Breaking"
            probable_next = "Capitulation"
            stability = 35.0
        elif z >= 1.0:
            next_state = "Underpriced"
            probable_next = "Fully Priced"
            stability = 65.0
        elif z <= -1.0:
            next_state = "Overpriced"
            probable_next = "Repricing"
            stability = 60.0
        elif abs(z) < 0.3:
            next_state = "Fully Priced"
            probable_next = "Normalization"
            stability = 90.0
        else:
            next_state = "Building"
            probable_next = "Fully Priced"
            stability = 75.0

        return ExpectationState(
            current_state=next_state,
            previous_state=current_state,
            state_stability_score=round(stability, 1),
            next_probable_state=probable_next,
        )
