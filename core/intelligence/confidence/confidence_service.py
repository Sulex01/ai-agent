"""Application service for confidence assessment."""

from __future__ import annotations

from core.intelligence.confidence.confidence_calculator import ConfidenceCalculator
from core.intelligence.confidence.models import ConfidenceAssessment
from core.intelligence.evidence.models import Evidence


class ConfidenceService:
    """Service layer for explainable confidence scoring."""

    def __init__(self, calculator: ConfidenceCalculator | None = None) -> None:
        self._calculator = calculator or ConfidenceCalculator()

    def assess_evidence(self, records: list[Evidence]) -> ConfidenceAssessment:
        """Assess confidence from validated evidence records."""
        return self._calculator.calculate_from_evidence(records)

    def assess_final_output(
        self,
        department_scores: list[float],
        evidence_records: list[Evidence],
    ) -> ConfidenceAssessment:
        """Assess final output confidence using departments and evidence."""
        evidence_assessment = self._calculator.calculate_from_evidence(evidence_records)
        return self._calculator.calculate_from_department_scores(
            department_scores,
            evidence_assessment,
        )
