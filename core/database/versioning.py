"""Immutable Version Tracking and Time-Travel Query Engine.

Every update to a versioned model creates a new immutable snapshot in
version_history. This allows reconstructing the exact state of FIOS at
any point in the past — the Time Travel feature.

Usage:
    engine = VersioningEngine(session)

    # Save a new snapshot
    await engine.save_snapshot(record, author="RegimeEngine", reason="New regime detected")

    # Time travel: get state at a specific past timestamp
    snapshot = await engine.get_snapshot(record_id="...", timestamp=past_dt)
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.models import VersionHistory
from core.database.repositories.domains import VersionHistoryRepository
from core.database.exceptions import VersioningError

logger = logging.getLogger(__name__)


def _model_to_dict(record: Any) -> dict:
    """Convert a SQLAlchemy model instance to a plain dict for snapshotting."""
    if hasattr(record, "__dict__"):
        return {
            k: str(v) if isinstance(v, (datetime,)) else v
            for k, v in record.__dict__.items()
            if not k.startswith("_")
        }
    return {}


def _compute_diff(old: dict, new: dict) -> dict:
    """Compute field-level diff between two snapshot dicts."""
    added = {k: new[k] for k in new if k not in old}
    removed = {k: old[k] for k in old if k not in new}
    changed = {
        k: {"from": old[k], "to": new[k]}
        for k in new
        if k in old and old[k] != new[k]
    }
    return {"added": added, "removed": removed, "changed": changed}


class VersioningEngine:
    """Manages immutable version history and time-travel queries."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self._repo = VersionHistoryRepository(session)

    async def save_snapshot(
        self,
        record: Any,
        author: str = "system",
        reason: str | None = None,
    ) -> VersionHistory:
        """Persist an immutable snapshot of the given model record."""
        try:
            record_id = str(getattr(record, "id", "unknown"))
            table_name = record.__class__.__tablename__ if hasattr(record.__class__, "__tablename__") else "unknown"
            version = getattr(record, "version", 1)
            snapshot = _model_to_dict(record)

            # Try to get the previous snapshot to compute a diff
            diff: dict | None = None
            try:
                prev = await self._repo.get_at_timestamp(
                    record_id, datetime.now(timezone.utc)
                )
                if prev and prev.snapshot:
                    diff = _compute_diff(prev.snapshot, snapshot)
            except Exception:
                pass  # No previous snapshot; that's fine for version 1

            vh = await self._repo.create(
                record_id=record_id,
                table_name=table_name,
                version=version,
                snapshot=snapshot,
                diff=diff,
                author=author,
                reason=reason,
            )
            return vh

        except Exception as e:
            raise VersioningError(
                f"Failed to save snapshot for {record.__class__.__name__}", cause=e
            ) from e

    async def get_snapshot(
        self, record_id: str, timestamp: datetime
    ) -> dict | None:
        """Time-travel: return the state of a record as of the given timestamp.

        This reconstructs the exact snapshot that was active at that moment.
        """
        try:
            vh = await self._repo.get_at_timestamp(record_id, timestamp)
            if vh is None:
                logger.warning(f"No snapshot found for record_id={record_id} at {timestamp}")
                return None
            return vh.snapshot
        except Exception as e:
            raise VersioningError(
                f"Time-travel query failed for record_id={record_id}", cause=e
            ) from e

    async def get_full_history(self, record_id: str) -> list[VersionHistory]:
        """Fetch all version snapshots for a record in chronological order."""
        try:
            snapshots = await self._repo.get_snapshots_before(
                record_id, datetime.now(timezone.utc)
            )
            return list(reversed(snapshots))
        except Exception as e:
            raise VersioningError(
                f"Failed to fetch version history for record_id={record_id}", cause=e
            ) from e
