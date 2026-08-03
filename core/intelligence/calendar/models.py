"""Domain models for the Economic Calendar Intelligence Engine (Sprint 19)."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------
# Enums
# ------------------------------------------------------------------

class EventImportanceLevel(str, Enum):
    CRITICAL = "Critical"     # FOMC, CPI, NFP
    HIGH = "High"             # GDP, PCE, Retail Sales
    MEDIUM = "Medium"         # Housing, PMI, ISM
    LOW = "Low"               # Regional surveys


class EventTimelineStage(str, Enum):
    T_MINUS_7D = "T-7 Days"
    T_MINUS_3D = "T-3 Days"
    T_MINUS_24H = "T-24 Hours"
    T_MINUS_1H  = "T-1 Hour"
    RELEASED    = "Released"
    POST_ANALYSIS = "Post Analysis"
    ARCHIVED    = "Archived"


class ScenarioType(str, Enum):
    BASE_CASE   = "Base Case"
    BULL_CASE   = "Bull Case"
    BEAR_CASE   = "Bear Case"
    TAIL_RISK   = "Tail Risk"
    BLACK_SWAN  = "Black Swan"


class AlertSeverity(str, Enum):
    CRITICAL = "Critical"
    HIGH     = "High"
    MEDIUM   = "Medium"
    INFO     = "Info"


class WeekType(str, Enum):
    HIGH_VOLATILITY  = "High Volatility Week"
    MEDIUM_VOLATILITY = "Medium Volatility Week"
    LOW_VOLATILITY   = "Low Volatility Week"
    QUIET            = "Quiet Week"


# ------------------------------------------------------------------
# Core Event Models
# ------------------------------------------------------------------

class EconomicEvent(BaseModel):
    """Represents a single raw economic release on the calendar."""
    model_config = ConfigDict(frozen=True)

    event_id: UUID = Field(default_factory=uuid4)
    indicator: str
    source_agency: str
    scheduled_time: datetime
    timezone: str = "UTC"
    forecast: float | None = None
    previous: float | None = None
    description: str = ""


class EventImportance(BaseModel):
    """Importance scoring for an economic event."""
    model_config = ConfigDict(frozen=True)

    indicator: str
    score: float                    # 0–100
    level: EventImportanceLevel
    rationale: str


class EventRisk(BaseModel):
    """Risk assessment for an economic event."""
    model_config = ConfigDict(frozen=True)

    indicator: str
    surprise_risk: float            # 0–100
    volatility_risk: float          # 0–100
    positioning_risk: float         # 0–100
    narrative_risk: float           # 0–100
    policy_risk: float              # 0–100
    overall_risk: float             # 0–100
    dominant_risk: str
    explanation: str


class EventDependency(BaseModel):
    """Maps a release to the downstream FIOS components it triggers."""
    model_config = ConfigDict(frozen=True)

    indicator: str
    affected_departments: list[str]
    affected_engines: list[str]
    affected_assets: list[str]
    propagation_chain: list[str]    # Ordered list: dept → expectations → regime → decision


class EventImpact(BaseModel):
    """Expected market impact of a release."""
    model_config = ConfigDict(frozen=True)

    indicator: str
    high_exposure_assets: list[str]
    expected_volatility_label: str  # "Very High", "High", "Medium", "Low"
    expected_vol_score: float       # 0–100
    narrative_sensitivity: str      # How much can this shift the macro narrative
    policy_sensitivity: str         # Can this change a central bank view


class EventExpectation(BaseModel):
    """Market expectation context for an upcoming release."""
    model_config = ConfigDict(frozen=True)

    indicator: str
    consensus_forecast: float | None
    whisper_number: float | None    # Institutional whisper vs published consensus
    positioning_bias: str           # "Long USD", "Short Bonds", etc.
    crowding_level: str             # "Extreme", "High", "Moderate", "Low"
    priced_in_pct: float            # How much of the move is priced in (0–100)
    explanation: str


class EventScenario(BaseModel):
    """A single deterministic scenario for an event outcome."""
    model_config = ConfigDict(frozen=True)

    scenario_type: ScenarioType
    condition: str                  # e.g. "CPI > 4.5% YoY"
    probability_pct: float
    expected_market_reaction: str
    affected_assets: list[str]
    narrative_shift: str
    policy_implication: str


class EventTimeline(BaseModel):
    """Tracks the full lifecycle of an event from scheduling to archiving."""
    model_config = ConfigDict(frozen=True)

    event_id: UUID
    indicator: str
    current_stage: EventTimelineStage
    stage_history: list[str] = Field(default_factory=list)
    scheduled_release: datetime
    actual_release: datetime | None = None


class CalendarConflict(BaseModel):
    """A conflict of high-impact events in close temporal proximity."""
    model_config = ConfigDict(frozen=True)

    conflict_id: UUID = Field(default_factory=uuid4)
    events: list[str]               # List of conflicting indicator names
    window_minutes: int             # Time window within which all events fall
    max_importance_level: EventImportanceLevel
    warning_message: str


class EventCluster(BaseModel):
    """A cluster of releases within a weekly window."""
    model_config = ConfigDict(frozen=True)

    week_label: str                 # e.g. "2026-W31"
    week_type: WeekType
    events_by_day: dict[str, list[str]]   # {"Monday": [], "Wednesday": ["CPI", "PPI"]}
    total_critical: int
    total_high: int
    total_medium: int
    total_low: int
    summary: str


class ReleaseProbability(BaseModel):
    """Probabilistic assessment of various outcomes for an upcoming release."""
    model_config = ConfigDict(frozen=True)

    indicator: str
    prob_beat_pct: float
    prob_inline_pct: float
    prob_miss_pct: float
    prob_expectations_change_pct: float
    prob_revision_pct: float
    prob_volatility_expansion_pct: float
    prob_narrative_change_pct: float
    explanation: str


class EventAlert(BaseModel):
    """Institutional alert for upcoming high-impact events."""
    model_config = ConfigDict(frozen=True)

    alert_id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(default_factory=utc_now)
    indicator: str
    severity: AlertSeverity
    timeline_stage: EventTimelineStage
    message: str
    affected_departments: list[str]
    action_required: str


# ------------------------------------------------------------------
# Calendar-Level Composite Models
# ------------------------------------------------------------------

class CalendarEvent(BaseModel):
    """Full enriched institutional view of a single economic event."""
    model_config = ConfigDict(frozen=True)

    event: EconomicEvent
    importance: EventImportance
    risk: EventRisk
    dependency: EventDependency
    impact: EventImpact
    expectation: EventExpectation
    scenarios: list[EventScenario]
    timeline: EventTimeline
    probability: ReleaseProbability
    alerts: list[EventAlert] = Field(default_factory=list)


class CalendarDashboard(BaseModel):
    """Snapshot of all upcoming events for Mission Control."""
    model_config = ConfigDict(frozen=True)

    generated_at: datetime = Field(default_factory=utc_now)
    upcoming_events: list[CalendarEvent]
    active_conflicts: list[CalendarConflict]
    week_cluster: EventCluster | None
    total_critical: int
    total_high: int
    summary: str


class CalendarReport(BaseModel):
    """Full institutional calendar intelligence report."""
    model_config = ConfigDict(frozen=True)

    report_id: UUID = Field(default_factory=uuid4)
    generated_at: datetime = Field(default_factory=utc_now)
    dashboard: CalendarDashboard
    historical_analog: str
    macro_regime_context: str
    institutional_recommendation: str
