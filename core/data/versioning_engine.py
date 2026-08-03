"""Data Versioning Engine — CTO Upgrade 8."""

from __future__ import annotations

from core.data.models import CanonicalMarketData
import uuid

class VersioningEngine:
    """Never overwrites data. Stores all versions for historical replay."""

    def __init__(self) -> None:
        # Map data ID to a list of versions
        self._versions: dict[uuid.UUID, list[CanonicalMarketData]] = {}

    def save_version(self, data: CanonicalMarketData) -> None:
        if data.id not in self._versions:
            self._versions[data.id] = []
        self._versions[data.id].append(data)

    def get_all_versions(self, data_id: uuid.UUID) -> list[CanonicalMarketData]:
        return self._versions.get(data_id, [])

    def get_latest_version(self, data_id: uuid.UUID) -> CanonicalMarketData | None:
        versions = self._versions.get(data_id, [])
        return versions[-1] if versions else None
