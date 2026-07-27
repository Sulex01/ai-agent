"""Builds typed intelligence context from ingestion services."""

from __future__ import annotations

from core.intelligence.context.models import (
    CurrencyStrengthSummary,
    EconomicEventSummary,
    IntelligenceContext,
    MarketSnapshotSummary,
    NewsSummary,
)
from core.intelligence.evidence.models import Evidence
from services.economic_service.calendar import get_calendar_events
from services.market_data_service.snapshot import get_dashboard_market_summary, get_forex_strength
from services.news_service.feed import get_news_feed


class ContextBuilder:
    """Assembles canonical IntelligenceContext from validated service outputs."""

    def build_context(
        self,
        query: str,
        *,
        event_limit: int = 8,
        news_limit: int = 8,
        evidence_records: list[Evidence] | None = None,
    ) -> IntelligenceContext:
        """Build a complete intelligence context package for the given query."""
        market_raw = get_dashboard_market_summary()
        events_raw = get_calendar_events(limit=event_limit)
        news_raw = get_news_feed(limit=news_limit)
        strength_raw = get_forex_strength()

        market = MarketSnapshotSummary(
            regime=str(market_raw.get("regime", "UNKNOWN")),
            forex_pair_count=len(market_raw.get("forex", {})),
            index_count=len(market_raw.get("indices", {})),
            commodity_count=len(market_raw.get("commodities", {})),
            timestamp=market_raw.get("timestamp"),
        )
        events = [
            EconomicEventSummary(
                event_name=str(item.get("event_name", "")),
                country=str(item.get("country", "")),
                currency=str(item.get("currency", "")),
                forecast=item.get("forecast"),
                previous=item.get("previous"),
                impact=str(item.get("impact", "MEDIUM")),
                release_time=item.get("release_time"),
            )
            for item in events_raw
        ]
        news = [
            NewsSummary(
                title=str(item.get("title", "")),
                source=str(item.get("source", "")),
                category=str(item.get("category", "")),
                impact_score=str(item.get("impact_score", "LOW")),
                summary=str(item.get("summary", "")),
            )
            for item in news_raw
        ]
        strength = CurrencyStrengthSummary(
            currency_strength={
                str(key): float(value)
                for key, value in strength_raw.get("currency_strength", {}).items()
            },
            timestamp=strength_raw.get("timestamp"),
        )

        return IntelligenceContext(
            query=query,
            market=market,
            economic_events=events,
            news_items=news,
            currency_strength=strength,
            evidence_records=evidence_records or [],
        )
