"""Metadata Engine — attaches rich metadata to every data point."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from core.data.models import DataMetadata


class MetadataEngine:
    """Attaches rich provenance metadata to every CanonicalMarketData object."""

    @staticmethod
    def build_metadata(
        provider: str,
        version: int,
        received_time: datetime,
        release_time: datetime,
        processed_time: datetime,
        confidence: float,
        latency_ms: float,
        payload: dict,
        revision_count: int = 0,
    ) -> DataMetadata:
        checksum = MetadataEngine._compute_checksum(payload)
        return DataMetadata(
            provider=provider,
            version=version,
            received_time=received_time,
            release_time=release_time,
            processed_time=processed_time,
            confidence=confidence,
            latency_ms=latency_ms,
            checksum=checksum,
            quality_score=confidence,  # Quality delegated to DataQualityEngine
            revision_count=revision_count,
        )

    @staticmethod
    def _compute_checksum(payload: dict) -> str:
        serialized = json.dumps(payload, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode()).hexdigest()[:16]
