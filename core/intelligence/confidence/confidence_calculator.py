"""Calculates explainable confidence scores from evidence and department outputs."""

from __future__ import annotations

import logging
import math

from core.intelligence.confidence.models import ConfidenceAssessment, ConfidenceBreakdown
from core.intelligence.evidence.models import Evidence

logger = logging.getLogger(__name__)


class ConfidenceCalculator:
    """Produces typed confidence assessments from validated evidence records."""

    def calculate_from_evidence(self, records: list[Evidence]) -> ConfidenceAssessment:
        """Calculate confidence based on validated evidence quality and consensus."""
        if not records:
            return ConfidenceAssessment(
                score=0.0,
                label="LOW",
                breakdown=ConfidenceBreakdown(notes=["No validated evidence available."]),
                supporting_evidence_count=0,
            )

        scores = [record.score.overall for record in records]
        count = len(scores)
        average = sum(scores) / count

        variance_penalty = 0.0
        if count > 1:
            variance = sum((score - average) ** 2 for score in scores) / count
            variance_penalty = variance * 0.40
        else:
            variance_penalty = 0.10

        sample_factor = min(1.0, count / 5.0)
        adjusted = max(0.0, (average - variance_penalty) * sample_factor)
        final_score = round(max(0.0, min(100.0, adjusted * 100)), 2)
        label = self._label_for_score(final_score)

        breakdown = ConfidenceBreakdown(
            notes=[
                f"Evidence count: {count}",
                f"Average quality score: {average:.2f}",
                f"Variance penalty: {variance_penalty:.2f}",
                f"Sample size factor: {sample_factor:.2f}",
            ]
        )
        return ConfidenceAssessment(
            score=final_score,
            label=label,
            breakdown=breakdown,
            supporting_evidence_count=count,
        )

    def calculate_from_department_scores(
        self,
        department_scores: list[float],
        evidence_assessment: ConfidenceAssessment | None = None,
    ) -> ConfidenceAssessment:
        """Blend department consensus with evidence-based confidence."""
        if not department_scores:
            base_score = evidence_assessment.score if evidence_assessment else 0.0
            return ConfidenceAssessment(
                score=base_score,
                label=self._label_for_score(base_score),
                supporting_evidence_count=evidence_assessment.supporting_evidence_count if evidence_assessment else 0,
            )

        consensus = sum(department_scores) / len(department_scores)
        evidence_score = evidence_assessment.score if evidence_assessment else consensus
        blended = round((consensus * 0.6) + (evidence_score * 0.4), 2)
        label = self._label_for_score(blended)

        return ConfidenceAssessment(
            score=blended,
            label=label,
            breakdown=ConfidenceBreakdown(
                notes=[
                    "Blended department consensus with evidence confidence.",
                    f"Department consensus: {consensus:.2f}",
                    f"Evidence score: {evidence_score:.2f}",
                ]
            ),
            supporting_evidence_count=evidence_assessment.supporting_evidence_count if evidence_assessment else 0,
            department_consensus=round(consensus, 2),
        )

    @staticmethod
    def _label_for_score(score: float) -> str:
        if score >= 80:
            return "HIGH"
        if score >= 60:
            return "MEDIUM"
        return "LOW"
