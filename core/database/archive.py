"""Archive Engine — Cold Storage and Retention Policy Management.

Supports:
  - Archiving records older than a retention policy.
  - Compression of archived data.
  - Automatic cleanup.
  - Restore from archive.
"""

from __future__ import annotations

import gzip
import json
import logging
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy import select, and_, delete
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.exceptions import ArchiveError

logger = logging.getLogger(__name__)


class ArchiveEngine:
    """Manages cold-storage archiving of historical database records.

    Records older than the retention threshold are:
      1. Serialized to compressed JSON.
      2. Written to the archive directory.
      3. Deleted from the live database.
    """

    DEFAULT_RETENTION_DAYS = 365  # Keep 1 year in hot storage

    def __init__(
        self,
        archive_dir: str = "backups/archive",
        retention_days: int = DEFAULT_RETENTION_DAYS,
    ) -> None:
        self.archive_dir = Path(archive_dir)
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        self.retention_days = retention_days

    def _cutoff(self) -> datetime:
        return datetime.now(timezone.utc) - timedelta(days=self.retention_days)

    def _archive_path(self, table_name: str, dt: datetime) -> Path:
        name = f"{table_name}_{dt.strftime('%Y%m%d_%H%M%S')}.jsonl.gz"
        return self.archive_dir / table_name / name

    async def archive_table(
        self,
        session: AsyncSession,
        model: Any,
        batch_size: int = 1000,
    ) -> int:
        """Archive records older than retention_days from the given model table.

        Returns the number of rows archived.
        """
        table_name = getattr(model, "__tablename__", str(model))
        cutoff = self._cutoff()
        total_archived = 0

        try:
            out_path = self._archive_path(table_name, datetime.now(timezone.utc))
            out_path.parent.mkdir(parents=True, exist_ok=True)

            with gzip.open(out_path, "wt", encoding="utf-8") as gz:
                while True:
                    stmt = (
                        select(model)
                        .where(model.created_at < cutoff)
                        .limit(batch_size)
                    )
                    rows = (await session.execute(stmt)).scalars().all()
                    if not rows:
                        break

                    ids_to_delete = []
                    for row in rows:
                        record_dict = {
                            col: str(v) if isinstance(v, datetime) else v
                            for col, v in row.__dict__.items()
                            if not col.startswith("_")
                        }
                        gz.write(json.dumps(record_dict) + "\n")
                        ids_to_delete.append(row.id)

                    await session.execute(
                        delete(model).where(model.id.in_(ids_to_delete))
                    )
                    await session.commit()
                    total_archived += len(rows)

            logger.info(
                f"Archived {total_archived} records from {table_name} "
                f"(cutoff={cutoff.date()}) → {out_path.name}"
            )
            return total_archived

        except Exception as e:
            raise ArchiveError(f"Archive failed for {table_name}: {e}", cause=e) from e

    def list_archives(self, table_name: str | None = None) -> list[dict]:
        """List all archive files, optionally filtered by table name."""
        pattern = f"**/*.jsonl.gz"
        files = list(self.archive_dir.glob(pattern))
        if table_name:
            files = [f for f in files if f.parent.name == table_name]
        return [
            {
                "file": f.name,
                "table": f.parent.name,
                "path": str(f),
                "size_kb": round(f.stat().st_size / 1024, 1),
            }
            for f in sorted(files, reverse=True)
        ]

    def restore_from_archive(self, archive_path: Path) -> list[dict]:
        """Read records back from a compressed archive file.

        Returns list of dicts — caller is responsible for re-inserting into DB.
        """
        if not archive_path.exists():
            raise ArchiveError(f"Archive file not found: {archive_path}")
        records = []
        try:
            with gzip.open(archive_path, "rt", encoding="utf-8") as gz:
                for line in gz:
                    line = line.strip()
                    if line:
                        records.append(json.loads(line))
            return records
        except Exception as e:
            raise ArchiveError(f"Restore from archive failed: {e}", cause=e) from e
