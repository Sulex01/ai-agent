"""Data Validator — ensures datasets meet minimum quality thresholds."""

from __future__ import annotations

from core.data.models import CanonicalMarketData
from core.data.exceptions import DataValidationError


class DataValidator:
    """Gates downstream propagation based on quality scores."""

    @staticmethod
    def validate(data: CanonicalMarketData, threshold: float = 70.0) -> bool:
        if data.quality_score < threshold:
            raise DataValidationError(f"Data quality {data.quality_score} below threshold {threshold} for {data.indicator}")
            
        # Add basic bounds checking or sanity checks here
        if data.actual is None:
            raise DataValidationError(f"Missing actual value for {data.indicator}")
            
        return True
