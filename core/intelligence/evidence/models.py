"""Pydantic domain models for evidence records within the Financial Intelligence Core."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator

from core.intelligence.evidence.enums import (
    AssetClass,
    EvidenceStatus,
    EvidenceType,
    ImportanceLevel,
    SourceReliability,
)


def utc_now() -> datetime:
    """Return the current UTC timestamp with timezone awareness."""
    return datetime.now(timezone.utc)


class EvidenceMetadata(BaseModel):
    """Provenance and ingestion metadata attached to an evidence record."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        frozen=False,
        validate_assignment=True,
    )

    source_name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Human-readable name of the originating publisher or feed.",
    )
    source_url: str | None = Field(
        default=None,
        max_length=2048,
        description="Canonical URL of the original source, when available.",
    )
    provider: str = Field(
        ...,
        min_length=1,
        max_length=128,
        description="Internal or external provider identifier that supplied the record.",
    )
    provider_version: str | None = Field(
        default=None,
        max_length=64,
        description="Version string of the provider schema or API used during ingestion.",
    )
    ingested_at: datetime = Field(
        default_factory=utc_now,
        description="UTC timestamp when the record entered the platform.",
    )
    published_at: datetime | None = Field(
        default=None,
        description="UTC timestamp when the source originally published the information.",
    )
    language: str = Field(
        default="en",
        min_length=2,
        max_length=16,
        description="ISO 639-1 language code of the source content.",
    )
    region: str | None = Field(
        default=None,
        max_length=64,
        description="Geographic region or jurisdiction relevant to the evidence.",
    )
    raw_hash: str | None = Field(
        default=None,
        min_length=32,
        max_length=128,
        description="Deterministic hash of the raw source payload for deduplication.",
    )

    @field_validator("ingested_at", "published_at", mode="before")
    @classmethod
    def ensure_timezone_aware(cls, value: datetime | None) -> datetime | None:
        """Ensure all datetime fields are timezone-aware in UTC."""
        if value is None:
            return None
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class EvidenceScore(BaseModel):
    """Multi-dimensional quality score for a piece of evidence."""

    model_config = ConfigDict(frozen=False, validate_assignment=True)

    reliability: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Score reflecting source trustworthiness (0.0–1.0).",
    )
    freshness: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Score reflecting temporal relevance (0.0–1.0).",
    )
    importance: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Score reflecting expected market impact (0.0–1.0).",
    )
    completeness: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Score reflecting data completeness (0.0–1.0).",
    )
    overall: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Composite evidence quality score (0.0–1.0).",
    )


class Evidence(BaseModel):
    """Canonical domain entity representing a single validated evidence record."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        frozen=False,
        validate_assignment=True,
    )

    id: UUID = Field(
        default_factory=uuid4,
        description="Unique identifier for the evidence record.",
    )
    title: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Short headline summarizing the evidence.",
    )
    summary: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Concise summary suitable for AI department consumption.",
    )
    description: str | None = Field(
        default=None,
        max_length=10000,
        description="Extended narrative or raw excerpt supporting the summary.",
    )
    type: EvidenceType = Field(
        ...,
        description="Canonical evidence classification.",
    )
    category: str | None = Field(
        default=None,
        max_length=128,
        description="Fine-grained category label (e.g. CPI, NFP, FOMC).",
    )
    country: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
        description="Country or jurisdiction associated with the evidence.",
    )
    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
        description="ISO 4217 currency code when applicable.",
    )
    asset_classes: list[AssetClass] = Field(
        default_factory=list,
        description="Asset classes impacted by this evidence.",
    )
    importance: ImportanceLevel = Field(
        default=ImportanceLevel.MEDIUM,
        description="Relative market impact tier.",
    )
    status: EvidenceStatus = Field(
        default=EvidenceStatus.NEW,
        description="Current lifecycle state of the record.",
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Platform confidence in this evidence (0–100).",
    )
    metadata: EvidenceMetadata = Field(
        ...,
        description="Provenance and ingestion metadata.",
    )
    score: EvidenceScore = Field(
        ...,
        description="Multi-dimensional quality score.",
    )
    tags: list[str] = Field(
        default_factory=list,
        description="Free-form tags for retrieval and filtering.",
    )
    created_at: datetime = Field(
        default_factory=utc_now,
        description="UTC timestamp when the domain record was created.",
    )
    updated_at: datetime = Field(
        default_factory=utc_now,
        description="UTC timestamp when the domain record was last updated.",
    )

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def ensure_timezone_aware(cls, value: datetime | None) -> datetime | None:
        """Ensure all datetime fields are timezone-aware in UTC."""
        if value is None:
            return None
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        """Normalize currency codes to uppercase ISO 4217 format."""
        if value is None:
            return None
        return value.upper()

    @field_validator("tags")
    @classmethod
    def normalize_tags(cls, value: list[str]) -> list[str]:
        """Strip whitespace and remove empty tags."""
        return [tag.strip() for tag in value if tag.strip()]
