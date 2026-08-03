"""Complete Audit Trail Engine.

Writes an immutable audit log entry for every mutation across all models.
Tracks: user/engine, action, table, record_id, old_value, new_value, reason, correlation_id.

The AuditEngine is passive — it is invoked by repositories and the PID engine
and never calls external systems.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.repositories.domains import AuditRepository
from core.database.exceptions import AuditError

logger = logging.getLogger(__name__)


class AuditEngine:
    """Writes immutable audit trail entries to audit_logs."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self._repo = AuditRepository(session)

    async def log(
        self,
        action: str,
        table_name: str,
        user_or_engine: str = "system",
        record_id: str | None = None,
        old_value: dict[str, Any] | None = None,
        new_value: dict[str, Any] | None = None,
        reason: str | None = None,
        correlation_id: str | None = None,
    ) -> None:
        """Append one audit log entry."""
        try:
            await self._repo.create(
                user_or_engine=user_or_engine,
                action=action,
                table_name=table_name,
                record_id=record_id,
                old_value=old_value,
                new_value=new_value,
                reason=reason,
                correlation_id=correlation_id or str(uuid.uuid4()),
            )
        except Exception as e:
            raise AuditError(
                f"Failed to write audit log for action={action!r} on {table_name!r}",
                cause=e,
            ) from e

    async def log_create(
        self, table_name: str, record_id: str, new_value: dict, engine: str = "system"
    ) -> None:
        await self.log("CREATE", table_name, engine, record_id, new_value=new_value)

    async def log_update(
        self,
        table_name: str,
        record_id: str,
        old_value: dict,
        new_value: dict,
        engine: str = "system",
        reason: str | None = None,
    ) -> None:
        await self.log("UPDATE", table_name, engine, record_id, old_value, new_value, reason)

    async def log_delete(
        self, table_name: str, record_id: str, old_value: dict, engine: str = "system"
    ) -> None:
        await self.log("DELETE", table_name, engine, record_id, old_value=old_value)

    async def get_trail(self, record_id: str, table_name: str | None = None):
        """Fetch the full audit trail for a specific record."""
        return await self._repo.get_for_record(record_id, table_name)
