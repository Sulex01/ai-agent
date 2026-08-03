"""Domain-specific repositories for the Persistent Intelligence Database.

Each repository inherits from BaseRepository and is bound to a single
SQLAlchemy model, providing domain-specific query helpers on top of the
generic CRUD interface.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Sequence

from sqlalchemy import select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.repositories.base import BaseRepository
from core.database.models import (
    RawMarketDataRecord,
    CanonicalMarketDataRecord,
    EconomicReleaseRecord,
    DepartmentDecisionRecord,
    MarketExpectationRecord,
    MarketRegimeRecord,
    InstitutionalDecisionRecord,
    ValidationRecord,
    ShadowTrade,
    PortfolioSnapshot,
    ResearchReport,
    AlertRecord,
    AuditLog,
    RuntimeMetric,
    EventStore,
    VersionHistory,
    CrossAssetRecord,
    CalendarRecord,
    MissionControlSnapshot,
    HistoricalPatternRecord,
    HistoricalRevisionRecord,
    ProviderHealthRecord,
    SystemEvent,
    LatestRegimeReadModel,
    ActiveAlertsReadModel,
    PortfolioSummaryReadModel,
    IntelligenceSummaryReadModel,
)


class MarketDataRepository(BaseRepository[CanonicalMarketDataRecord]):
    model_class = CanonicalMarketDataRecord

    async def get_latest_for_indicator(self, indicator: str) -> CanonicalMarketDataRecord | None:
        stmt = (
            select(self.model_class)
            .where(self.model_class.indicator == indicator)
            .order_by(desc(self.model_class.release_time))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_in_range(
        self, indicator: str, start: datetime, end: datetime
    ) -> Sequence[CanonicalMarketDataRecord]:
        stmt = (
            select(self.model_class)
            .where(
                and_(
                    self.model_class.indicator == indicator,
                    self.model_class.release_time >= start,
                    self.model_class.release_time <= end,
                )
            )
            .order_by(desc(self.model_class.release_time))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()


class DecisionRepository(BaseRepository[DepartmentDecisionRecord]):
    model_class = DepartmentDecisionRecord

    async def get_by_department(
        self, department: str, limit: int = 50
    ) -> Sequence[DepartmentDecisionRecord]:
        stmt = (
            select(self.model_class)
            .where(self.model_class.department == department)
            .order_by(desc(self.model_class.created_at))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()


class ExpectationRepository(BaseRepository[MarketExpectationRecord]):
    model_class = MarketExpectationRecord

    async def get_latest(self, indicator: str) -> MarketExpectationRecord | None:
        stmt = (
            select(self.model_class)
            .where(self.model_class.indicator == indicator)
            .order_by(desc(self.model_class.created_at))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()


class RegimeRepository(BaseRepository[MarketRegimeRecord]):
    model_class = MarketRegimeRecord

    async def get_current(self) -> MarketRegimeRecord | None:
        stmt = (
            select(self.model_class)
            .order_by(desc(self.model_class.created_at))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_history(self, limit: int = 100) -> Sequence[MarketRegimeRecord]:
        stmt = (
            select(self.model_class)
            .order_by(desc(self.model_class.created_at))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()


class ValidationRepository(BaseRepository[ValidationRecord]):
    model_class = ValidationRecord

    async def get_by_type(
        self, validation_type: str, limit: int = 50
    ) -> Sequence[ValidationRecord]:
        stmt = (
            select(self.model_class)
            .where(self.model_class.validation_type == validation_type)
            .order_by(desc(self.model_class.created_at))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()


class PortfolioRepository(BaseRepository[PortfolioSnapshot]):
    model_class = PortfolioSnapshot

    async def get_latest(self) -> PortfolioSnapshot | None:
        stmt = (
            select(self.model_class)
            .order_by(desc(self.model_class.created_at))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()


class ResearchRepository(BaseRepository[ResearchReport]):
    model_class = ResearchReport

    async def search_by_type(
        self, report_type: str, limit: int = 20
    ) -> Sequence[ResearchReport]:
        stmt = (
            select(self.model_class)
            .where(self.model_class.report_type == report_type)
            .order_by(desc(self.model_class.created_at))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()


class AlertRepository(BaseRepository[AlertRecord]):
    model_class = AlertRecord

    async def get_active(self) -> Sequence[AlertRecord]:
        stmt = (
            select(self.model_class)
            .where(self.model_class.is_acknowledged == False)
            .order_by(desc(self.model_class.created_at))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def acknowledge(self, alert_id: str) -> AlertRecord:
        from datetime import timezone
        now = datetime.now(timezone.utc)
        return await self.update(alert_id, is_acknowledged=True, acknowledged_at=now)


class AuditRepository(BaseRepository[AuditLog]):
    model_class = AuditLog

    async def get_for_record(
        self, record_id: str, table_name: str | None = None
    ) -> Sequence[AuditLog]:
        conditions = [self.model_class.record_id == record_id]
        if table_name:
            conditions.append(self.model_class.table_name == table_name)
        stmt = (
            select(self.model_class)
            .where(and_(*conditions))
            .order_by(desc(self.model_class.created_at))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()


class RuntimeRepository(BaseRepository[RuntimeMetric]):
    model_class = RuntimeMetric

    async def get_by_engine(
        self, engine: str, limit: int = 50
    ) -> Sequence[RuntimeMetric]:
        stmt = (
            select(self.model_class)
            .where(self.model_class.engine == engine)
            .order_by(desc(self.model_class.created_at))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()


class EventStoreRepository(BaseRepository[EventStore]):
    model_class = EventStore

    async def get_by_aggregate(
        self, aggregate_id: str, limit: int = 100
    ) -> Sequence[EventStore]:
        stmt = (
            select(self.model_class)
            .where(self.model_class.aggregate_id == aggregate_id)
            .order_by(self.model_class.created_at)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_events_before(
        self, event_type: str, before: datetime
    ) -> Sequence[EventStore]:
        stmt = (
            select(self.model_class)
            .where(
                and_(
                    self.model_class.event_type == event_type,
                    self.model_class.created_at <= before,
                )
            )
            .order_by(self.model_class.created_at)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()


class VersionHistoryRepository(BaseRepository[VersionHistory]):
    model_class = VersionHistory

    async def get_snapshots_before(
        self, record_id: str, timestamp: datetime
    ) -> Sequence[VersionHistory]:
        stmt = (
            select(self.model_class)
            .where(
                and_(
                    self.model_class.record_id == record_id,
                    self.model_class.created_at <= timestamp,
                )
            )
            .order_by(desc(self.model_class.version))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_at_timestamp(
        self, record_id: str, timestamp: datetime
    ) -> VersionHistory | None:
        snapshots = await self.get_snapshots_before(record_id, timestamp)
        return snapshots[0] if snapshots else None


# CQRS Read Model Repositories
class ReadModelRepository:
    """CQRS Read Model accessor — optimized for Mission Control dashboard queries."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_latest_regime(self) -> LatestRegimeReadModel | None:
        stmt = (
            select(LatestRegimeReadModel)
            .order_by(desc(LatestRegimeReadModel.created_at))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_active_alerts(self) -> Sequence[ActiveAlertsReadModel]:
        stmt = select(ActiveAlertsReadModel).order_by(
            desc(ActiveAlertsReadModel.created_at)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_portfolio_summary(self) -> PortfolioSummaryReadModel | None:
        stmt = (
            select(PortfolioSummaryReadModel)
            .order_by(desc(PortfolioSummaryReadModel.created_at))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_intelligence_summary(self) -> IntelligenceSummaryReadModel | None:
        stmt = (
            select(IntelligenceSummaryReadModel)
            .order_by(desc(IntelligenceSummaryReadModel.created_at))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()
