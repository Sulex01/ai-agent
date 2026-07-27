"""Confidence Engine.

Separates Historical Match Quality from Outcome Confidence.
Calculates how reliable the historical outcomes are based on match quality,
outcome consistency, and sample size.
"""

from __future__ import annotations

import statistics

from .models import HistoricalAnalog, OutcomeConfidence


class ConfidenceEngine:
    """Calculates Outcome Confidence."""

    def calculate_confidence(self, primary_analog: HistoricalAnalog | None, all_analogs: list[HistoricalAnalog], asset_id: str = "USD") -> OutcomeConfidence:
        """Calculate confidence in the historical outcome for a specific asset."""
        
        if not primary_analog:
            return OutcomeConfidence(
                overall_confidence=0.0,
                match_quality_score=0.0,
                outcome_consistency_score=0.0,
                sample_size=len(all_analogs),
                rationale="No primary historical analog identified."
            )

        match_quality = primary_analog.match_quality
        sample_size = len(all_analogs)
        
        if sample_size == 0:
            return OutcomeConfidence(
                overall_confidence=0.0,
                match_quality_score=match_quality,
                outcome_consistency_score=0.0,
                sample_size=0,
                rationale="No sample size to determine outcome consistency."
            )

        # Calculate outcome consistency (e.g., what % of analogs had a positive/negative reaction for this asset)
        reactions = [
            analog.event.asset_reactions.get(asset_id, 0.0) 
            for analog in all_analogs 
            if asset_id in analog.event.asset_reactions
        ]
        
        if not reactions:
            return OutcomeConfidence(
                overall_confidence=0.0,
                match_quality_score=match_quality,
                outcome_consistency_score=0.0,
                sample_size=sample_size,
                rationale=f"No historical reaction data for asset {asset_id}."
            )
            
        positive_reactions = sum(1 for r in reactions if r > 0)
        negative_reactions = sum(1 for r in reactions if r < 0)
        
        # Outcome consistency is the dominant direction's percentage
        total_directional = positive_reactions + negative_reactions
        if total_directional == 0:
            consistency = 0.5  # Neutral consistency
        else:
            consistency = max(positive_reactions, negative_reactions) / len(reactions)
            
        # Overall confidence is a weighted blend
        overall = (match_quality * 0.4) + (consistency * 0.4) + (min(sample_size / 5.0, 1.0) * 0.2)
        
        rationale = (
            f"Match Quality: {match_quality*100:.0f}%. "
            f"Consistency: {consistency*100:.0f}% of {len(reactions)} historical analogs "
            f"saw a uniform directional move in {asset_id}."
        )

        return OutcomeConfidence(
            overall_confidence=min(overall, 1.0),
            match_quality_score=match_quality,
            outcome_consistency_score=consistency,
            sample_size=sample_size,
            rationale=rationale
        )
