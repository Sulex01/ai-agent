"""Confidence Engine for generating explainable meta-confidence scores."""

from __future__ import annotations

from core.intelligence.expectations.models import (
    ConsensusProfile,
    ExpectationConfidence,
    ExpectationDivergence,
    SurpriseAnalysis,
)


class ExpectationConfidenceEngine:
    """Computes explainable meta-confidence ratings across consensus, pricing, and historical factors."""

    @staticmethod
    def calculate_confidence(
        consensus: ConsensusProfile,
        surprise: SurpriseAnalysis,
        divergence: ExpectationDivergence,
        alignment_score: float,
    ) -> ExpectationConfidence:
        cons_q = consensus.forecast_confidence
        div_factor = max(0.0, 100.0 - divergence.divergence_score)
        quality = 90.0

        confidence = (cons_q * 0.3) + (alignment_score * 0.4) + (div_factor * 0.3)
        reliability = (alignment_score * 0.6) + (quality * 0.4)
        uncertainty = 100.0 - confidence

        explanation = (
            f"Consensus Quality is '{consensus.consensus_quality}' ({cons_q:.1f}%). "
            f"Institutional Alignment Score is {alignment_score:.1f}%. "
            f"Divergence Score is {divergence.divergence_score:.1f}% ({divergence.divergence_tier}). "
            f"Overall Meta-Confidence evaluated at {confidence:.1f}%."
        )

        return ExpectationConfidence(
            confidence_score=round(confidence, 1),
            reliability_score=round(reliability, 1),
            uncertainty_score=round(uncertainty, 1),
            data_quality_score=round(quality, 1),
            explanation=explanation,
        )
