"""Inflation specialist department."""

from __future__ import annotations

import logging
from typing import Any

from core.domain.asset_classes import Commodity
from core.domain.currencies import Currency
from core.domain.economic_indicators import EconomicIndicator
from core.domain.enums import AssetClass, RiskSeverityLevel
from core.intelligence.analysis.result import (
    AnalysisRisk,
    SignalDirection,
    TimeHorizons,
)
from core.intelligence.context.models import IntelligenceContext

from .base import (
    AssetImpact,
    BaseEconomicDepartment,
    HistoricalContext,
    SurpriseAnalysis,
    SurpriseDirection,
    TrendDirection,
)

logger = logging.getLogger(__name__)


class InflationDepartment(BaseEconomicDepartment):
    """Institutional-grade Inflation Intelligence Department.
    
    Evaluates CPI, PPI, PCE, and related indicators to determine structural
    inflation trends, policy impact, and cross-asset correlations.
    """

    @property
    def department_id(self) -> str:
        return "macro_inflation"

    @property
    def department_name(self) -> str:
        return "Inflation Department"

    @property
    def department_weight(self) -> float:
        return 0.95

    @property
    def primary_indicator(self) -> EconomicIndicator:
        return EconomicIndicator.CPI

    # ------------------------------------------------------------------
    # Lifecycle Implementations
    # ------------------------------------------------------------------

    def ingest_indicators(self, context: IntelligenceContext) -> dict[str, Any]:
        """Extract inflation indicators (CPI, Core CPI, PPI) from context.
        
        Currently uses deterministic proxies for the framework build.
        """
        # Proxy for actual parsing logic
        return {
            "actual": 3.1,
            "forecast": 2.8,
            "previous": 2.7,
            "core_cpi": 3.8,
            "ppi_actual": 2.2,
            "wage_growth": 4.1,
            "target": 2.0,
        }

    def analyze_surprise(self, data: dict[str, Any]) -> SurpriseAnalysis:
        """Inflation Surprise Analyzer."""
        actual = data["actual"]
        forecast = data["forecast"]
        
        diff = actual - forecast
        if diff >= 0.2:
            direction = SurpriseDirection.POSITIVE
            desc = "Significant upside surprise."
        elif diff <= -0.2:
            direction = SurpriseDirection.NEGATIVE
            desc = "Significant downside surprise."
        else:
            direction = SurpriseDirection.INLINE
            desc = "Inflation printed in-line with consensus."
            
        return SurpriseAnalysis(
            direction=direction,
            magnitude_pct=abs(diff),
            description=desc
        )

    def analyze_historical_context(self, data: dict[str, Any]) -> HistoricalContext:
        """Historical Context Analyzer & Trend Analyzer."""
        actual = data["actual"]
        previous = data["previous"]
        
        if actual > previous:
            trend = TrendDirection.ACCELERATING
            desc = "Inflation trend is accelerating month-over-month."
        elif actual < previous:
            trend = TrendDirection.DECELERATING
            desc = "Disinflationary trend continues."
        else:
            trend = TrendDirection.STABLE
            desc = "Inflation remains sticky and stable."
            
        return HistoricalContext(
            trend=trend,
            consecutive_moves=2,
            is_multi_month_high=True if actual >= 3.0 else False,
            is_multi_month_low=False,
            description=desc,
        )

    def _analyze_pressure(self, data: dict[str, Any]) -> str:
        """Inflation Pressure Analyzer."""
        actual = data["actual"]
        target = data["target"]
        if actual > target + 2.0:
            return "Extreme"
        elif actual > target + 1.0:
            return "High"
        elif actual > target:
            return "Moderate"
        return "Low"

    def _analyze_persistence(self, data: dict[str, Any]) -> str:
        """Inflation Persistence Analyzer."""
        # Heuristic based on Core CPI vs Headline
        if data["core_cpi"] > data["actual"]:
            return "Structural / Persistent"
        return "Temporary / Base Effects"

    def evaluate_economic_impact(
        self, data: dict[str, Any], surprise: SurpriseAnalysis, history: HistoricalContext
    ) -> tuple[SignalDirection, str]:
        """Policy Impact Analyzer & Economic Interpretation."""
        pressure = self._analyze_pressure(data)
        persistence = self._analyze_persistence(data)
        
        if data["actual"] > data["target"] and history.trend == TrendDirection.ACCELERATING:
            bias = SignalDirection.BULLISH  # Bullish for USD / Hawkish
            reasoning = (
                f"Inflation pressure is {pressure} and {persistence}. "
                "With the trend accelerating, central bank policy is forced to remain hawkish, "
                "supporting higher yields and stronger domestic currency."
            )
        elif data["actual"] < data["target"] or history.trend == TrendDirection.DECELERATING:
            bias = SignalDirection.BEARISH
            reasoning = "Disinflation trend supports dovish policy pivot."
        else:
            bias = SignalDirection.NEUTRAL
            reasoning = "Inflation stable. Central bank likely to hold rates."
            
        return bias, reasoning

    def calculate_confidence(self, data: dict[str, Any]) -> float:
        """Weighted Confidence calculation."""
        # 1. Evidence Quality (30%) - High for CPI prints
        evidence = 30.0
        # 2. Indicator Agreement (30%) - CPI and PPI agreement
        agreement = 30.0 if data["actual"] > data["previous"] and data["ppi_actual"] > 2.0 else 15.0
        # 3. Historical Reliability (20%) - Very high for CPI
        reliability = 20.0
        # 4. Data Completeness (20%) - Missing PCE lowers this
        completeness = 15.0 
        
        return evidence + agreement + reliability + completeness

    def derive_asset_impacts(
        self, bias: SignalDirection, data: dict[str, Any], surprise: SurpriseAnalysis
    ) -> list[AssetImpact]:
        """Currency, Bond, Commodity, and Equity Impact Analyzers."""
        impacts = []
        
        # High inflation -> Hawkish policy
        is_hawkish = bias == SignalDirection.BULLISH
        
        # 1. Currency Impact (USD strengthens, EUR/JPY weaken)
        impacts.append(AssetImpact(asset_id=Currency.USD.value, bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Yield advantage drives capital flows to USD."))
        impacts.append(AssetImpact(asset_id="EURUSD", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Divergent rate expectations favor USD over EUR."))
        impacts.append(AssetImpact(asset_id="USDJPY", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Rate differentials widen drastically against BoJ."))
        
        # 2. Bond Impact
        impacts.append(AssetImpact(asset_id="US2Y", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Short end prices in higher terminal rate."))
        impacts.append(AssetImpact(asset_id="US10Y", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Long end rises on structural inflation premia."))
        
        # 3. Commodity Impact
        impacts.append(AssetImpact(asset_id=Commodity.GOLD.value, bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Higher real yields suppress zero-yielding gold."))
        
        # 4. Equity Impact
        impacts.append(AssetImpact(asset_id="SP500", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Higher discount rates pressure equity valuations."))
        
        return impacts

    def identify_risks(self, data: dict[str, Any]) -> list[AnalysisRisk]:
        """Risk Analysis."""
        risks = []
        if data["core_cpi"] > 3.5:
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Core inflation remains sticky, risking a central bank policy mistake (overtightening).",
                severity=RiskSeverityLevel.HIGH,
                probability=0.6
            ))
        return risks

    def generate_scenarios(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        """Scenario Analysis."""
        return [
            {
                "name": "Base Case",
                "probability": 60,
                "description": "Inflation remains sticky around 3%.",
                "outcome": "Fed holds rates higher for longer."
            },
            {
                "name": "Bull Case",
                "probability": 25,
                "description": "Shelter costs drop rapidly, driving CPI to 2%.",
                "outcome": "Fed cuts rates; risk assets rally."
            },
            {
                "name": "Bear Case",
                "probability": 15,
                "description": "Energy shocks drive headline CPI back to 4+%.",
                "outcome": "Fed resumes hikes; severe market sell-off."
            }
        ]

    def get_time_horizons(self) -> TimeHorizons:
        return TimeHorizons(
            immediate="Algos re-price rate hike probabilities instantly.",
            short_term="Yield curve bear-flattens as 2Y spikes.",
            medium_term="USD remains bid as policy divergence solidifies.",
            long_term="Demand destruction brings inflation back to target."
        )
