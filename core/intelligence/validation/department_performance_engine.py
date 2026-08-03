"""Department Performance Engine — ranks research desks."""

from __future__ import annotations

from core.intelligence.validation.models import DepartmentPerformance, BiasMetrics
from core.intelligence.validation.department_calibration_engine import DepartmentCalibrationEngine
from core.intelligence.validation.bias_engine import BiasEngine


class DepartmentPerformanceEngine:
    """Tracks and ranks the accuracy and calibration of each department."""

    @staticmethod
    def evaluate_department(
        department_id: str,
        accuracy: float,
        stated_avg_confidence: float,
        bullish_ratio: float,
        bearish_ratio: float
    ) -> DepartmentPerformance:
        
        calibration = DepartmentCalibrationEngine.calibrate_department(
            department_id=department_id,
            stated_avg=stated_avg_confidence,
            hit_rate=accuracy
        )
        
        bias = BiasEngine.detect_bias(
            entity_name=department_id,
            bullish_ratio=bullish_ratio,
            bearish_ratio=bearish_ratio,
            accuracy=accuracy
        )
        
        return DepartmentPerformance(
            department_id=department_id,
            accuracy_pct=round(accuracy, 1),
            calibration=calibration,
            bias=bias
        )
