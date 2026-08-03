"""Domain models for the Data Intelligence Platform (Sprint 18)."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ReleasePriority(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class ReleaseState(str, Enum):
    SCHEDULED = "Scheduled"
    PREPARING = "Preparing"
    AWAITING_RELEASE = "Awaiting Release"
    RELEASED = "Released"
    VALIDATED = "Validated"
    NORMALIZED = "Normalized"
    DISTRIBUTED = "Distributed"
    ARCHIVED = "Archived"


class RevisionState(str, Enum):
    INITIAL = "Initial"
    FIRST_REVISION = "First Revision"
    SECOND_REVISION = "Second Revision"
    FINAL_REVISION = "Final Revision"


# ------------------------------------------------------------------
# Core Data Models
# ------------------------------------------------------------------

class DataMetadata(BaseModel):
    """Rich metadata for full traceability."""
    model_config = ConfigDict(frozen=True)

    provider: str
    version: int
    received_time: datetime
    release_time: datetime
    processed_time: datetime | None = None
    distributed_time: datetime | None = None
    revision_count: int = 0
    confidence: float
    latency_ms: float
    checksum: str
    quality_score: float


class CanonicalMarketData(BaseModel):
    """The universal data model for all intelligence engines."""
    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)
    indicator: str             # e.g. "CPI", "NFP", "Gold"
    asset: str | None          # e.g. "USD", "EURUSD"
    source: str                # e.g. "FRED", "BLS", "ConsensusEngine"
    actual: float
    forecast: float | None = None
    previous: float | None = None
    revised: float | None = None
    timestamp: datetime = Field(default_factory=utc_now)
    release_time: datetime
    timezone: str = "UTC"
    quality_score: float
    confidence: float
    metadata: DataMetadata


class DataQualityMetrics(BaseModel):
    """Detailed breakdown of a data point's quality."""
    model_config = ConfigDict(frozen=True)

    completeness: float
    consistency: float
    freshness: float
    accuracy: float
    latency_score: float
    revision_history_reliability: float
    source_reliability: float
    overall_score: float


class ProviderHealth(BaseModel):
    """Status of an adapter."""
    model_config = ConfigDict(frozen=True)

    provider_name: str
    status: str       # Online, Offline, Delayed, Rate Limited, Auth Failed, Partial Data, Maintenance
    last_check: datetime = Field(default_factory=utc_now)
    latency_ms: float
    error_message: str | None = None


class DataLineage(BaseModel):
    """Full traceability chain for a data point."""
    model_config = ConfigDict(frozen=True)

    data_id: UUID
    sources: list[str]
    processing_steps: list[str]
    consumers: list[str]
    timestamp: datetime = Field(default_factory=utc_now)


class ConsensusResult(BaseModel):
    """Output of the Multi-Source Consensus Engine."""
    model_config = ConfigDict(frozen=True)

    indicator: str
    resolved_value: float
    agreement_level: str       # Unanimous, Majority, Conflicting
    sources_used: list[str]
    conflicting_sources: list[str]
    reliability_ranking: float
    explanation: str


class ReleaseEvent(BaseModel):
    """Internal event bus notification."""
    model_config = ConfigDict(frozen=True)

    event_id: UUID = Field(default_factory=uuid4)
    indicator: str
    priority: ReleasePriority
    state: ReleaseState
    data: CanonicalMarketData | None = None
    message: str
    timestamp: datetime = Field(default_factory=utc_now)
