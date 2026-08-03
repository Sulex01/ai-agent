"""Confidence Calibration Engine — evaluates if FIOS is over/underconfident."""

from __future__ import annotations

from core.intelligence.validation.models import ConfidenceCalibration


class ConfidenceCalibrationEngine:
    """Evaluates the trustworthiness of confidence scores globally."""

    @staticmethod
    def calibrate(entity_name: str, stated_confidence_avg: float, actual_hit_rate: float) -> ConfidenceCalibration:
        error = stated_confidence_avg - actual_hit_rate
        
        if abs(error) <= 5.0:
            status = "Excellent"
        elif error > 5.0:
            status = "Overconfident"
        else:
            status = "Underconfident"

        return ConfidenceCalibration(
            entity_name=entity_name,
            stated_confidence_avg=round(stated_confidence_avg, 1),
            actual_hit_rate=round(actual_hit_rate, 1),
            calibration_error=round(error, 1),
            status=status
        )
