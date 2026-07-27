"""Historical Pattern Intelligence Domain Models."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AnalogCategory(str, Enum):
    """Categorization of a historical analog."""
    PRIMARY = "PRIMARY"
    SUPPORTING = "SUPPORTING"
    CONTRADICTORY = "CONTRADICTORY"


class MacroEnvironment(BaseModel):
    """A complete snapshot of the macroeconomic environment."""
    model_config = ConfigDict(frozen=True)

    inflation_trend: str
    employment_trend: str
    gdp_growth: str
    policy_stance: str
    market_regime: str
    risk_sentiment: str
    yield_structure: str
    dollar_strength: str
    # Flexible container for other specifics
    additional_factors: dict[str, Any] = Field(default_factory=dict)


class HistoricalLesson(BaseModel):
    """Extracted lesson from a historical event."""
    model_config = ConfigDict(frozen=True)

    what_happened: str
    why_it_happened: str
    key_takeaway: str


class InstitutionalPlaybook(BaseModel):
    """How institutions positioned during this historical event."""
    model_config = ConfigDict(frozen=True)

    duration_stance: str
    currency_stance: str
    equity_style: str
    commodity_stance: str
    key_trades: list[str]


class HistoricalEvent(BaseModel):
    """A historical event retrieved from the knowledge store."""
    model_config = ConfigDict(frozen=True)

    event_id: str
    date: datetime
    name: str
    environment: MacroEnvironment
    lesson: HistoricalLesson
    playbook: InstitutionalPlaybook
    asset_reactions: dict[str, float]  # asset_id -> percentage change (e.g. 1M impact)
    metadata: dict[str, Any] = Field(default_factory=dict)


class Divergence(BaseModel):
    """Explicit differences between current environment and a historical analog."""
    model_config = ConfigDict(frozen=True)

    factor: str
    current_value: str
    historical_value: str
    impact_on_confidence: str


class HistoricalAnalog(BaseModel):
    """A matched historical analog."""
    model_config = ConfigDict(frozen=True)

    event: HistoricalEvent
    category: AnalogCategory
    similarity_score: float  # 0.0 to 1.0
    match_quality: float     # 0.0 to 1.0, independent of outcome consistency
    divergences: list[Divergence]


class OutcomeConfidence(BaseModel):
    """Confidence in the historical outcome repeating."""
    model_config = ConfigDict(frozen=True)

    overall_confidence: float  # 0.0 to 1.0
    match_quality_score: float
    outcome_consistency_score: float
    sample_size: int
    rationale: str


class TimelineSummary(BaseModel):
    """Chronological narrative explaining similarities and differences."""
    model_config = ConfigDict(frozen=True)
    
    narrative: str
    events_in_order: list[str]


class HistoricalIntelligenceReport(BaseModel):
    """The final enriched output of the Historical Pattern Engine."""
    model_config = ConfigDict(frozen=True)

    primary_analog: HistoricalAnalog | None
    supporting_analogs: list[HistoricalAnalog]
    contradictory_analogs: list[HistoricalAnalog]
    
    outcome_confidence: OutcomeConfidence
    timeline: TimelineSummary
    
    # Statistical aggregates (e.g., avg USD reaction across analogs)
    average_asset_reactions: dict[str, float]
    win_rates: dict[str, float]
