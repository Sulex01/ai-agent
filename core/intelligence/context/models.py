"""Domain models for the Context Engine."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from core.intelligence.evidence.models import Evidence


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MarketSnapshotSummary(BaseModel):
    """Summarized market state for AI department consumption."""

    regime: str = Field(default="UNKNOWN")
    forex_pair_count: int = Field(default=0)
    index_count: int = Field(default=0)
    commodity_count: int = Field(default=0)
    timestamp: datetime | None = None


class EconomicEventSummary(BaseModel):
    """Summarized economic calendar event."""

    event_name: str
    country: str
    currency: str
    forecast: str | None = None
    previous: str | None = None
    impact: str
    release_time: str | None = None


class NewsSummary(BaseModel):
    """Summarized news article for context assembly."""

    title: str
    source: str
    category: str
    impact_score: str
    summary: str = ""


class CurrencyStrengthSummary(BaseModel):
    """Aggregated currency strength readings."""

    currency_strength: dict[str, float] = Field(default_factory=dict)
    timestamp: datetime | None = None


class IntelligenceContext(BaseModel):
    """Canonical context package consumed by AI departments — never raw API data."""

    query: str
    market: MarketSnapshotSummary
    economic_events: list[EconomicEventSummary] = Field(default_factory=list)
    news_items: list[NewsSummary] = Field(default_factory=list)
    currency_strength: CurrencyStrengthSummary = Field(default_factory=CurrencyStrengthSummary)
    evidence_records: list[Evidence] = Field(default_factory=list)
    assembled_at: datetime = Field(default_factory=utc_now)

    def to_prompt_block(self) -> str:
        """Render the context as a structured text block for LLM prompts."""
        lines = [
            f"QUERY: {self.query}",
            f"MARKET REGIME: {self.market.regime}",
            f"FOREX PAIRS TRACKED: {self.market.forex_pair_count}",
            "TOP ECONOMIC EVENTS:",
        ]
        for event in self.economic_events[:5]:
            lines.append(
                f"- {event.event_name} ({event.currency}) impact={event.impact} "
                f"forecast={event.forecast or 'N/A'}"
            )
        lines.append("RECENT NEWS:")
        for item in self.news_items[:5]:
            lines.append(f"- [{item.category}] {item.title} ({item.source})")
        lines.append("CURRENCY STRENGTH:")
        for currency, value in self.currency_strength.currency_strength.items():
            lines.append(f"- {currency}: {value:.2f}%")
        if self.evidence_records:
            lines.append("VALIDATED EVIDENCE:")
            for record in self.evidence_records[:10]:
                lines.append(f"- {record.summary} (confidence={record.confidence})")
        return "\n".join(lines)
