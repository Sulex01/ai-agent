"""SQLAlchemy ORM models for the Persistent Intelligence Database (PID).

Architecture:
  - Base: DeclarativeBase with UUID PKs, audit timestamps, version, checksum, metadata.
  - EventStore: Full event sourcing table storing every domain event.
  - Domain Write Models: 20+ tables for each intelligence artifact type.
  - Intelligence Graph: Lineage fields (parent_id, source_id, derived_from, depends_on).
  - CQRS Read Models: Optimized views/materialized tables for Mission Control.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------

class Base(DeclarativeBase):
    pass


class TimestampMixin:
    """Provides created_at and updated_at for all models."""
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class VersionMixin:
    """Provides optimistic locking version + immutable checksum."""
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    checksum: Mapped[str | None] = mapped_column(String(64), nullable=True)


class LineageMixin:
    """Intelligence Graph: links every record to its origin chain."""
    parent_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    source_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    derived_from: Mapped[str | None] = mapped_column(String(36), nullable=True)
    depends_on: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON list of UUIDs


# ---------------------------------------------------------------------------
# Event Sourcing: EventStore
# ---------------------------------------------------------------------------

class EventStore(Base, TimestampMixin):
    """Immutable append-only event log. Every intelligence event is written here.

    Enables full system replay and time-travel queries.
    """
    __tablename__ = "event_store"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    aggregate_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    aggregate_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    metadata: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    correlation_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    causation_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    sequence_number: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    source_engine: Mapped[str | None] = mapped_column(String(128), nullable=True)

    __table_args__ = (
        Index("ix_event_store_type_time", "event_type", "created_at"),
    )


# ---------------------------------------------------------------------------
# Domain Write Models
# ---------------------------------------------------------------------------

class RawMarketDataRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Raw market data as received from provider adapters."""
    __tablename__ = "raw_market_data"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    indicator: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    asset: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    raw_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    raw_payload: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    release_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    quality_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_valid: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    meta_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    __table_args__ = (
        Index("ix_raw_market_data_indicator_time", "indicator", "release_time"),
    )


class CanonicalMarketDataRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Normalized canonical market data ready for intelligence engine consumption."""
    __tablename__ = "canonical_market_data"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    indicator: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    asset: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    source: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    actual: Mapped[float] = mapped_column(Float, nullable=False)
    forecast: Mapped[float | None] = mapped_column(Float, nullable=True)
    previous: Mapped[float | None] = mapped_column(Float, nullable=True)
    revised: Mapped[float | None] = mapped_column(Float, nullable=True)
    release_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    quality_score: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    meta_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class EconomicReleaseRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Economic calendar release events."""
    __tablename__ = "economic_releases"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    indicator: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    country: Mapped[str | None] = mapped_column(String(8), nullable=True, index=True)
    actual: Mapped[float | None] = mapped_column(Float, nullable=True)
    consensus: Mapped[float | None] = mapped_column(Float, nullable=True)
    previous: Mapped[float | None] = mapped_column(Float, nullable=True)
    revision: Mapped[float | None] = mapped_column(Float, nullable=True)
    surprise: Mapped[float | None] = mapped_column(Float, nullable=True)
    release_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    priority: Mapped[str | None] = mapped_column(String(16), nullable=True)
    state: Mapped[str | None] = mapped_column(String(32), nullable=True)
    meta_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class HistoricalRevisionRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Immutable record of every data revision."""
    __tablename__ = "historical_revisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    original_record_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    indicator: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    old_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    new_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    revision_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    revision_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class DepartmentDecisionRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Output decision from an economic intelligence department."""
    __tablename__ = "department_decisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    department: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    indicator: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    decision: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    signal_strength: Mapped[float | None] = mapped_column(Float, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    narrative: Mapped[str | None] = mapped_column(Text, nullable=True)
    macro_context: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    meta_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class HistoricalPatternRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Historical pattern match records from the Pattern Engine."""
    __tablename__ = "historical_patterns"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    indicator: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    pattern_type: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    match_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    similarity_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    market_outcome: Mapped[str | None] = mapped_column(String(64), nullable=True)
    analysis: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class MarketExpectationRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Market expectations and consensus estimates."""
    __tablename__ = "market_expectations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    indicator: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    asset: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    consensus_estimate: Mapped[float | None] = mapped_column(Float, nullable=True)
    high_estimate: Mapped[float | None] = mapped_column(Float, nullable=True)
    low_estimate: Mapped[float | None] = mapped_column(Float, nullable=True)
    positioning: Mapped[str | None] = mapped_column(String(32), nullable=True)
    sentiment: Mapped[str | None] = mapped_column(String(32), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    analysis: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class MarketRegimeRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Market regime classification outputs."""
    __tablename__ = "market_regimes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    regime: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    sub_regime: Mapped[str | None] = mapped_column(String(64), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    drivers: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    forecast: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    transition_probability: Mapped[float | None] = mapped_column(Float, nullable=True)


class InstitutionalDecisionRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Top-level institutional decisions from the Decision Engine."""
    __tablename__ = "institutional_decisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    conviction: Mapped[str | None] = mapped_column(String(16), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    time_horizon: Mapped[str | None] = mapped_column(String(32), nullable=True)
    rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    risk_factors: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class CrossAssetRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Cross-asset intelligence outputs."""
    __tablename__ = "cross_asset_intelligence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    primary_asset: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    correlated_assets: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    transmission_mechanism: Mapped[str | None] = mapped_column(String(64), nullable=True)
    signal: Mapped[str | None] = mapped_column(String(32), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    analysis: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class CalendarRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Economic calendar intelligence entries."""
    __tablename__ = "calendar_intelligence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    event_name: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    country: Mapped[str | None] = mapped_column(String(8), nullable=True, index=True)
    scheduled_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    priority: Mapped[str | None] = mapped_column(String(16), nullable=True)
    impact_forecast: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    analysis: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class ValidationRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Validation framework outputs (accuracy, bias, drift, PnL)."""
    __tablename__ = "validation_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    target_record_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    validation_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    passed: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    details: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class ShadowTrade(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Shadow portfolio paper trade records."""
    __tablename__ = "shadow_trades"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    direction: Mapped[str] = mapped_column(String(8), nullable=False)
    entry_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    exit_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    size: Mapped[float | None] = mapped_column(Float, nullable=True)
    pnl: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    opened_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    meta_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class PortfolioSnapshot(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Complete portfolio state at a point in time."""
    __tablename__ = "portfolio_snapshots"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    total_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    cash: Mapped[float | None] = mapped_column(Float, nullable=True)
    positions: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    pnl_total: Mapped[float | None] = mapped_column(Float, nullable=True)
    pnl_daily: Mapped[float | None] = mapped_column(Float, nullable=True)
    drawdown: Mapped[float | None] = mapped_column(Float, nullable=True)
    sharpe: Mapped[float | None] = mapped_column(Float, nullable=True)


class ResearchReport(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Institutional-grade research reports generated by FIOS."""
    __tablename__ = "research_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    report_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    indicators: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    assets: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)


class MissionControlSnapshot(Base, TimestampMixin, VersionMixin, LineageMixin):
    """Snapshot of Mission Control dashboard state."""
    __tablename__ = "mission_control_snapshots"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    dashboard_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    state: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    active_alerts: Mapped[int | None] = mapped_column(Integer, nullable=True)
    regime: Mapped[str | None] = mapped_column(String(64), nullable=True)


class AlertRecord(Base, TimestampMixin, VersionMixin, LineageMixin):
    """System and intelligence alerts."""
    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    severity: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_acknowledged: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class RuntimeMetric(Base, TimestampMixin):
    """Engine runtime performance metrics."""
    __tablename__ = "runtime_metrics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    engine: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    metric_name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    value: Mapped[float | None] = mapped_column(Float, nullable=True)
    unit: Mapped[str | None] = mapped_column(String(32), nullable=True)
    tags: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class ProviderHealthRecord(Base, TimestampMixin):
    """Historical provider health check records."""
    __tablename__ = "provider_health_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    provider_name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    latency_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)


class AuditLog(Base, TimestampMixin):
    """Immutable audit trail for every mutation across all tables."""
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_or_engine: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    table_name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    record_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    old_value: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    new_value: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    correlation_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)

    __table_args__ = (
        Index("ix_audit_logs_table_record", "table_name", "record_id"),
    )


class SystemEvent(Base, TimestampMixin):
    """System lifecycle events (startup, shutdown, errors, config changes)."""
    __tablename__ = "system_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    source: Mapped[str | None] = mapped_column(String(128), nullable=True)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    details: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


# ---------------------------------------------------------------------------
# CQRS Read Models  (optimized for Mission Control queries)
# ---------------------------------------------------------------------------

class LatestRegimeReadModel(Base, TimestampMixin):
    """CQRS read model: current market regime for dashboard consumption."""
    __tablename__ = "read_latest_regime"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    regime: Mapped[str] = mapped_column(String(64), nullable=False)
    sub_regime: Mapped[str | None] = mapped_column(String(64), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    drivers_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    write_model_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)


class ActiveAlertsReadModel(Base, TimestampMixin):
    """CQRS read model: pre-filtered active alerts for dashboard."""
    __tablename__ = "read_active_alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    severity: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    write_model_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)


class PortfolioSummaryReadModel(Base, TimestampMixin):
    """CQRS read model: latest portfolio summary for dashboard."""
    __tablename__ = "read_portfolio_summary"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    total_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    pnl_daily: Mapped[float | None] = mapped_column(Float, nullable=True)
    pnl_total: Mapped[float | None] = mapped_column(Float, nullable=True)
    drawdown: Mapped[float | None] = mapped_column(Float, nullable=True)
    top_positions: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    write_model_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)


class IntelligenceSummaryReadModel(Base, TimestampMixin):
    """CQRS read model: latest intelligence digest for dashboard header."""
    __tablename__ = "read_intelligence_summary"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    regime: Mapped[str | None] = mapped_column(String(64), nullable=True)
    top_decision: Mapped[str | None] = mapped_column(String(128), nullable=True)
    active_alerts: Mapped[int | None] = mapped_column(Integer, nullable=True)
    macro_signal: Mapped[str | None] = mapped_column(String(32), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)


# -----------------------------------------------------------------------
# Version History model (used by versioning.py)
# -----------------------------------------------------------------------

class VersionHistory(Base, TimestampMixin):
    """Stores immutable version snapshots for every versioned model."""
    __tablename__ = "version_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    record_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    table_name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    diff: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    author: Mapped[str | None] = mapped_column(String(128), nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        UniqueConstraint("record_id", "version", name="uq_version_history_record_version"),
        Index("ix_version_history_record_time", "record_id", "created_at"),
    )
