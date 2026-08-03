"""Institutional Search Engine for the Persistent Intelligence Database.

Supports:
  - Full-text search across intelligence artifacts.
  - Date/time range filtering.
  - Country, indicator, asset, regime, confidence filtering.
  - Pagination and sorting.
  - Time-range queries.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Sequence, Type

from sqlalchemy import select, and_, or_, func, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.models import (
    CanonicalMarketDataRecord,
    EconomicReleaseRecord,
    MarketRegimeRecord,
    InstitutionalDecisionRecord,
    AlertRecord,
    ResearchReport,
    DepartmentDecisionRecord,
    ValidationRecord,
)
from core.database.exceptions import SearchError

logger = logging.getLogger(__name__)


@dataclass
class SearchQuery:
    """Structured query descriptor for institutional searches."""
    text: str | None = None
    indicator: str | None = None
    asset: str | None = None
    country: str | None = None
    regime: str | None = None
    decision: str | None = None
    min_confidence: float | None = None
    max_confidence: float | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    sort_by: str = "created_at"
    descending: bool = True
    limit: int = 50
    offset: int = 0
    extra_filters: dict[str, Any] = field(default_factory=dict)


@dataclass
class SearchResult:
    """Container for paginated search results."""
    items: list[Any]
    total: int
    limit: int
    offset: int
    query: SearchQuery


class InstitutionalSearchEngine:
    """Provides fast, indexed, multi-filter search across all PID tables."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def search_market_data(self, query: SearchQuery) -> SearchResult:
        """Search CanonicalMarketData by indicator, asset, date range."""
        return await self._generic_search(
            CanonicalMarketDataRecord,
            query,
            text_fields=["indicator", "asset", "source"],
        )

    async def search_regimes(self, query: SearchQuery) -> SearchResult:
        """Search MarketRegimeRecord by regime name."""
        return await self._generic_search(
            MarketRegimeRecord,
            query,
            text_fields=["regime", "sub_regime"],
        )

    async def search_decisions(self, query: SearchQuery) -> SearchResult:
        """Search InstitutionalDecisionRecord by asset, action."""
        return await self._generic_search(
            InstitutionalDecisionRecord,
            query,
            text_fields=["asset", "action", "rationale"],
        )

    async def search_alerts(self, query: SearchQuery) -> SearchResult:
        """Search AlertRecord by severity, category."""
        return await self._generic_search(
            AlertRecord,
            query,
            text_fields=["title", "message", "category"],
        )

    async def search_research(self, query: SearchQuery) -> SearchResult:
        """Search ResearchReport by title, type."""
        return await self._generic_search(
            ResearchReport,
            query,
            text_fields=["title", "summary", "report_type"],
        )

    async def search_economic_releases(self, query: SearchQuery) -> SearchResult:
        """Search EconomicReleaseRecord by indicator, country."""
        return await self._generic_search(
            EconomicReleaseRecord,
            query,
            text_fields=["indicator", "country"],
        )

    async def _generic_search(
        self,
        model: Type,
        query: SearchQuery,
        text_fields: list[str],
    ) -> SearchResult:
        """Shared implementation for filtered, paginated search."""
        try:
            conditions = []

            # Full-text search across specified text fields
            if query.text:
                text_conditions = []
                for field_name in text_fields:
                    col = getattr(model, field_name, None)
                    if col is not None:
                        text_conditions.append(
                            col.ilike(f"%{query.text}%")
                        )
                if text_conditions:
                    conditions.append(or_(*text_conditions))

            # Structured field filters
            if query.indicator and hasattr(model, "indicator"):
                conditions.append(model.indicator.ilike(f"%{query.indicator}%"))
            if query.asset and hasattr(model, "asset"):
                conditions.append(model.asset == query.asset)
            if query.country and hasattr(model, "country"):
                conditions.append(model.country == query.country)
            if query.regime and hasattr(model, "regime"):
                conditions.append(model.regime == query.regime)
            if query.decision and hasattr(model, "action"):
                conditions.append(model.action == query.decision)
            if query.min_confidence and hasattr(model, "confidence"):
                conditions.append(model.confidence >= query.min_confidence)
            if query.max_confidence and hasattr(model, "confidence"):
                conditions.append(model.confidence <= query.max_confidence)

            # Date range
            if query.start_time and hasattr(model, "created_at"):
                conditions.append(model.created_at >= query.start_time)
            if query.end_time and hasattr(model, "created_at"):
                conditions.append(model.created_at <= query.end_time)

            # Extra explicit filters
            for f_name, f_val in query.extra_filters.items():
                col = getattr(model, f_name, None)
                if col is not None:
                    conditions.append(col == f_val)

            where_clause = and_(*conditions) if conditions else True

            # Count query
            count_stmt = select(func.count()).select_from(model).where(where_clause)
            total = (await self.session.execute(count_stmt)).scalar_one()

            # Data query
            sort_col = getattr(model, query.sort_by, model.created_at)
            order = desc(sort_col) if query.descending else asc(sort_col)
            data_stmt = (
                select(model)
                .where(where_clause)
                .order_by(order)
                .offset(query.offset)
                .limit(query.limit)
            )
            rows = (await self.session.execute(data_stmt)).scalars().all()

            return SearchResult(
                items=list(rows),
                total=total,
                limit=query.limit,
                offset=query.offset,
                query=query,
            )

        except Exception as e:
            raise SearchError(
                f"Search failed on {model.__name__}: {e}", cause=e
            ) from e
