"""Domain models for the Mission Control Platform (Sprint 21)."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------
# UI & Dashboard Enums
# ------------------------------------------------------------------

class ThemeMode(str, Enum):
    DARK_BLOOMBERG = "DarkBloomberg"
    LIGHT_INSTITUTIONAL = "LightInstitutional"
    HIGH_CONTRAST = "HighContrast"


class AlertSeverity(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    INFO = "Info"


class WidgetType(str, Enum):
    EXECUTIVE_CARD = "ExecutiveCard"
    METRIC_CARD = "MetricCard"
    HEATMAP = "Heatmap"
    RISK_GAUGE = "RiskGauge"
    CONFIDENCE_GAUGE = "ConfidenceGauge"
    CONVICTION_GAUGE = "ConvictionGauge"
    TIMELINE = "Timeline"
    SECTOR_MAP = "SectorMap"
    CORRELATION_MATRIX = "CorrelationMatrix"
    TRANSMISSION_GRAPH = "TransmissionGraph"
    REASONING_GRAPH = "ReasoningGraph"
    ECONOMIC_CALENDAR = "EconomicCalendar"
    NOTIFICATION_PANEL = "NotificationPanel"
    MARKET_CLOCK = "MarketClock"
    WATCHLIST = "Watchlist"
    ASSET_TABLE = "AssetTable"
    PORTFOLIO_TABLE = "PortfolioTable"
    CHART = "Chart"


# ------------------------------------------------------------------
# Widget & Layout Models
# ------------------------------------------------------------------

class UIWidget(BaseModel):
    """Reusable UI widget model."""
    model_config = ConfigDict(frozen=True)

    widget_id: str
    title: str
    widget_type: WidgetType
    data: dict[str, Any]
    width_span: int = 1  # 1 to 4 grid columns
    height_span: int = 1


class UILayout(BaseModel):
    """Layout configuration for a dashboard grid."""
    model_config = ConfigDict(frozen=True)

    dashboard_id: str
    theme: ThemeMode = ThemeMode.DARK_BLOOMBERG
    columns: int = 4
    widgets: list[UIWidget]


# ------------------------------------------------------------------
# Notification & Alert Models
# ------------------------------------------------------------------

class SystemAlert(BaseModel):
    """Institutional alert record."""
    model_config = ConfigDict(frozen=True)

    alert_id: UUID = Field(default_factory=uuid4)
    severity: AlertSeverity
    source: str
    message: str
    recommended_action: str
    timestamp: datetime = Field(default_factory=utc_now)


class NotificationItem(BaseModel):
    """Live notification item for the feed panel."""
    model_config = ConfigDict(frozen=True)

    notification_id: UUID = Field(default_factory=uuid4)
    category: str  # e.g., "Release", "RegimeChange", "Decision"
    title: str
    body: str
    timestamp: datetime = Field(default_factory=utc_now)


# ------------------------------------------------------------------
# Specific Dashboard Models
# ------------------------------------------------------------------

class ExecutiveDashboardView(BaseModel):
    """Executive Dashboard summary view."""
    model_config = ConfigDict(frozen=True)

    current_regime: str
    institutional_bias: str
    confidence_pct: float
    conviction_pct: float
    market_health_score: float
    top_risks: list[str]
    top_opportunities: list[str]
    recommended_actions: list[str]
    portfolio_summary: dict[str, Any]
    macro_scorecard: dict[str, float]
    updated_at: datetime = Field(default_factory=utc_now)


class MacroDepartmentState(BaseModel):
    """Single department state for the Macro Dashboard."""
    model_config = ConfigDict(frozen=True)

    department_name: str
    current_state: str
    bias: str
    confidence: float
    trend: str
    risk: str
    evidence: list[str]


class MacroDashboardView(BaseModel):
    """Macro Dashboard view summarizing all 11 departments."""
    model_config = ConfigDict(frozen=True)

    departments: list[MacroDepartmentState]
    overall_macro_score: float
    updated_at: datetime = Field(default_factory=utc_now)


class ExpectationDashboardView(BaseModel):
    """Market Expectations Dashboard view."""
    model_config = ConfigDict(frozen=True)

    consensus_summary: str
    surprise_score: float
    pricing_state: str
    mispricing_score: float
    positioning_bias: str
    alignment_summary: str
    heatmap_data: dict[str, float]
    updated_at: datetime = Field(default_factory=utc_now)


class RegimeDashboardView(BaseModel):
    """Market Regime Dashboard view."""
    model_config = ConfigDict(frozen=True)

    economic_regime: str
    inflation_regime: str
    liquidity_state: str
    monetary_policy: str
    risk_appetite: str
    transition_probability: float
    forecast_summary: str
    historical_match: str
    updated_at: datetime = Field(default_factory=utc_now)


class CrossAssetDashboardView(BaseModel):
    """Cross Asset Dashboard view."""
    model_config = ConfigDict(frozen=True)

    currencies_bias: str
    treasuries_bias: str
    commodities_bias: str
    equities_bias: str
    sector_rotation_theme: str
    volatility_state: str
    liquidity_state: str
    capital_flow_state: str
    cross_asset_score: float
    updated_at: datetime = Field(default_factory=utc_now)


class DecisionDashboardView(BaseModel):
    """Decision Dashboard view."""
    model_config = ConfigDict(frozen=True)

    institutional_bias: str
    conviction_pct: float
    confidence_pct: float
    execution_signal: str
    capital_allocation: dict[str, float]
    portfolio_tilt: str
    recommended_trades: list[str]
    invalidation_conditions: list[str]
    reasoning_chain: str
    updated_at: datetime = Field(default_factory=utc_now)


class CalendarDashboardView(BaseModel):
    """Calendar Dashboard view."""
    model_config = ConfigDict(frozen=True)

    upcoming_events_count: int
    critical_events_count: int
    week_volatility_type: str
    active_conflicts_count: int
    recommendation: str
    updated_at: datetime = Field(default_factory=utc_now)


class ValidationDashboardView(BaseModel):
    """Validation Dashboard view."""
    model_config = ConfigDict(frozen=True)

    accuracy_score: float
    calibration_score: float
    pnl_simulated: float
    win_rate_pct: float
    sharpe_ratio: float
    max_drawdown_pct: float
    shadow_portfolio_status: str
    updated_at: datetime = Field(default_factory=utc_now)


class PortfolioDashboardView(BaseModel):
    """Portfolio Dashboard view."""
    model_config = ConfigDict(frozen=True)

    allocations: dict[str, float]  # Asset -> %
    risk_budget_pct: float
    sector_exposures: dict[str, float]
    currency_exposures: dict[str, float]
    duration_years: float
    expected_return_pct: float
    updated_at: datetime = Field(default_factory=utc_now)


class ResearchCenterView(BaseModel):
    """Research Workspace view."""
    model_config = ConfigDict(frozen=True)

    morning_brief: str
    executive_brief: str
    weekly_outlook: str
    monthly_outlook: str
    available_reports: list[str]
    generated_at: datetime = Field(default_factory=utc_now)


class MarketReplayState(BaseModel):
    """Historical Market Replay engine state."""
    model_config = ConfigDict(frozen=True)

    is_replaying: bool = False
    active_preset: str | None = None  # e.g. "2008_CRISIS", "COVID_CRASH", "2022_INFLATION"
    current_replay_time: datetime | None = None
    events_replayed_count: int = 0


# ------------------------------------------------------------------
# Aggregated Mission Control Snapshot
# ------------------------------------------------------------------

class MissionControlSnapshot(BaseModel):
    """Complete institutional OS state snapshot."""
    model_config = ConfigDict(frozen=True)

    timestamp: datetime = Field(default_factory=utc_now)
    executive: ExecutiveDashboardView
    macro: MacroDashboardView
    expectations: ExpectationDashboardView
    regime: RegimeDashboardView
    cross_asset: CrossAssetDashboardView
    decision: DecisionDashboardView
    calendar: CalendarDashboardView
    validation: ValidationDashboardView
    portfolio: PortfolioDashboardView
    research: ResearchCenterView
    alerts: list[SystemAlert]
    notifications: list[NotificationItem]
    replay_state: MarketReplayState
