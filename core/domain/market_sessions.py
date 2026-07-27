"""Market sessions domain — canonical trading session definitions."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from core.domain.enums import LiquidityTier, TradingSession


class SessionOverlap(str, Enum):
    """Named overlap periods between major sessions."""

    TOKYO_LONDON   = "TOKYO_LONDON"    # 07:00–09:00 UTC
    LONDON_NEW_YORK = "LONDON_NEW_YORK"  # 13:00–17:00 UTC (peak liquidity)


class MarketSessionMetadata(BaseModel):
    """Rich metadata for a trading session."""

    model_config = ConfigDict(frozen=True)

    session: TradingSession
    display_name: str
    open_utc: str = Field(..., description="Session open time in UTC (HH:MM).")
    close_utc: str = Field(..., description="Session close time in UTC (HH:MM).")
    peak_liquidity_utc: str = Field(default="", description="Peak liquidity time in UTC.")
    utc_offset_hours: float = Field(..., description="Primary UTC offset of the session's hub city.")
    liquidity_tier: LiquidityTier
    primary_pairs: list[str] = Field(default_factory=list)
    notes: str = Field(default="")


SESSION_REGISTRY: dict[TradingSession, MarketSessionMetadata] = {
    TradingSession.SYDNEY: MarketSessionMetadata(
        session=TradingSession.SYDNEY,
        display_name="Sydney Session",
        open_utc="22:00",   # Previous day
        close_utc="07:00",
        peak_liquidity_utc="23:00",
        utc_offset_hours=10.0,
        liquidity_tier=LiquidityTier.SEMI_LIQUID,
        primary_pairs=["AUDUSD", "NZDUSD", "AUDJPY"],
        notes="Lowest liquidity session; AUD/NZD most active.",
    ),
    TradingSession.TOKYO: MarketSessionMetadata(
        session=TradingSession.TOKYO,
        display_name="Tokyo Session",
        open_utc="00:00",
        close_utc="09:00",
        peak_liquidity_utc="02:00",
        utc_offset_hours=9.0,
        liquidity_tier=LiquidityTier.LIQUID,
        primary_pairs=["USDJPY", "EURJPY", "GBPJPY", "AUDJPY"],
        notes="JPY pairs most active; Asia equities drive sentiment.",
    ),
    TradingSession.LONDON: MarketSessionMetadata(
        session=TradingSession.LONDON,
        display_name="London Session",
        open_utc="08:00",
        close_utc="17:00",
        peak_liquidity_utc="09:00",
        utc_offset_hours=0.0,
        liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        primary_pairs=["EURUSD", "GBPUSD", "USDJPY", "EURGBP", "USDCHF"],
        notes="Largest FX session by volume; European equities and rates dominant.",
    ),
    TradingSession.NEW_YORK: MarketSessionMetadata(
        session=TradingSession.NEW_YORK,
        display_name="New York Session",
        open_utc="13:00",
        close_utc="22:00",
        peak_liquidity_utc="14:00",
        utc_offset_hours=-5.0,
        liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        primary_pairs=["EURUSD", "USDJPY", "GBPUSD", "USDCAD", "USDMXN"],
        notes="US data releases and equities drive moves; USD pairs most active.",
    ),
    TradingSession.OVERLAP: MarketSessionMetadata(
        session=TradingSession.OVERLAP,
        display_name="London / New York Overlap",
        open_utc="13:00",
        close_utc="17:00",
        peak_liquidity_utc="14:00",
        utc_offset_hours=0.0,
        liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        primary_pairs=["EURUSD", "GBPUSD", "USDJPY"],
        notes="Highest liquidity window of the trading day. ~70% of daily FX volume.",
    ),
}


def get_session_metadata(session: TradingSession) -> MarketSessionMetadata:
    """Return session metadata."""
    return SESSION_REGISTRY[session]


def get_peak_sessions() -> list[TradingSession]:
    """Return sessions with ultra-liquid liquidity tier."""
    return [s for s, m in SESSION_REGISTRY.items()
            if m.liquidity_tier == LiquidityTier.ULTRA_LIQUID]
