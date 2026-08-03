"""Data Cache Layer."""

from __future__ import annotations

from core.data.models import CanonicalMarketData


class DataCacheLayer:
    """High-performance in-memory cache for recent data."""

    def __init__(self) -> None:
        # Simple dict mapping indicator to latest data
        self._cache: dict[str, CanonicalMarketData] = {}

    def set(self, indicator: str, data: CanonicalMarketData) -> None:
        self._cache[indicator] = data

    def get(self, indicator: str) -> CanonicalMarketData | None:
        return self._cache.get(indicator)
