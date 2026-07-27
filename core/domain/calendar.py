"""Economic calendar domain — event scheduling and release window models."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from core.domain.economic_indicators import EconomicIndicator
from core.domain.enums import MarketImpactLevel


class CalendarEventStatus(str, Enum):
    """Status of a calendar event."""

    SCHEDULED  = "SCHEDULED"
    RELEASED   = "RELEASED"
    REVISED    = "REVISED"
    CANCELLED  = "CANCELLED"
    POSTPONED  = "POSTPONED"


class CalendarEvent(BaseModel):
    """A single scheduled economic data release.

    This model represents a *scheduled occurrence* — not the indicator type itself.
    The indicator type is referenced via :class:`EconomicIndicator`.
    """

    indicator: EconomicIndicator
    country_code: str = Field(..., min_length=2, max_length=2)
    release_time_utc: datetime
    forecast: float | None = None
    previous: float | None = None
    actual: float | None = None
    status: CalendarEventStatus = CalendarEventStatus.SCHEDULED
    impact: MarketImpactLevel = MarketImpactLevel.MEDIUM
    unit: str = Field(default="", description="Unit of measure (e.g. '%, K, M').")
    is_revised: bool = False
    revision_delta: float | None = None
    notes: str = Field(default="")

    @property
    def is_released(self) -> bool:
        """True if the event has already been released."""
        return self.status == CalendarEventStatus.RELEASED

    @property
    def is_surprise(self) -> bool:
        """True if actual deviates from forecast by >10%."""
        if self.actual is None or self.forecast is None or self.forecast == 0:
            return False
        return abs((self.actual - self.forecast) / self.forecast) > 0.10

    @property
    def surprise_direction(self) -> str:
        """'BEAT', 'MISS', or 'INLINE' relative to consensus."""
        if self.actual is None or self.forecast is None:
            return "UNKNOWN"
        if self.actual > self.forecast:
            return "BEAT"
        if self.actual < self.forecast:
            return "MISS"
        return "INLINE"

    @property
    def minutes_until_release(self) -> float:
        """Minutes remaining until scheduled release. Negative if past."""
        now = datetime.now(timezone.utc)
        return (self.release_time_utc - now).total_seconds() / 60


class CalendarWindow(BaseModel):
    """A collection of calendar events for a given analysis window."""

    model_config = ConfigDict(frozen=True)

    window_start_utc: datetime
    window_end_utc: datetime
    events: list[CalendarEvent] = Field(default_factory=list)

    @property
    def tier1_events(self) -> list[CalendarEvent]:
        """Filter to CRITICAL impact events."""
        return [e for e in self.events if e.impact == MarketImpactLevel.CRITICAL]

    @property
    def has_high_impact(self) -> bool:
        """True if any event is CRITICAL or HIGH impact."""
        return any(e.impact in (MarketImpactLevel.CRITICAL, MarketImpactLevel.HIGH)
                   for e in self.events)

    @property
    def event_count(self) -> int:
        return len(self.events)
