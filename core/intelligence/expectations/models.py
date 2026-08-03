"""Domain models for the Market Expectations Intelligence Engine."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from pydantic import BaseModel, ConfigDict, Field

from core.intelligence.analysis.result import SignalDirection


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------
# Core Sub-Models
# ------------------------------------------------------------------

class ConsensusProfile(BaseModel):
    """Consensus expectations aggregation."""
    model_config = ConfigDict(frozen=True)

    forecast_median: float
    forecast_mean: float
    highest_estimate: float
    lowest_estimate: float
    previous_value: float
    revision: float
    estimate_dispersion: float
    forecast_confidence: float
    forecast_stability: float
    consensus_quality: str  # Strong Consensus, Weak Consensus, Highly Uncertain, Consensus Shift, Consensus Breakdown


class SurpriseAnalysis(BaseModel):
    """Surprise calculations and Institutional Surprise Score."""
    model_config = ConfigDict(frozen=True)

    actual_value: float
    forecast_value: float
    absolute_surprise: float
    percentage_surprise: float
    standardized_surprise_zscore: float
    historical_percentile: float
    institutional_surprise_score: float  # 0 to 100
    surprise_classification: str  # Extreme Upside Surprise, Huge Positive, Positive, Inline, Negative, Huge Negative, Extreme Downside
    unexpectedness_tier: str  # Expected, Unexpected, Extremely Unexpected


class MispricingScore(BaseModel):
    """Quantitative mispricing metric."""
    model_config = ConfigDict(frozen=True)

    score: float  # 0 to 100 (95 = Massively Underpriced, 48 = Fairly Priced, 20 = Overpriced)
    label: str  # Massively Underpriced, Moderately Underpriced, Fairly Priced, Overpriced, Massively Overpriced
    primary_driver: str


class PricingAssessment(BaseModel):
    """Asset & Interest Rate Pricing Evaluation."""
    model_config = ConfigDict(frozen=True)

    pricing_status: str  # Fully Priced, Mostly Priced, Partially Priced, Underpriced, Overpriced, Completely Unexpected
    mispricing: MispricingScore
    interest_rate_pricing: str
    bond_pricing: str
    fx_pricing: str
    commodity_pricing: str
    equity_pricing: str
    sector_pricing: str


class PositioningAssessment(BaseModel):
    """Institutional market positioning state."""
    model_config = ConfigDict(frozen=True)

    positioning_state: str  # Crowded Long, Crowded Short, Balanced, Extreme Long, Extreme Short, Short Covering, Long Liquidation, Position Squeeze
    positioning_risk_score: float  # 0 to 100
    risk_description: str


class ReactionExpectation(BaseModel):
    """Expected market reaction dynamics."""
    model_config = ConfigDict(frozen=True)

    expected_direction: SignalDirection
    reaction_strength: float  # 0 to 100
    reaction_speed: str  # Immediate, Fast, Delayed, Sluggish
    reaction_persistence: str  # Transient, Short-Lived, Persistent, Multi-Day
    fade_probability_pct: float
    overshoot_undershoot: str  # Overshoot, Undershoot, Fair
    cross_asset_confirmation: list[str]


class ExpectationDrift(BaseModel):
    """Evolution of expectations before release."""
    model_config = ConfigDict(frozen=True)

    drift_24h: float
    drift_1w: float
    drift_1m: float
    drift_1q: float
    drift_since_previous: float
    drift_direction: str  # Expectations Rising, Expectations Falling, Stable, Rapid Repricing, Narrative Shift


class NarrativeMetrics(BaseModel):
    """Measurable metrics for a single macro narrative."""
    model_config = ConfigDict(frozen=True)

    narrative_name: str
    confidence_pct: float
    momentum: str  # Increasing, Stable, Weakening, Reversing
    fragility: str  # Low, Moderate, High, Extreme


class NarrativeState(BaseModel):
    """Deterministic narrative tracking state."""
    model_config = ConfigDict(frozen=True)

    dominant_narrative: NarrativeMetrics
    supporting_narratives: list[NarrativeMetrics]
    weak_narratives: list[NarrativeMetrics]
    narrative_momentum: str
    narrative_conflict_level: str  # Low, Moderate, High, Extreme
    narrative_shift_risk_pct: float


class ExpectationState(BaseModel):
    """Expectation State Machine state."""
    model_config = ConfigDict(frozen=True)

    current_state: str  # Building, Fully Priced, Overpriced, Underpriced, Breaking, Repricing, Capitulation, Normalization
    previous_state: str
    state_stability_score: float
    next_probable_state: str


class ExpectationDivergence(BaseModel):
    """Divergence across pricing, reality, Fed communication, and historical analogs."""
    model_config = ConfigDict(frozen=True)

    divergence_score: float  # 0 to 100
    divergence_tier: str  # Low Divergence, Moderate Divergence, Extreme Divergence
    market_vs_reality_gap: float
    fed_vs_market_gap: float
    analog_divergence_gap: float
    key_drivers: list[str]


class ExpectationHeatMap(BaseModel):
    """Expectation score map across departments/indicators for Mission Control."""
    model_config = ConfigDict(frozen=True)

    department_scores: dict[str, float]  # e.g., {"Inflation": 82, "Employment": 74, ...}
    hottest_department: str
    coolest_department: str


class HistoricalExpectationMatch(BaseModel):
    """Historical expectation behavior match."""
    model_config = ConfigDict(frozen=True)

    match_name: str  # e.g., "June 2022 CPI Beat"
    similarity_pct: float
    historical_surprise: str
    historical_positioning: str
    historical_pricing: str
    historical_outcome: str
    institutional_lessons: str
    confidence: float


class ExpectationConfidence(BaseModel):
    """Meta-confidence and explainability object."""
    model_config = ConfigDict(frozen=True)

    confidence_score: float  # 0 to 100
    reliability_score: float
    uncertainty_score: float
    data_quality_score: float
    explanation: str  # Detailed meta-confidence rationale


class ExpectationRisk(BaseModel):
    """Expectation tail risk."""
    model_config = ConfigDict(frozen=True)

    risk_name: str
    severity: str
    probability_pct: float
    description: str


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
    """Explainability graph representing expectation transmission."""
    model_config = ConfigDict(frozen=True)

    nodes: list[ReasoningNode]
    edges: list[ReasoningEdge]


class PortfolioExpectation(BaseModel):
    """Actionable expectation portfolio implication."""
    model_config = ConfigDict(frozen=True)

    action: str
    target: str
    reasoning: str
    conviction: float


class ExpectationTimelineStep(BaseModel):
    """Timeline step for dashboard visualization."""
    model_config = ConfigDict(frozen=True)

    period: str
    event: str
    status: str


class ExpectationTimeline(BaseModel):
    """Chronological trajectory of expectations."""
    model_config = ConfigDict(frozen=True)

    steps: list[ExpectationTimelineStep]


class ExpectationSnapshot(BaseModel):
    """Snapshot of expectations for quick consumption."""
    model_config = ConfigDict(frozen=True)

    indicator_name: str
    consensus_quality: str
    surprise_score: float
    mispricing_score: float
    positioning_state: str
    expectation_state: str
    alignment_score: float


# ------------------------------------------------------------------
# Report & Dashboard Contracts
# ------------------------------------------------------------------

class MarketExpectationReport(BaseModel):
    """Canonical Market Expectations Research Report."""
    model_config = ConfigDict(frozen=True)

    executive_summary: str
    snapshot: ExpectationSnapshot
    consensus: ConsensusProfile
    surprise: SurpriseAnalysis
    pricing: PricingAssessment
    positioning: PositioningAssessment
    reaction: ReactionExpectation
    drift: ExpectationDrift
    narrative: NarrativeState
    expectation_state: ExpectationState
    divergence: ExpectationDivergence
    alignment_score: float  # 0 to 100
    heat_map: ExpectationHeatMap
    historical_match: HistoricalExpectationMatch
    portfolio_implications: list[PortfolioExpectation]
    cross_asset_expectations: dict[str, str]
    major_risks: list[ExpectationRisk]
    confidence: ExpectationConfidence
    reasoning_graph: ReasoningGraph
    supporting_departments: list[str]
    expected_market_reaction: str
    potential_narrative_shift: str
    generated_at: datetime = Field(default_factory=utc_now)


class ExpectationDashboard(BaseModel):
    """Dashboard contract formatted for immediate Mission Control UI rendering."""
    model_config = ConfigDict(frozen=True)

    alignment_score: float
    surprise_score: float
    mispricing_score: float
    divergence_score: float
    expectation_state: str
    positioning_state: str
    dominant_narrative: str
    narrative_confidence_pct: float
    heat_map_scores: dict[str, float]
    top_portfolio_tilts: list[str]
    historical_match_name: str
    overall_confidence_pct: float
    confidence_explanation: str
    updated_at: datetime = Field(default_factory=utc_now)
