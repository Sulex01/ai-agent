"""Department Calibration Engine — evaluates confidence per department."""

from __future__ import annotations

from core.intelligence.validation.models import ConfidenceCalibration
from core.intelligence.validation.confidence_calibration import ConfidenceCalibrationEngine


class DepartmentCalibrationEngine:
    """Evaluates if individual research desks are over/underconfident."""

    @staticmethod
    def calibrate_department(department_id: str, stated_avg: float, hit_rate: float) -> ConfidenceCalibration:
        return ConfidenceCalibrationEngine.calibrate(
            entity_name=department_id,
            stated_confidence_avg=stated_avg,
            actual_hit_rate=hit_rate
        )
