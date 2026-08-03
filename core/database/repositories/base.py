"""Base Repository — Generic async CRUD for the Persistent Intelligence Database.

Provides a standard interface for all domain repositories using the
Repository Pattern + Unit of Work.
"""

from __future__ import annotations

import abc
import logging
from typing import Any, Generic, Sequence, TypeVar

from sqlalchemy import select, func, and_, or_, text
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.exceptions import (
    RecordNotFoundError,
    RepositoryError,
    DuplicateRecordError,
)

logger = logging.getLogger(__name__)

T = TypeVar("T")


class BaseRepository(Generic[T], abc.ABC):
    """Generic async repository providing CRUD, bulk ops, search, and pagination.

    Subclasses must set `model_class` to the SQLAlchemy ORM model.
    """

    model_class: type[T]

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    # -----------------------------------------------------------------------
    # CRUD
    # -----------------------------------------------------------------------

    async def create(self, **kwargs: Any) -> T:
        """Create a new record and return it."""
        try:
            record = self.model_class(**kwargs)
            self.session.add(record)
            await self.session.flush()
            return record
        except Exception as e:
            raise RepositoryError(
                f"Failed to create {self.model_class.__name__}: {e}", cause=e
            ) from e

    async def get_by_id(self, record_id: str) -> T:
        """Fetch a single record by its UUID primary key."""
        result = await self.session.get(self.model_class, record_id)
        if result is None:
            raise RecordNotFoundError(
                f"{self.model_class.__name__} with id={record_id!r} not found."
            )
        return result

    async def update(self, record_id: str, **kwargs: Any) -> T:
        """Update fields on an existing record in place."""
        record = await self.get_by_id(record_id)
        for key, value in kwargs.items():
            setattr(record, key, value)
        # Bump optimistic lock version if the model supports it
        if hasattr(record, "version"):
            record.version = (record.version or 0) + 1
        await self.session.flush()
        return record

    async def delete(self, record_id: str) -> None:
        """Delete a record by primary key."""
        record = await self.get_by_id(record_id)
        await self.session.delete(record)
        await self.session.flush()

    async def exists(self, record_id: str) -> bool:
        """Return True if the record exists."""
        try:
            await self.get_by_id(record_id)
            return True
        except RecordNotFoundError:
            return False

    # -----------------------------------------------------------------------
    # Listing, Searching, Counting
    # -----------------------------------------------------------------------

    async def list(
        self,
        limit: int = 100,
        offset: int = 0,
        order_by: str | None = None,
        descending: bool = True,
    ) -> Sequence[T]:
        """Return a paginated list of records."""
        stmt = select(self.model_class)
        if order_by and hasattr(self.model_class, order_by):
            col = getattr(self.model_class, order_by)
            stmt = stmt.order_by(col.desc() if descending else col.asc())
        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def search(
        self,
        filters: dict[str, Any],
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[T]:
        """Filter records by equality on arbitrary field names."""
        conditions = []
        for field, value in filters.items():
            if hasattr(self.model_class, field):
                conditions.append(getattr(self.model_class, field) == value)
        stmt = select(self.model_class).where(and_(*conditions)).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count(self, filters: dict[str, Any] | None = None) -> int:
        """Count records, optionally filtered."""
        stmt = select(func.count()).select_from(self.model_class)
        if filters:
            conditions = [
                getattr(self.model_class, f) == v
                for f, v in filters.items()
                if hasattr(self.model_class, f)
            ]
            if conditions:
                stmt = stmt.where(and_(*conditions))
        result = await self.session.execute(stmt)
        return result.scalar_one()

    # -----------------------------------------------------------------------
    # Bulk Operations
    # -----------------------------------------------------------------------

    async def bulk_insert(self, records: list[dict[str, Any]]) -> list[T]:
        """Insert many records at once and return all created objects."""
        objects = [self.model_class(**rec) for rec in records]
        self.session.add_all(objects)
        await self.session.flush()
        return objects

    async def bulk_update(
        self, updates: list[dict[str, Any]], id_field: str = "id"
    ) -> list[T]:
        """Update many records. Each dict must contain the primary key field."""
        updated = []
        for upd in updates:
            rec_id = upd.pop(id_field, None)
            if rec_id:
                updated.append(await self.update(rec_id, **upd))
        return updated
