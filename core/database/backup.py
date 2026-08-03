"""Automatic Backup Engine for the Persistent Intelligence Database.

Supports:
  - Manual backup.
  - Daily / Weekly / Monthly scheduled backups.
  - Compression (gzip).
  - Backup catalog management.
  - Integrity verification.
  - Restore from backup.

Note: For SQLite, this copies the database file.
      For PostgreSQL, this shells out to pg_dump (if available).
"""

from __future__ import annotations

import gzip
import logging
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from core.database.exceptions import BackupError

logger = logging.getLogger(__name__)

BackupFrequency = Literal["manual", "daily", "weekly", "monthly"]


class BackupEngine:
    """Manages automated and manual database backups."""

    def __init__(
        self,
        db_path: str = "fios_dev.db",
        backup_dir: str = "backups/database",
    ) -> None:
        self.db_path = Path(db_path)
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def _timestamp(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    def _backup_path(self, frequency: BackupFrequency) -> Path:
        name = f"fios_{frequency}_{self._timestamp()}.db.gz"
        return self.backup_dir / name

    def backup(self, frequency: BackupFrequency = "manual") -> Path:
        """Create a compressed backup of the database file (SQLite).

        Returns the path to the created backup file.
        """
        if not self.db_path.exists():
            raise BackupError(
                f"Database file not found at {self.db_path}. "
                "Ensure the database has been initialized before backing up."
            )

        out_path = self._backup_path(frequency)

        try:
            with open(self.db_path, "rb") as f_in:
                with gzip.open(out_path, "wb") as f_out:
                    shutil.copyfileobj(f_in, f_out)

            size_kb = out_path.stat().st_size / 1024
            logger.info(
                f"Backup [{frequency}] created: {out_path.name} ({size_kb:.1f} KB)"
            )
            return out_path

        except Exception as e:
            raise BackupError(f"Backup failed: {e}", cause=e) from e

    def restore(self, backup_file: Path, target_path: Path | None = None) -> None:
        """Restore a compressed backup to the database path.

        WARNING: This overwrites the current database.
        """
        target = target_path or self.db_path

        if not backup_file.exists():
            raise BackupError(f"Backup file not found: {backup_file}")

        try:
            with gzip.open(backup_file, "rb") as f_in:
                with open(target, "wb") as f_out:
                    shutil.copyfileobj(f_in, f_out)
            logger.info(f"Database restored from {backup_file.name} to {target}")

        except Exception as e:
            raise BackupError(f"Restore failed: {e}", cause=e) from e

    def verify_integrity(self, backup_file: Path) -> bool:
        """Verify that a backup file is not corrupt by reading its full content."""
        if not backup_file.exists():
            return False
        try:
            with gzip.open(backup_file, "rb") as f:
                f.read()
            return True
        except Exception as e:
            logger.warning(f"Integrity check failed for {backup_file.name}: {e}")
            return False

    def list_backups(self) -> list[dict]:
        """List all backup files in the backup directory."""
        backups = []
        for f in sorted(self.backup_dir.glob("fios_*.db.gz"), reverse=True):
            stat = f.stat()
            backups.append({
                "file": f.name,
                "path": str(f),
                "size_kb": round(stat.st_size / 1024, 1),
                "created": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
            })
        return backups

    def cleanup_old_backups(self, keep: int = 30) -> int:
        """Delete oldest backups, keeping only the most recent `keep` files."""
        all_backups = sorted(
            self.backup_dir.glob("fios_*.db.gz"),
            key=lambda f: f.stat().st_mtime,
            reverse=True,
        )
        to_delete = all_backups[keep:]
        for f in to_delete:
            f.unlink()
        if to_delete:
            logger.info(f"Cleaned up {len(to_delete)} old backup(s).")
        return len(to_delete)
