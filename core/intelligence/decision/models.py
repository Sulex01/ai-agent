"""Domain models for the Institutional Decision Engine (Sprint 16)."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field

from core.intelligence.analysis.result import SignalDirection


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------
# Core Atomic Models
# ------------------------------------------------------------------

class ConflictResolution(BaseModel):
    """Result of resolving cross-department disagreements."""
    model_config = ConfigDict(frozen=True)

    resolved_bias: SignalDirection
    weighted_confidence: float
    conflict_level: str   # None, Low, Moderate, High, Extreme
    conflict_count: int
    resolution_method: str
    dissenting_departments: list[str]
    explanation: str


class DecisionScenario(BaseModel):
    """Single macro scenario with probability, catalysts, and asset implications."""
    model_config = ConfigDict(frozen=True)

    scenario_type: str   # Base Case, Bull Case, Bear Case, Tail Risk, Black Swan
    probability_pct: float
    catalysts: list[str]
    expected_timeline: str
    asset_winners: list[str]
    asset_losers: list[str]
    narrative: str


class DecisionRisk(BaseModel):
    """Categorized systemic macro risk."""
    model_config = ConfigDict(frozen=True)

    risk_name: str
    risk_category: str   # Policy, Liquidity, Inflation, Growth, Geopolitical, Credit
    severity: str        # Critical, High, Moderate, Low
    probability_pct: float
    expected_impact: str
    mitigation: str


class ExecutionSignal(BaseModel):
    """Optimal execution timing signal."""
    model_config = ConfigDict(frozen=True)

    signal: str          # Act Immediately, Wait, Scale In, Reduce Exposure, Hold, Exit
    urgency: str         # Immediate, This Week, This Month, Conditional
    reasoning: str
    catalyst_needed: str | None = None


class DecisionRecommendation(BaseModel):
    """Actionable institutional trade recommendation."""
    model_config = ConfigDict(frozen=True)

    action: str           # Long, Short, Overweight, Underweight, Rotate into, Avoid
    target: str           # USD, Gold, US2Y, Financials, etc.
    confidence: float
    time_horizon: str     # 1-2 Weeks, 1-3 Months, 3-6 Months, 6-12 Months
    supporting_evidence: list[str]
    historical_analog: str
    invalidation_conditions: list[str]


class CrossAssetRecommendation(BaseModel):
    """Per-asset directional call with bias and conviction."""
    model_config = ConfigDict(frozen=True)

    asset: str
    bias: SignalDirection
    conviction: float    # 0-100
    reasoning: str


class ReasoningNode(BaseModel):
    """Node in the cross-department explainability tree."""
    model_config = ConfigDict(frozen=True)

    id: str
    label: str
    source: str
    finding: str
    depth: int = 0


class ReasoningEdge(BaseModel):
    """Directed edge in the reasoning graph."""
    model_config = ConfigDict(frozen=True)

    source_id: str
    target_id: str
    relationship: str


class ReasoningGraph(BaseModel):
    """Full cross-department explainability graph."""
    model_config = ConfigDict(frozen=True)

    nodes: list[ReasoningNode]
    edges: list[ReasoningEdge]


class ConvictionProfile(BaseModel):
    """Institutional conviction score — how large to bet, separate from confidence."""
    model_config = ConfigDict(frozen=True)

    conviction_score: float   # 0-100
    conviction_tier: str      # Extreme, High, Moderate, Low, Minimal
    confidence_score: float
    divergence: float         # confidence - conviction; explains gap
    sizing_recommendation: str  # Aggressive, Moderate, Defensive, Preserve Capital
    reasoning: str


class PortfolioAllocation(BaseModel):
    """Portfolio-level position weighting."""
    model_config = ConfigDict(frozen=True)

    asset: str
    allocation_pct: float  # + for long, - for short
    rationale: str


class PortfolioConstruction(BaseModel):
    """Full portfolio construction output."""
    model_config = ConfigDict(frozen=True)

    positions: list[PortfolioAllocation]
    cash_pct: float
    risk_budget_pct: float
    regime_tilt: str     # Cyclical, Defensive, Balanced, Risk-Off


class CapitalAllocation(BaseModel):
    """Capital deployment recommendation."""
    model_config = ConfigDict(frozen=True)

    stance: str         # Aggressive, Moderate, Defensive, Preserve Capital
    max_exposure_pct: float
    rationale: str
    conditions_to_deploy: list[str]
    conditions_to_reduce: list[str]


class DecisionGrade(BaseModel):
    """Quality grade of the institutional decision itself."""
    model_config = ConfigDict(frozen=True)

    grade: str              # A+, A, B+, B, C+, C, D
    score: float            # 0-100
    department_agreement_pct: float
    conflict_level: str
    historical_support_pct: float
    regime_stability_pct: float
    expectations_alignment_pct: float
    rationale: str
    positioning_guidance: str   # Aggressive, Moderate, Avoid Aggressive Positioning


class DecisionMemoryEntry(BaseModel):
    """Single historical decision record stored in memory."""
    model_config = ConfigDict(frozen=True)

    decision_id: UUID = Field(default_factory=uuid4)
    decision_number: int
    date: datetime = Field(default_factory=utc_now)
    bias: SignalDirection
    confidence: float
    conviction: float
    regime: str
    outcome: str | None = None     # Known after the fact
    accuracy: float | None = None  # 0-100 after resolution
    mistakes: list[str] = Field(default_factory=list)
    lessons: list[str] = Field(default_factory=list)


class MacroPlaybookEntry(BaseModel):
    """Macro playbook for a given regime or scenario."""
    model_config = ConfigDict(frozen=True)

    regime: str
    historical_behavior: list[str]
    average_duration: str
    typical_winners: list[str]
    typical_losers: list[str]
    key_risks: list[str]
    institutional_guidance: str


class TradeLifecycle(BaseModel):
    """Full institutional trade lifecycle for a recommendation."""
    model_config = ConfigDict(frozen=True)

    trade: str
    entry_conditions: list[str]
    scaling_plan: str
    stop_loss: str
    profit_taking: str
    invalidation_conditions: list[str]
    reassessment_triggers: list[str]
    exit_conditions: list[str]


class DecisionScorecard(BaseModel):
    """Department-level institutional scorecard for Mission Control."""
    model_config = ConfigDict(frozen=True)

    macro_score: float
    inflation_score: float
    growth_score: float
    employment_score: float
    liquidity_score: float
    risk_score: float
    overall_score: float
    grade: str


class ExecutiveIntelligence(BaseModel):
    """Executive-ready summary card."""
    model_config = ConfigDict(frozen=True)

    macro_bias: str
    confidence_pct: float
    conviction_pct: float
    primary_driver: str
    secondary_driver: str
    expected_duration: str
    historical_analog: str
    best_trades: list[str]
    primary_risk: str
    decision_grade: str


# ------------------------------------------------------------------
# Primary Output Contracts
# ------------------------------------------------------------------

class InstitutionalDecision(BaseModel):
    """Canonical output of the Institutional Decision Engine (Sprint 16)."""
    model_config = ConfigDict(frozen=True)

    decision_id: UUID = Field(default_factory=uuid4)

    # Core decision
    executive_bias: SignalDirection
    bias_target: str
    confidence: float
    conviction: ConvictionProfile
    portfolio: PortfolioConstruction
    capital: CapitalAllocation
    grade: DecisionGrade
    scorecard: DecisionScorecard
    executive: ExecutiveIntelligence

    # Scenarios & Risks
    scenarios: list[DecisionScenario]
    risks: list[DecisionRisk]

    # Execution & Recommendations
    execution_signal: ExecutionSignal
    recommendations: list[DecisionRecommendation]
    cross_asset: list[CrossAssetRecommendation]
    trade_lifecycle: list[TradeLifecycle]

    # Conflict & Explainability
    conflict_resolution: ConflictResolution
    reasoning_graph: ReasoningGraph
    playbook: MacroPlaybookEntry

    # Context
    supporting_departments: list[str]
    top_opportunities: list[str]
    highest_risks: list[str]
    key_catalysts: list[str]
    invalidation_conditions: list[str]
    expected_holding_period: str

    generated_at: datetime = Field(default_factory=utc_now)


class ExecutiveDashboard(BaseModel):
    """Mission Control dashboard contract — immediate UI rendering."""
    model_config = ConfigDict(frozen=True)

    overall_bias: str
    macro_health_score: float
    confidence_pct: float
    conviction_pct: float
    decision_grade: str
    execution_signal: str
    regime: str
    top_risks: list[str]
    top_opportunities: list[str]
    best_trades: list[str]
    portfolio_tilt: str
    expected_duration: str
    key_catalysts: list[str]
    scorecard: dict[str, float]
    updated_at: datetime = Field(default_factory=utc_now)
