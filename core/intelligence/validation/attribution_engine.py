"""Attribution Engine — decomposes WHY a decision was correct/incorrect."""

from __future__ import annotations

from core.intelligence.validation.models import DecisionAttribution


class AttributionEngine:
    """Attributes performance outcomes back to specific departments and components."""

    @staticmethod
    def attribute(
        prediction_id: str,
        is_correct: bool,
        department_weights: dict[str, float],
        historical_match_weight: float
    ) -> DecisionAttribution:
        """
        Decomposes the prediction outcome.
        In a full implementation, this maps the `ReasoningGraph` to the outcome.
        Here we simplify to weighted contributions.
        """
        
        # Normalize weights
        total_w = sum(department_weights.values()) + historical_match_weight
        if total_w == 0:
            total_w = 1.0
            
        contributions = {k: round((v / total_w) * 100, 1) for k, v in department_weights.items()}
        historical = round((historical_match_weight / total_w) * 100, 1)

        primary_driver = max(contributions, key=contributions.get) if contributions else "Unknown"
        
        if historical > contributions.get(primary_driver, 0):
            primary_driver = "Historical Pattern Match"

        return DecisionAttribution(
            prediction_id=prediction_id,
            is_correct=is_correct,
            department_contributions=contributions,
            historical_match_contribution=historical,
            primary_driver=primary_driver
        )
