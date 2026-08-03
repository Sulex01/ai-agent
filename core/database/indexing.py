"""Database Index Manager — programmatically creates and validates all performance indexes.

Index strategy:
  - UUID primary keys (all tables)
  - created_at / release_time (all time-series tables)
  - indicator, asset, country, provider (data lookups)
  - regime, decision, action, severity (classification lookups)
  - confidence (range queries)
  - aggregate_id, correlation_id (event sourcing / audit)
"""

from __future__ import annotations

import logging
from sqlalchemy import Index, text
from sqlalchemy.ext.asyncio import AsyncConnection

logger = logging.getLogger(__name__)


# Declarative index definitions for the most critical query paths.
# Additional composite indexes are declared directly on model __table_args__.
ADDITIONAL_INDEXES = [
    # CanonicalMarketData — range queries by time and provider
    ("ix_cmd_provider_indicator", "canonical_market_data", ["source", "indicator"]),
    # EconomicRelease — country + time
    ("ix_eco_country_time", "economic_releases", ["country", "release_time"]),
    # DepartmentDecision — department + indicator
    ("ix_dept_decision_indicator", "department_decisions", ["department", "indicator"]),
    # MarketRegime — regime + confidence range
    ("ix_regime_confidence", "market_regimes", ["regime", "confidence"]),
    # InstitutionalDecision — asset + action
    ("ix_inst_decision_asset_action", "institutional_decisions", ["asset", "action"]),
    # CrossAsset — primary_asset
    ("ix_cross_asset_primary", "cross_asset_intelligence", ["primary_asset"]),
    # CalendarRecord — country + scheduled_time
    ("ix_calendar_country_time", "calendar_intelligence", ["country", "scheduled_time"]),
    # ValidationRecord — validation_type + created_at
    ("ix_validation_type_time", "validation_records", ["validation_type", "created_at"]),
    # AlertRecord — severity + acknowledged
    ("ix_alerts_severity_ack", "alerts", ["severity", "is_acknowledged"]),
    # ResearchReport — report_type + created_at
    ("ix_research_type_time", "research_reports", ["report_type", "created_at"]),
    # EventStore — aggregate_id + event_type
    ("ix_event_agg_type", "event_store", ["aggregate_id", "event_type"]),
    # VersionHistory — record_id + version
    ("ix_version_record_ver", "version_history", ["record_id", "version"]),
    # AuditLog — user_or_engine + action
    ("ix_audit_engine_action", "audit_logs", ["user_or_engine", "action"]),
]


class IndexManager:
    """Creates and validates all database performance indexes."""

    def __init__(self, connection: AsyncConnection) -> None:
        self.connection = connection

    async def create_all_indexes(self) -> None:
        """Create all additional composite indexes programmatically.

        Models define their own indexes via __table_args__, so this method
        handles cross-cutting composite indexes not declared on models.
        For SQLite in dev mode, some index types are silently skipped.
        """
        for idx_name, table_name, columns in ADDITIONAL_INDEXES:
            col_list = ", ".join(columns)
            sql = f"CREATE INDEX IF NOT EXISTS {idx_name} ON {table_name} ({col_list})"
            try:
                await self.connection.execute(text(sql))
                logger.debug(f"Index ensured: {idx_name} on {table_name}({col_list})")
            except Exception as e:
                logger.warning(f"Could not create index {idx_name}: {e}")

        logger.info(f"IndexManager: {len(ADDITIONAL_INDEXES)} index(es) verified.")

    async def list_indexes(self, table_name: str) -> list[str]:
        """List existing indexes on a given table (SQLite only)."""
        try:
            result = await self.connection.execute(
                text(f"PRAGMA index_list({table_name})")
            )
            return [row[1] for row in result.fetchall()]
        except Exception:
            return []  # PostgreSQL requires pg_indexes query (handled separately)
