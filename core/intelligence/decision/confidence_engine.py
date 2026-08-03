"""Confidence Engine — calculates overall institutional confidence."""

from __future__ import annotations

from core.intelligence.decision.models import ConflictResolution


class DecisionConfidenceEngine:
    """Calculates overall institutional confidence."""

    @staticmethod
    def calculate_confidence(
        conflict_resolution: ConflictResolution,
        regime_stability: float = 80.0,
        historical_confidence: float = 80.0,
    ) -> float:
        """
        Combines weighted confidence from departments with macro stability factors.
        """
        base_confidence = conflict_resolution.weighted_confidence
        
        # Penalize if historical pattern is weak or regime is unstable
        adjusted = (base_confidence * 0.7) + (regime_stability * 0.15) + (historical_confidence * 0.15)
        
        # Cap and floor
        return max(10.0, min(100.0, round(adjusted, 1)))
