"""Domain models for the Market Regime Intelligence Engine."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from pydantic import BaseModel, ConfigDict, Field

from core.intelligence.analysis.result import SignalDirection


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------
# Snapshots & Classifications
# ------------------------------------------------------------------

class MarketRegimeSnapshot(BaseModel):
    """Multi-dimensional macro regime snapshot."""
    model_config = ConfigDict(frozen=True)

    economic_regime: str  # Expansion, Late Expansion, Slowdown, Recession, Recovery
    inflation_regime: str  # Deflation, Disinflation, Moderate Inflation, High Inflation, Stagflation
    monetary_regime: str  # Aggressive Tightening, Restrictive, Neutral, Easing, Aggressive Easing
    liquidity_regime: str  # Abundant, Normal, Tight, Liquidity Crisis
    risk_appetite_regime: str  # Risk On, Neutral, Risk Off, Flight To Safety, Panic
    credit_regime: str  # Easy Credit, Normal Credit, Tight Credit, Credit Crisis
    volatility_regime: str  # Low, Normal, Elevated, Extreme


class RegimeProbability(BaseModel):
    """Probability distribution over potential economic regimes."""
    model_config = ConfigDict(frozen=True)

    regime_name: str
    probability_pct: float  # Total sum across list must be 100.0


class RegimeTransition(BaseModel):
    """Regime transition trajectory step."""
    model_config = ConfigDict(frozen=True)

    from_regime: str
    to_regime: str
    confidence: float
    supporting_departments: list[str]
    reasoning: str
    estimated_duration: str
    transition_probability_pct: float


class RegimeForecast(BaseModel):
    """Forecast of the next expected regime."""
    model_config = ConfigDict(frozen=True)

    next_regime: str
    probability_pct: float
    expected_trigger: str
    expected_duration: str
    confidence: float
    supporting_departments: list[str]


class RegimeMemory(BaseModel):
    """Historical context and trajectory memory of regimes."""
    model_config = ConfigDict(frozen=True)

    previous_regime: str
    regime_duration_days: int
    transition_history: list[str]
    previous_confidence: float
    historical_stability_score: float
    consecutive_days_in_regime: int
    previous_drivers: list[str]
    timeline_summary: list[str]


class RegimeStability(BaseModel):
    """Quantitative stability & transition risk score."""
    model_config = ConfigDict(frozen=True)

    stability_score: float  # 0 to 100
    transition_risk_pct: float  # 0 to 100
    confidence_score: float  # 0 to 100


class RegimeHealth(BaseModel):
    """Single executive macro health score (0 to 100)."""
    model_config = ConfigDict(frozen=True)

    health_score: float  # 0 to 100
    health_label: str  # Robust, Stable, Vulnerable, Distressed, Critical
    key_drivers: list[str]


class CrossAssetExpectation(BaseModel):
    """Institutional asset-level expectation derived from regime."""
    model_config = ConfigDict(frozen=True)

    asset_symbol: str
    bias: SignalDirection
    confidence: float
    reasoning: str
    expected_time_horizon: str


class PortfolioImplication(BaseModel):
    """Actionable portfolio tilt recommendation."""
    model_config = ConfigDict(frozen=True)

    action: str  # Overweight USD, Underweight Duration, Long Gold, etc.
    target: str
    reasoning: str
    conviction: float


class RegimeRisk(BaseModel):
    """Regime-level risk factor."""
    model_config = ConfigDict(frozen=True)

    risk_name: str
    severity: str
    probability_pct: float
    mitigation_strategy: str


class ReasoningNode(BaseModel):
    """Node in an explainability graph."""
    model_config = ConfigDict(frozen=True)

    id: str
    label: str
    department: str
    finding: str


class ReasoningEdge(BaseModel):
    """Directed edge in an explainability graph."""
    model_config = ConfigDict(frozen=True)

    source_id: str
    target_id: str
    relationship: str


class ReasoningGraph(BaseModel):
    """Causal explainability graph representing macro transmission."""
    model_config = ConfigDict(frozen=True)

    nodes: list[ReasoningNode]
    edges: list[ReasoningEdge]


class RegimeTimelineStep(BaseModel):
    """Timeline step for dashboard visualization."""
    model_config = ConfigDict(frozen=True)

    period: str  # e.g., "2025 Q1", "Today", "Forecasted"
    regime_name: str
    status: str  # Historical, Active, Projected


class RegimeTimeline(BaseModel):
    """Complete chronological trajectory."""
    model_config = ConfigDict(frozen=True)

    steps: list[RegimeTimelineStep]


class RegimeContribution(BaseModel):
    """Department contribution weight to current regime."""
    model_config = ConfigDict(frozen=True)

    department_id: str
    contribution_weight: float
    bias: SignalDirection


# ------------------------------------------------------------------
# Report & Dashboard Contracts
# ------------------------------------------------------------------

class MarketRegimeReport(BaseModel):
    """Canonical Market Regime Research Report."""
    model_config = ConfigDict(frozen=True)

    executive_summary: str
    current_regime: str
    regime_snapshot: MarketRegimeSnapshot
    regime_probabilities: list[RegimeProbability]
    forecast: RegimeForecast
    transition: RegimeTransition
    memory: RegimeMemory
    stability: RegimeStability
    health: RegimeHealth
    historical_analog: str
    cross_asset_expectations: list[CrossAssetExpectation]
    portfolio_implications: list[PortfolioImplication]
    major_risks: list[RegimeRisk]
    confidence_explanation: str
    reasoning_chain: list[str]
    reasoning_graph: ReasoningGraph
    timeline: RegimeTimeline
    supporting_departments: list[str]
    expected_duration: str
    previous_regime: str
    potential_next_regime: str
    generated_at: datetime = Field(default_factory=utc_now)


class MarketRegimeDashboard(BaseModel):
    """Dashboard-ready contract for immediate frontend / UI rendering."""
    model_config = ConfigDict(frozen=True)

    health_score: float
    health_label: str
    stability_score: float
    transition_risk_pct: float
    current_regime: str
    previous_regime: str
    next_regime: str
    forecast_probability_pct: float
    cross_asset_biases: dict[str, str]
    top_portfolio_tilts: list[str]
    overall_confidence: float
    historical_match_name: str
    timeline: list[dict[str, str]]
    updated_at: datetime = Field(default_factory=utc_now)
