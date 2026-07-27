"""Request and response schemas for evidence operations."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from core.intelligence.evidence.enums import (
    AssetClass,
    EvidenceStatus,
    EvidenceType,
    ImportanceLevel,
)
from core.intelligence.evidence.models import (
    Evidence,
    EvidenceMetadata,
    EvidenceScore,
)


class CreateEvidenceRequest(BaseModel):
    """Schema for creating a new evidence record through application services."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(..., min_length=1, max_length=500)
    summary: str = Field(..., min_length=1, max_length=2000)
    description: str | None = Field(default=None, max_length=10000)
    type: EvidenceType
    category: str | None = Field(default=None, max_length=128)
    country: str | None = Field(default=None, max_length=100)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    asset_classes: list[AssetClass] = Field(default_factory=list)
    importance: ImportanceLevel = Field(default=ImportanceLevel.MEDIUM)
    confidence: float = Field(..., ge=0.0, le=100.0)
    metadata: EvidenceMetadata
    score: EvidenceScore
    tags: list[str] = Field(default_factory=list)


class EvidenceResponse(BaseModel):
    """Schema returned when a single evidence record is requested or created."""

    model_config = ConfigDict(from_attributes=True)

    evidence: Evidence


class EvidenceSearchFilter(BaseModel):
    """Filter criteria for searching evidence records."""

    model_config = ConfigDict(str_strip_whitespace=True)

    types: list[EvidenceType] | None = Field(
        default=None,
        description="Restrict results to one or more evidence types.",
    )
    statuses: list[EvidenceStatus] | None = Field(
        default=None,
        description="Restrict results to one or more lifecycle states.",
    )
    importance_levels: list[ImportanceLevel] | None = Field(
        default=None,
        description="Restrict results to specified importance tiers.",
    )
    asset_classes: list[AssetClass] | None = Field(
        default=None,
        description="Restrict results to evidence affecting given asset classes.",
    )
    country: str | None = Field(default=None, max_length=100)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    tags: list[str] | None = Field(
        default=None,
        description="Evidence must contain all specified tags.",
    )
    min_confidence: float | None = Field(default=None, ge=0.0, le=100.0)
    min_overall_score: float | None = Field(default=None, ge=0.0, le=1.0)
    published_after: datetime | None = Field(
        default=None,
        description="Include evidence published after this UTC timestamp.",
    )
    published_before: datetime | None = Field(
        default=None,
        description="Include evidence published before this UTC timestamp.",
    )
    query: str | None = Field(
        default=None,
        max_length=500,
        description="Free-text search against title and summary.",
    )


class EvidenceSearchResult(BaseModel):
    """Paginated search result containing matching evidence records."""

    model_config = ConfigDict(from_attributes=True)

    items: list[Evidence] = Field(default_factory=list)
    total: int = Field(..., ge=0)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    has_next: bool = Field(default=False)
