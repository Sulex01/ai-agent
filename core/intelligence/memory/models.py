"""Domain models for the Memory Engine."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MemoryRecord(BaseModel):
    """A stored memory entry linked to prior intelligence interactions."""

    id: UUID = Field(default_factory=uuid4)
    query: str
    summary: str
    confidence: float = Field(ge=0.0, le=100.0)
    regime: str = "UNKNOWN"
    created_at: datetime = Field(default_factory=utc_now)


class MemorySearchResult(BaseModel):
    """Result of a semantic memory search."""

    records: list[MemoryRecord] = Field(default_factory=list)
    query: str
