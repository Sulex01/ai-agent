"""State Engine — manages UI state, caches, and snapshot aggregation."""

from __future__ import annotations

import logging
from typing import Any
from core.mission_control.models import MissionControlSnapshot

logger = logging.getLogger(__name__)


class StateEngine:
    """Caches UI state and provides aggregated snapshots for Mission Control."""

    def __init__(self) -> None:
        self._raw_cache: dict[str, Any] = {}
        self._latest_snapshot: MissionControlSnapshot | None = None

    def update_cache(self, key: str, value: Any) -> None:
        """Stores a raw intelligence update in state cache."""
        self._raw_cache[key] = value
        logger.debug(f"StateEngine updated cache key: {key}")

    def get_cache(self, key: str) -> Any | None:
        """Retrieves a cached item."""
        return self._raw_cache.get(key)

    def set_snapshot(self, snapshot: MissionControlSnapshot) -> None:
        """Updates the canonical Mission Control snapshot."""
        self._latest_snapshot = snapshot
        logger.info("StateEngine updated MissionControlSnapshot.")

    def get_snapshot(self) -> MissionControlSnapshot | None:
        """Returns the current Mission Control snapshot."""
        return self._latest_snapshot
