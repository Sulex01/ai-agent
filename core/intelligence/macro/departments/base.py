"""Reusable Economic Indicator Framework.

Standardises the lifecycle of evaluating an economic indicator (e.g. CPI, NFP)
for all macro departments.
"""

from __future__ import annotations

import abc
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from core.domain.asset_classes import Commodity
from core.domain.currencies import Currency
from core.domain.economic_indicators import EconomicIndicator
from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.result import (
    AnalysisRisk,
    AnalysisSignal,
    DepartmentDecision,
    ReasoningTrace,
    SignalDirection,
    TimeHorizons,
)
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.historical.engine import HistoricalPatternEngine
from core.intelligence.historical.models import MacroEnvironment
from core.intelligence.historical.pattern_store import MockHistoricalKnowledgeStore


class SurpriseDirection(str, Enum):
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"
    NEUTRAL = "NEUTRAL"
    INLINE = "INLINE"


class TrendDirection(str, Enum):
    ACCELERATING = "ACCELERATING"
    DECELERATING = "DECELERATING"
    STABLE = "STABLE"
    REVERSING_UP = "REVERSING_UP"
    REVERSING_DOWN = "REVERSING_DOWN"


class SurpriseAnalysis(BaseModel):
    """Result of comparing actual vs forecast/previous."""
    model_config = ConfigDict(frozen=True)
    
    direction: SurpriseDirection
    magnitude_pct: float
    description: str


class HistoricalContext(BaseModel):
    """Result of analyzing the indicator against historical data."""
    model_config = ConfigDict(frozen=True)
    
    trend: TrendDirection
    consecutive_moves: int
    is_multi_month_high: bool
    is_multi_month_low: bool
    description: str


class AssetImpact(BaseModel):
    """Derived impact on a specific asset class."""
    model_config = ConfigDict(frozen=True)
    
    asset_id: str  # e.g., 'USD', 'GOLD', 'US10Y'
    bias: SignalDirection
    reasoning: str


class BaseEconomicDepartment(BaseAnalysisDepartment):
    """Abstract framework for economic indicator departments (Inflation, Employment, etc.).
    
    Subclasses implement specific lifecycle hooks for their domain.
    """

    def __init__(self) -> None:
        # In a real system, the store would be injected.
        self._historical_engine = HistoricalPatternEngine(MockHistoricalKnowledgeStore())

    @property
    @abc.abstractmethod
    def primary_indicator(self) -> EconomicIndicator:
        """The primary economic indicator this department analyzes."""

    # ------------------------------------------------------------------
    # Lifecycle Hooks
    # ------------------------------------------------------------------

    @abc.abstractmethod
    def ingest_indicators(self, context: IntelligenceContext) -> dict[str, Any]:
        """Extract relevant data (Actuals, Forecasts, Previous) from context."""

    @abc.abstractmethod
    def analyze_surprise(self, data: dict[str, Any]) -> SurpriseAnalysis:
        """Determine positive/negative surprises vs expectations."""

    @abc.abstractmethod
    def analyze_historical_context(self, data: dict[str, Any]) -> HistoricalContext:
        """Determine trend, rolling averages, and momentum."""

    @abc.abstractmethod
    def evaluate_economic_impact(
        self, data: dict[str, Any], surprise: SurpriseAnalysis, history: HistoricalContext
    ) -> tuple[SignalDirection, str]:
        """Determine the broad economic interpretation (e.g. Hawkish/Bullish)."""

    @abc.abstractmethod
    def calculate_confidence(self, data: dict[str, Any]) -> float:
        """Calculate confidence using Evidence Quality, Agreement, Reliability, Completeness."""

    @abc.abstractmethod
    def derive_asset_impacts(
        self,
        bias: SignalDirection,
        data: dict[str, Any],
        surprise: SurpriseAnalysis,
    ) -> list[AssetImpact]:
        """Map the economic bias to specific assets (Currencies, Bonds, Equities)."""

    @abc.abstractmethod
    def identify_risks(self, data: dict[str, Any]) -> list[AnalysisRisk]:
        """Identify upside/downside tail risks and policy mistakes."""

    @abc.abstractmethod
    def generate_scenarios(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        """Generate Base, Bull, and Bear scenarios for metadata storage."""

    @abc.abstractmethod
    def get_time_horizons(self) -> TimeHorizons:
        """Return categorized impacts across time horizons."""

    # ------------------------------------------------------------------
    # Core Orchestration
    # ------------------------------------------------------------------

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        """Execute the standardized economic indicator lifecycle."""
        # 1. Ingestion
        data = self.ingest_indicators(context)
        
        # 2. Sub-Analyzers
        surprise = self.analyze_surprise(data)
        history = self.analyze_historical_context(data)
        
        # 3. Historical Pattern Engine
        # Construct MacroEnvironment based on history and proxy data
        env = MacroEnvironment(
            inflation_trend=history.trend.value,
            employment_trend="STRONG",  # Proxies for the framework integration
            gdp_growth="SLOWING",
            policy_stance="HAWKISH",
            market_regime="BEAR_MARKET",
            risk_sentiment="RISK_OFF",
            yield_structure="BEAR_FLATTENING",
            dollar_strength="STRONG"
        )
        historical_report = await self._historical_engine.analyze(env)
        
        # 4. Interpretation
        bias, reasoning = self.evaluate_economic_impact(data, surprise, history)
        confidence = self.calculate_confidence(data)
        
        # 4. Impact Mapping
        impacts = self.derive_asset_impacts(bias, data, surprise)
        risks = self.identify_risks(data)
        scenarios = self.generate_scenarios(data)
        horizons = self.get_time_horizons()

        # 5. Assembly
        reasoning_chain = [
            f"{self.primary_indicator.value} released at {data.get('actual', 'N/A')}",
            f"Surprise: {surprise.direction.value} ({surprise.description})",
            f"Trend: {history.trend.value} ({history.description})",
            f"Primary Analog: {historical_report.primary_analog.event.name if historical_report.primary_analog else 'None'}",
            reasoning
        ]
        
        affected_assets = [i.asset_id for i in impacts]
        signals = [
            AnalysisSignal(
                department_id=self.department_id,
                direction=i.bias,
                asset_or_pair=i.asset_id,
                strength=0.8,
                conviction=confidence,
                rationale=i.reasoning,
            ) for i in impacts
        ]

        trace = ReasoningTrace(
            evidence_used=[f"Parsed {self.primary_indicator.value} data from context."],
            rules_applied=[
                "Evaluated surprise vs consensus",
                "Evaluated historical trend",
                "Mapped economic interpretation to ontological assets"
            ],
            ontology_relationships=[f"{self.primary_indicator.value} impacts {', '.join(affected_assets)}"],
            department_findings=reasoning_chain,
            decision_step="BaseEconomicDepartment.analyze",
            confidence_calculation="Weighted sum of Evidence, Agreement, Reliability, Completeness",
        )

        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="USD",  # Default base target, specific targets in signals
            confidence=confidence,
            priority=85,
            narrative=reasoning,
            signals=signals,
            risks=risks,
            reasoning_chain=reasoning_chain,
            affected_assets=affected_assets,
            time_horizons=horizons,
            reasoning_trace=trace,
            metadata={
                "scenarios": scenarios,
                "historical_intelligence": historical_report
            }
        )
