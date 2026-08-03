"""Data Quality Engine — scores incoming datasets."""

from __future__ import annotations

from core.data.models import DataQualityMetrics


class DataQualityEngine:
    """Scores datasets based on completeness, latency, and reliability."""

    @staticmethod
    def evaluate(raw_data: dict, latency_ms: float, provider_reliability: float = 95.0) -> DataQualityMetrics:
        # Completeness check
        has_actual = "actual" in raw_data or "value" in raw_data
        has_timestamp = "timestamp" in raw_data or "date" in raw_data
        completeness = 100.0 if (has_actual and has_timestamp) else 50.0

        # Latency check (sub-100ms is 100)
        latency_score = max(0.0, min(100.0, 100.0 - (latency_ms / 10.0)))
        
        # Simplified scoring for Sprint 18
        overall = (completeness * 0.4) + (latency_score * 0.2) + (provider_reliability * 0.4)
        
        return DataQualityMetrics(
            completeness=completeness,
            consistency=100.0, # Placeholder
            freshness=100.0, # Placeholder
            accuracy=100.0, # Placeholder
            latency_score=latency_score,
            revision_history_reliability=provider_reliability,
            source_reliability=provider_reliability,
            overall_score=round(overall, 1)
        )
