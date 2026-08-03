"""Historical Storage Engine."""

from __future__ import annotations

from core.data.models import CanonicalMarketData


class HistoricalStorageEngine:
    """Saves every release permanently."""

    def __init__(self) -> None:
        # Simple in-memory list for Sprint 18
        self._store: list[CanonicalMarketData] = []

    def save(self, data: CanonicalMarketData) -> None:
        self._store.append(data)

    def query(self, indicator: str) -> list[CanonicalMarketData]:
        return [d for d in self._store if d.indicator == indicator]
