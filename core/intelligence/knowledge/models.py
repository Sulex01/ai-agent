"""Domain models for the Knowledge Engine."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class KnowledgeNode(BaseModel):
    """A node in the platform knowledge graph."""

    id: UUID = Field(default_factory=uuid4)
    name: str
    node_type: str
    description: str = ""
    confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    source: str = "fios-knowledge-engine"
    created_at: datetime = Field(default_factory=utc_now)


class KnowledgeRelationship(BaseModel):
    """A directed relationship between two knowledge nodes."""

    source: str
    target: str
    relation: str
    strength: float = Field(default=1.0, ge=0.0, le=1.0)
    confidence: float = Field(default=0.0, ge=0.0, le=100.0)


class KnowledgeGraphSnapshot(BaseModel):
    """Snapshot of knowledge nodes and relationships for AI consumption."""

    nodes: list[KnowledgeNode] = Field(default_factory=list)
    relationships: list[KnowledgeRelationship] = Field(default_factory=list)
