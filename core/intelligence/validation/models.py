"""Domain models for the Market Validation Framework (Sprint 17)."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field

from core.intelligence.analysis.result import SignalDirection


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------
# Core Validation Models
# ------------------------------------------------------------------

class PredictionRecord(BaseModel):
    """Captures a snapshot of a decision exactly when it was made."""
    model_config = ConfigDict(frozen=True)

    prediction_id: str
    timestamp: datetime = Field(default_factory=utc_now)
    version: int
    bias: SignalDirection
    target_asset: str
    confidence: float
    conviction: float
    regime: str
    expectation_state: str
    execution_signal: str
    time_horizon: str
    expected_move: str
    reasoning_summary: str
    historical_analog: str


class PredictionVersionHistory(BaseModel):
    """Tracks the evolution of a prediction over time."""
    model_config = ConfigDict(frozen=True)

    prediction_id: str
    original_prediction: PredictionRecord
    revisions: list[PredictionRecord] = Field(default_factory=list)
    reason_for_changes: list[str] = Field(default_factory=list)


class MarketOutcome(BaseModel):
    """The truth dataset representing actual market realities."""
    model_config = ConfigDict(frozen=True)

    outcome_id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(default_factory=utc_now)
    target_asset: str
    actual_direction: SignalDirection
    actual_magnitude_pct: float
    time_to_realize_days: float
    duration_of_move_days: float
    macro_data_releases: dict[str, float] = Field(default_factory=dict)


class DirectionalAccuracy(BaseModel):
    """Scores accuracy for a single prediction vs outcome."""
    model_config = ConfigDict(frozen=True)

    prediction_id: str
    is_correct: bool
    magnitude_score: float  # 0-100
    timing_score: float     # 0-100
    persistence_score: float # 0-100
    overall_score: float    # 0-100
    explanation: str


class DecisionAttribution(BaseModel):
    """Decomposes WHY a decision was correct or incorrect."""
    model_config = ConfigDict(frozen=True)

    prediction_id: str
    is_correct: bool
    department_contributions: dict[str, float]  # e.g. {"macro_inflation": 42.0, "macro_central_bank": 28.0}
    historical_match_contribution: float
    primary_driver: str


class PerformanceMetrics(BaseModel):
    """Standard quantitative portfolio statistics for a strategy or department."""
    model_config = ConfigDict(frozen=True)

    total_return_pct: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown_pct: float
    expectancy: float
    win_rate_pct: float
    profit_factor: float
    average_r: float
    average_hold_time_days: float
    average_mae_pct: float  # Maximum Adverse Excursion
    average_mfe_pct: float  # Maximum Favorable Excursion


class ConfidenceCalibration(BaseModel):
    """Compares predicted confidence against actual hit rate."""
    model_config = ConfigDict(frozen=True)

    entity_name: str  # "Overall" or a department id
    stated_confidence_avg: float
    actual_hit_rate: float
    calibration_error: float
    status: str       # "Excellent", "Overconfident", "Underconfident"


class BiasMetrics(BaseModel):
    """Tracks systematic over/under-estimation."""
    model_config = ConfigDict(frozen=True)

    entity_name: str
    bullish_bias_pct: float     # Frequency of bullish calls
    bearish_bias_pct: float
    systematic_mistake: str | None


class DepartmentPerformance(BaseModel):
    """Tracks performance of a specific research desk."""
    model_config = ConfigDict(frozen=True)

    department_id: str
    accuracy_pct: float
    calibration: ConfidenceCalibration
    bias: BiasMetrics


class RegimePerformance(BaseModel):
    """Tracks accuracy within specific macro regimes."""
    model_config = ConfigDict(frozen=True)

    regime: str
    accuracy_pct: float
    sample_size: int
    weakness_identified: str | None


class RecommendationPerformance(BaseModel):
    """Tracks performance of specific directional trades."""
    model_config = ConfigDict(frozen=True)

    recommendation_category: str  # e.g. "Long USD"
    accuracy_pct: float
    sample_size: int
    performance: PerformanceMetrics


class DriftMetrics(BaseModel):
    """Tracks performance decay or improvement over time."""
    model_config = ConfigDict(frozen=True)

    window_30d_accuracy: float
    window_90d_accuracy: float
    window_180d_accuracy: float
    window_365d_accuracy: float
    all_time_accuracy: float
    trend: str  # "Improving", "Deteriorating", "Stable"


class InstitutionalScorecard(BaseModel):
    """Executive grading card for the entire system."""
    model_config = ConfigDict(frozen=True)

    overall_grade: str
    accuracy_pct: float
    confidence_calibration_pct: float
    macro_score_pct: float
    historical_matching_pct: float
    regime_classification_pct: float
    expectations_pct: float
    decision_quality_pct: float
    execution_timing_pct: float


# ------------------------------------------------------------------
# Report Models
# ------------------------------------------------------------------

class ValidationReport(BaseModel):
    """Full comprehensive validation framework output."""
    model_config = ConfigDict(frozen=True)

    report_id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(default_factory=utc_now)
    
    scorecard: InstitutionalScorecard
    overall_performance: PerformanceMetrics
    overall_calibration: ConfidenceCalibration
    drift: DriftMetrics
    
    department_rankings: list[DepartmentPerformance]
    regime_performance: list[RegimePerformance]
    strategy_performance: list[RecommendationPerformance]
    
    top_winning_calls: list[str]
    worst_calls: list[str]
    recurring_mistakes: list[str]
