"""Accuracy Engine — scores directional accuracy and magnitude."""

from __future__ import annotations

from core.intelligence.validation.models import PredictionRecord, MarketOutcome, DirectionalAccuracy


class AccuracyEngine:
    """Evaluates a PredictionRecord against a MarketOutcome."""

    @staticmethod
    def evaluate(prediction: PredictionRecord, outcome: MarketOutcome) -> DirectionalAccuracy:
        is_correct = prediction.bias == outcome.actual_direction
        
        # In a real system, we would compare the exact expected vs actual move percentage
        # Simplified for Sprint 17
        magnitude_score = 90.0 if is_correct and outcome.actual_magnitude_pct > 0.5 else 50.0
        
        timing_score = 100.0 if outcome.time_to_realize_days < 5.0 else max(0.0, 100.0 - (outcome.time_to_realize_days * 2.0))
        persistence_score = 100.0 if outcome.duration_of_move_days > 7.0 else max(0.0, outcome.duration_of_move_days * 10.0)

        if not is_correct:
            magnitude_score = 0.0
            timing_score = 0.0
            persistence_score = 0.0

        overall = (
            (100.0 if is_correct else 0.0) * 0.5 +
            magnitude_score * 0.2 +
            timing_score * 0.15 +
            persistence_score * 0.15
        )

        return DirectionalAccuracy(
            prediction_id=prediction.prediction_id,
            is_correct=is_correct,
            magnitude_score=round(magnitude_score, 1),
            timing_score=round(timing_score, 1),
            persistence_score=round(persistence_score, 1),
            overall_score=round(overall, 1),
            explanation=f"Predicted {prediction.bias.value}, Actual was {outcome.actual_direction.value}. Magnitude {outcome.actual_magnitude_pct:.2f}%."
        )
