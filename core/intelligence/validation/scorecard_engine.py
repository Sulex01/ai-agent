"""Validation Scorecard Engine — generates the executive grading card."""

from __future__ import annotations

from core.intelligence.validation.models import InstitutionalScorecard


class ValidationScorecardEngine:
    """Produces the high-level validation scorecard for Mission Control."""

    @staticmethod
    def generate_scorecard(
        accuracy_pct: float,
        calibration_pct: float,
        macro_score_pct: float,
        historical_pct: float,
        regime_pct: float,
        expectations_pct: float,
        quality_pct: float,
        timing_pct: float
    ) -> InstitutionalScorecard:
        
        # Simple weighted average for overall score
        overall_score = (
            accuracy_pct * 0.3 +
            calibration_pct * 0.1 +
            macro_score_pct * 0.15 +
            historical_pct * 0.1 +
            regime_pct * 0.1 +
            expectations_pct * 0.1 +
            quality_pct * 0.1 +
            timing_pct * 0.05
        )

        if overall_score >= 93.0:
            grade = "A+"
        elif overall_score >= 88.0:
            grade = "A"
        elif overall_score >= 83.0:
            grade = "B+"
        elif overall_score >= 78.0:
            grade = "B"
        elif overall_score >= 73.0:
            grade = "C+"
        elif overall_score >= 68.0:
            grade = "C"
        else:
            grade = "D"

        return InstitutionalScorecard(
            overall_grade=grade,
            accuracy_pct=round(accuracy_pct, 1),
            confidence_calibration_pct=round(calibration_pct, 1),
            macro_score_pct=round(macro_score_pct, 1),
            historical_matching_pct=round(historical_pct, 1),
            regime_classification_pct=round(regime_pct, 1),
            expectations_pct=round(expectations_pct, 1),
            decision_quality_pct=round(quality_pct, 1),
            execution_timing_pct=round(timing_pct, 1),
        )
