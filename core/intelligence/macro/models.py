"""Domain models for the Macro Intelligence Engine."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from core.intelligence.analysis.result import (
    AnalysisRisk,
    AnalysisSignal,
    SignalDirection,
)
from core.intelligence.domain_engine.rules import RuleCondition, ScoringRule


class EconomicTrend(str, Enum):
    """Directional trend of an economic aggregate."""

    ACCELERATING = "ACCELERATING"
    STABLE = "STABLE"
    DECELERATING = "DECELERATING"
    CONTRACTING = "CONTRACTING"
    MIXED = "MIXED"


class CentralBankBias(str, Enum):
    """Implied bias for central bank policy based on macro data."""

    VERY_HAWKISH = "VERY_HAWKISH"
    HAWKISH = "HAWKISH"
    NEUTRAL = "NEUTRAL"
    DOVISH = "DOVISH"
    VERY_DOVISH = "VERY_DOVISH"


class MacroConfig(BaseModel):
    """Configuration and thresholds for deterministic macro scoring.
    
    These values dictate the boundaries for when an indicator is considered
    positive, negative, or neutral. Used to generate dynamic ScoringRules.
    """

    model_config = ConfigDict(frozen=True)

    # Inflation thresholds
    inflation_target: float = 2.0
    high_inflation_threshold: float = 4.0
    
    # Employment thresholds
    nfp_strong_threshold: float = 200.0  # k
    nfp_weak_threshold: float = 100.0    # k
    unemployment_neutral_rate: float = 4.0
    
    # Growth (GDP) thresholds
    gdp_strong_growth: float = 3.0       # Annualized %
    gdp_weak_growth: float = 1.0         # Annualized %
    
    # Business Activity (PMI)
    pmi_expansion_threshold: float = 50.0
    pmi_strong_expansion: float = 55.0
    pmi_severe_contraction: float = 45.0
    
    # General scoring boundaries
    max_department_score: int = 100
    min_department_score: int = -100

    def generate_rules(self) -> list[ScoringRule]:
        """Generate the standard suite of macro scoring rules based on config."""
        return [
            ScoringRule(
                indicator="CPI",
                condition=RuleCondition.GREATER_THAN,
                threshold=self.high_inflation_threshold,
                score=25,
                reason="Severe inflation pressure well above target.",
            ),
            ScoringRule(
                indicator="CPI",
                condition=RuleCondition.GREATER_THAN,
                threshold=self.inflation_target,
                score=10,
                reason="Inflation tracking above central bank target.",
            ),
            ScoringRule(
                indicator="NFP",
                condition=RuleCondition.GREATER_THAN,
                threshold=self.nfp_strong_threshold,
                score=15,
                reason="Exceptionally strong job creation.",
            ),
            ScoringRule(
                indicator="NFP",
                condition=RuleCondition.LESS_THAN,
                threshold=self.nfp_weak_threshold,
                score=-15,
                reason="Weak job creation indicating labor market cooling.",
            ),
            ScoringRule(
                indicator="GDP",
                condition=RuleCondition.GREATER_THAN,
                threshold=self.gdp_strong_growth,
                score=20,
                reason="Strong economic expansion.",
            ),
            ScoringRule(
                indicator="GDP",
                condition=RuleCondition.LESS_THAN,
                threshold=0.0,
                score=-30,
                reason="Economic contraction (recessionary signal).",
            ),
            ScoringRule(
                indicator="PMI_MANUFACTURING",
                condition=RuleCondition.GREATER_THAN,
                threshold=self.pmi_expansion_threshold,
                score=10,
                reason="Manufacturing sector expanding.",
            ),
            ScoringRule(
                indicator="PMI_MANUFACTURING",
                condition=RuleCondition.LESS_THAN,
                threshold=self.pmi_expansion_threshold,
                score=-10,
                reason="Manufacturing sector contracting.",
            ),
        ]


class MacroScenario(BaseModel):
    """A specific scenario analysis (Base, Bull, Bear)."""

    model_config = ConfigDict(frozen=True)

    name: str = Field(..., description="e.g. 'Base Case', 'Bull Case'")
    probability_pct: int = Field(..., ge=0, le=100)
    description: str
    expected_outcome: str


class MacroDecision(BaseModel):
    """Aggregate decision produced by the Macro Synthesis Engine.
    
    This captures the institutional view on the entire macro economy,
    derived deterministically from the specialist departments.
    """

    model_config = ConfigDict(frozen=True)

    decision_id: UUID = Field(default_factory=uuid4)
    produced_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Core Scores (Range: -100 to +100)
    growth_score: int = Field(default=0, description="Overall economic growth strength")
    inflation_score: int = Field(default=0, description="Inflation pressure (+ is inflationary)")
    employment_score: int = Field(default=0, description="Labour market strength")
    demand_score: int = Field(default=0, description="Consumer demand strength")
    business_score: int = Field(default=0, description="Business activity & production")
    trade_score: int = Field(default=0, description="External trade health")
    
    # Aggregate Derived View
    overall_economic_health: int = Field(
        default=0, description="Aggregate health score (-100 to +100)"
    )
    economic_outlook: EconomicTrend = Field(default=EconomicTrend.MIXED)
    expected_central_bank_bias: CentralBankBias = Field(default=CentralBankBias.NEUTRAL)
    
    # Final bias and confidence
    market_bias: SignalDirection = Field(default=SignalDirection.NEUTRAL)
    confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    
    # Qualitative / Explainability
    executive_summary: str = Field(default="")
    
    # Scenario Analysis
    scenarios: list[MacroScenario] = Field(default_factory=list)
