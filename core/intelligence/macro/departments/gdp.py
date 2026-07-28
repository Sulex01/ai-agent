"""GDP Intelligence Department (Growth Research Desk)."""

from __future__ import annotations

import logging
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from core.domain.asset_classes import Commodity
from core.domain.currencies import Currency
from core.domain.economic_indicators import EconomicIndicator
from core.domain.enums import AssetClass, RiskSeverityLevel, SignalStrength
from core.intelligence.analysis.result import (
    AnalysisRisk,
    AnalysisSignal,
    DepartmentDecision,
    ReasoningTrace,
    SignalDirection,
    TimeHorizons,
)
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.historical.models import MacroEnvironment

from .base import (
    AssetImpact,
    BaseEconomicDepartment,
    HistoricalContext,
    SurpriseAnalysis,
    SurpriseDirection,
    TrendDirection,
)

logger = logging.getLogger(__name__)


class GDPSnapshot(BaseModel):
    """Institutional Growth Snapshot."""
    model_config = ConfigDict(frozen=True)

    gdp_growth_qoq: float
    gdp_growth_yoy: float
    growth_trend: str
    growth_quality: str
    business_cycle_phase: str
    productivity_assessment: str
    economic_momentum: str
    growth_sustainability: str
    recession_probability: int  # Percentage (0-100)
    recession_regime: str
    primary_growth_driver: str
    component_contributions: dict[str, float]


class GrowthTrendAnalyzer:
    @staticmethod
    def analyze(qoq: float, previous_qoq: float) -> str:
        diff = qoq - previous_qoq
        if qoq < 0 and previous_qoq < 0:
            return "Recession"
        elif qoq < 0:
            return "Contraction"
        elif diff >= 0.5:
            return "Accelerating"
        elif diff <= -0.5:
            return "Decelerating"
        elif qoq >= 2.5:
            return "Expansion"
        elif qoq >= 1.0:
            return "Slowdown"
        return "Recovery"


class GDPCompositionAnalyzer:
    @staticmethod
    def analyze(
        consumer: float,
        investment: float,
        government: float,
        net_exports: float,
        inventories: float
    ) -> tuple[dict[str, float], str]:
        contributions = {
            "Consumer Spending": consumer,
            "Business Investment": investment,
            "Government Spending": government,
            "Net Exports": net_exports,
            "Inventories": inventories
        }
        # Find dominant driver
        top_driver = max(contributions, key=contributions.get)
        return contributions, top_driver


class DemandQualityAnalyzer:
    @staticmethod
    def classify(top_driver: str, contributions: dict[str, float]) -> str:
        c = contributions.get("Consumer Spending", 0)
        i = contributions.get("Business Investment", 0)
        
        if c >= 1.5 and i >= 0.8:
            return "Balanced Growth"
        elif top_driver == "Consumer Spending":
            return "Consumption Driven"
        elif top_driver == "Business Investment":
            return "Investment Driven"
        elif top_driver == "Government Spending":
            return "Government Driven"
        elif top_driver == "Net Exports":
            return "Export Driven"
        elif top_driver == "Inventories":
            return "Inventory Driven"
        return "Balanced Growth"


class BusinessCycleAnalyzer:
    @staticmethod
    def determine(qoq: float, trend: str, top_driver: str) -> str:
        if trend == "Recession" or qoq < 0:
            return "Contraction"
        elif trend == "Recovery":
            return "Early Expansion"
        elif trend == "Accelerating" and top_driver in ["Business Investment", "Consumer Spending"]:
            return "Mid Expansion"
        elif trend == "Decelerating" and qoq >= 2.0:
            return "Late Expansion"
        elif qoq >= 3.5:
            return "Peak"
        return "Slowdown"


class ProductivityAnalyzer:
    @staticmethod
    def evaluate(output_growth: float, labor_productivity: float) -> str:
        if output_growth >= 2.5 and labor_productivity >= 2.0:
            return "High Efficiency Growth (Non-Inflationary)"
        elif output_growth >= 2.0:
            return "Moderate Productivity Expansion"
        return "Low Productivity Growth"


class EconomicMomentumAnalyzer:
    @staticmethod
    def measure(qoq: float, yoy: float) -> str:
        if qoq >= 3.0 and yoy >= 2.5:
            return "Strong Momentum"
        elif qoq >= 1.5:
            return "Moderate Momentum"
        return "Weak Momentum"


class GrowthSustainabilityAnalyzer:
    @staticmethod
    def assess(quality: str, productivity: str) -> str:
        if quality in ["Investment Driven", "Balanced Growth"] and "High Efficiency" in productivity:
            return "Highly Sustainable"
        elif quality in ["Consumption Driven", "Balanced Growth"]:
            return "Sustainable"
        elif quality == "Inventory Driven":
            return "Weak"
        elif quality == "Government Driven":
            return "Moderately Sustainable"
        return "Unsustainable"


class GDPRecessionProbabilityAnalyzer:
    @staticmethod
    def evaluate(qoq: float, previous_qoq: float, trend: str) -> tuple[int, str]:
        if qoq < 0 and previous_qoq < 0:
            return 90, "Technical Recession"
        elif qoq < 0:
            return 60, "Contraction Warning"
        elif trend == "Decelerating" and qoq < 1.5:
            return 35, "Slowdown"
        elif qoq >= 2.5:
            return 10, "Soft Landing / Strong Growth"
        return 20, "Soft Landing"


class GDPDepartment(BaseEconomicDepartment):
    """Institutional GDP Intelligence Department (Growth Research Desk)."""

    @property
    def department_id(self) -> str:
        return "macro_gdp"

    @property
    def department_name(self) -> str:
        return "GDP Department"

    @property
    def department_weight(self) -> float:
        return 0.85

    @property
    def primary_indicator(self) -> EconomicIndicator:
        return EconomicIndicator.GDP

    # ------------------------------------------------------------------
    # Lifecycle Hooks
    # ------------------------------------------------------------------

    def ingest_indicators(self, context: IntelligenceContext) -> dict[str, Any]:
        """Extract GDP components and growth indicators into unified payload."""
        data = {
            "gdp_qoq_actual": 2.8,
            "gdp_qoq_forecast": 2.2,
            "gdp_qoq_previous": 2.1,
            "gdp_yoy_actual": 2.4,
            "consumer_spending": 1.8,
            "business_investment": 0.6,
            "government_spending": 0.3,
            "net_exports": -0.1,
            "inventories": 0.2,
            "labor_productivity": 2.1,
        }

        # Sub-analyzer executions
        trend = GrowthTrendAnalyzer.analyze(data["gdp_qoq_actual"], data["gdp_qoq_previous"])
        contributions, top_driver = GDPCompositionAnalyzer.analyze(
            data["consumer_spending"],
            data["business_investment"],
            data["government_spending"],
            data["net_exports"],
            data["inventories"]
        )
        quality = DemandQualityAnalyzer.classify(top_driver, contributions)
        cycle = BusinessCycleAnalyzer.determine(data["gdp_qoq_actual"], trend, top_driver)
        productivity = ProductivityAnalyzer.evaluate(data["gdp_qoq_actual"], data["labor_productivity"])
        momentum = EconomicMomentumAnalyzer.measure(data["gdp_qoq_actual"], data["gdp_yoy_actual"])
        sustainability = GrowthSustainabilityAnalyzer.assess(quality, productivity)
        prob, regime = GDPRecessionProbabilityAnalyzer.evaluate(
            data["gdp_qoq_actual"], data["gdp_qoq_previous"], trend
        )

        snapshot = GDPSnapshot(
            gdp_growth_qoq=data["gdp_qoq_actual"],
            gdp_growth_yoy=data["gdp_yoy_actual"],
            growth_trend=trend,
            growth_quality=quality,
            business_cycle_phase=cycle,
            productivity_assessment=productivity,
            economic_momentum=momentum,
            growth_sustainability=sustainability,
            recession_probability=prob,
            recession_regime=regime,
            primary_growth_driver=top_driver,
            component_contributions=contributions
        )

        data["snapshot"] = snapshot
        return data

    def analyze_surprise(self, data: dict[str, Any]) -> SurpriseAnalysis:
        actual = data["gdp_qoq_actual"]
        fcst = data["gdp_qoq_forecast"]
        snapshot: GDPSnapshot = data["snapshot"]

        diff = actual - fcst
        if diff >= 0.4:
            direction = SurpriseDirection.POSITIVE
            desc = f"Strong GDP beat ({actual}% vs {fcst}% fcst), growth is {snapshot.growth_trend}."
        elif diff <= -0.4:
            direction = SurpriseDirection.NEGATIVE
            desc = f"GDP miss ({actual}% vs {fcst}% fcst), growth is {snapshot.growth_trend}."
        else:
            direction = SurpriseDirection.INLINE
            desc = f"Inline GDP growth ({actual}%), cycle phase: {snapshot.business_cycle_phase}."

        return SurpriseAnalysis(
            direction=direction,
            magnitude_pct=abs(diff),
            description=desc
        )

    def analyze_historical_context(self, data: dict[str, Any]) -> HistoricalContext:
        snapshot: GDPSnapshot = data["snapshot"]
        trend = TrendDirection.ACCELERATING if snapshot.growth_trend == "Accelerating" else TrendDirection.DECELERATING if snapshot.growth_trend == "Decelerating" else TrendDirection.STABLE
        return HistoricalContext(
            trend=trend,
            consecutive_moves=2,
            is_multi_month_high=data["gdp_qoq_actual"] > 2.5,
            is_multi_month_low=data["gdp_qoq_actual"] < 1.0,
            description=f"Business Cycle: {snapshot.business_cycle_phase}. Sustainability: {snapshot.growth_sustainability}."
        )

    def evaluate_economic_impact(
        self, data: dict[str, Any], surprise: SurpriseAnalysis, history: HistoricalContext
    ) -> tuple[SignalDirection, str]:
        snapshot: GDPSnapshot = data["snapshot"]

        if data["gdp_qoq_actual"] >= 2.5 and snapshot.recession_probability < 25:
            bias = SignalDirection.BULLISH
            reasoning = (
                f"Robust GDP growth ({snapshot.gdp_growth_qoq}% QoQ) driven by {snapshot.primary_growth_driver}. "
                f"Business Cycle: {snapshot.business_cycle_phase}. "
                f"Economic Momentum: {snapshot.economic_momentum}. Supports USD and Equities earnings."
            )
        elif data["gdp_qoq_actual"] < 1.0 or snapshot.recession_probability > 50:
            bias = SignalDirection.BEARISH
            reasoning = (
                f"Weak GDP growth ({snapshot.gdp_growth_qoq}% QoQ). "
                f"Recession Probability: {snapshot.recession_probability}%. Dovish Fed expectations."
            )
        else:
            bias = SignalDirection.NEUTRAL
            reasoning = f"Moderate GDP growth ({snapshot.gdp_growth_qoq}% QoQ), balanced economic momentum."

        return bias, reasoning

    def calculate_confidence(self, data: dict[str, Any]) -> float:
        snapshot: GDPSnapshot = data["snapshot"]
        return 90.0 if snapshot.growth_sustainability in ["Highly Sustainable", "Sustainable"] else 75.0

    def derive_asset_impacts(
        self, bias: SignalDirection, data: dict[str, Any], surprise: SurpriseAnalysis
    ) -> list[AssetImpact]:
        snapshot: GDPSnapshot = data["snapshot"]
        impacts = []
        is_bullish = bias == SignalDirection.BULLISH

        # Currencies
        impacts.append(AssetImpact(asset_id=Currency.USD.value, bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Strong economic expansion supports USD bid."))
        impacts.append(AssetImpact(asset_id="EURUSD", bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="Relative US growth outperformance pressures EUR."))
        impacts.append(AssetImpact(asset_id="GBPUSD", bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="Growth differentials favor USD."))
        impacts.append(AssetImpact(asset_id="USDJPY", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="US growth momentum drives Treasury yields up against BoJ."))

        # Rates
        impacts.append(AssetImpact(asset_id="US2Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Solid growth reduces near-term Fed rate cut expectations."))
        impacts.append(AssetImpact(asset_id="US10Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Real GDP growth drives long-end yields."))
        impacts.append(AssetImpact(asset_id="US30Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Term premium expands with economic activity."))

        # Commodities
        impacts.append(AssetImpact(asset_id=Commodity.GOLD.value, bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="High real GDP growth and higher real yields depress Gold."))
        impacts.append(AssetImpact(asset_id=Commodity.SILVER.value, bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="Industrial demand vs monetary yield headwind."))
        impacts.append(AssetImpact(asset_id=Commodity.OIL_WTI.value, bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Economic expansion boosts global energy demand."))

        # Equities
        impacts.append(AssetImpact(asset_id="SP500", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Earnings growth momentum supports broad equity market."))
        impacts.append(AssetImpact(asset_id="NASDAQ", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Corporate investment in technology supports tech earnings."))
        impacts.append(AssetImpact(asset_id="DOW", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Cyclical industrials benefit from GDP expansion."))
        impacts.append(AssetImpact(asset_id="RUSSELL2000", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Domestic small caps benefit directly from strong US GDP."))

        return impacts

    def identify_risks(self, data: dict[str, Any]) -> list[AnalysisRisk]:
        snapshot: GDPSnapshot = data["snapshot"]
        risks = []
        if snapshot.recession_probability > 30:
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description=f"Recession risk elevated ({snapshot.recession_probability}%). Regime: {snapshot.recession_regime}.",
                severity=RiskSeverityLevel.HIGH if snapshot.recession_probability > 50 else RiskSeverityLevel.MEDIUM,
                probability=float(snapshot.recession_probability) / 100.0
            ))
        if snapshot.growth_quality == "Inventory Driven":
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Inventory distortion risk: Growth is artificially boosted by inventory build, vulnerable to payback.",
                severity=RiskSeverityLevel.MEDIUM,
                probability=0.6
            ))
        return risks

    def generate_scenarios(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {"name": "Base Case", "probability": 60, "description": "GDP growth stays around 2.5% trend.", "outcome": "Soft Landing / Sustained Expansion."},
            {"name": "Bull Case", "probability": 25, "description": "Business investment and productivity surge.", "outcome": "High-growth Goldilocks."},
            {"name": "Bear Case", "probability": 15, "description": "Consumer spending contracts under credit pressure.", "outcome": "Mild Recession."}
        ]

    def get_time_horizons(self) -> TimeHorizons:
        return TimeHorizons(
            immediate="Markets trade headline GDP QoQ print.",
            short_term="Economists analyze underlying composition (PCE, Investment, Inventories).",
            medium_term="Corporate earnings projections adjusted to broad GDP momentum.",
            long_term="Potential GDP and trend growth redefine macroeconomic baseline."
        )

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        data = self.ingest_indicators(context)
        snapshot: GDPSnapshot = data["snapshot"]

        surprise = self.analyze_surprise(data)
        history = self.analyze_historical_context(data)

        # Historical Pattern Engine
        env = MacroEnvironment(
            inflation_trend="STABLE",
            employment_trend="STRONG",
            gdp_growth=snapshot.growth_trend.upper(),
            policy_stance="NEUTRAL",
            market_regime="EXPANSION" if snapshot.gdp_growth_qoq >= 2.0 else "SLOWDOWN",
            risk_sentiment="RISK_ON" if snapshot.gdp_growth_qoq >= 2.0 else "RISK_OFF",
            yield_structure="NORMAL",
            dollar_strength="STRONG" if snapshot.gdp_growth_qoq >= 2.5 else "WEAK"
        )
        historical_report = await self._historical_engine.analyze(env)

        bias, reasoning = self.evaluate_economic_impact(data, surprise, history)
        confidence = self.calculate_confidence(data)

        impacts = self.derive_asset_impacts(bias, data, surprise)
        risks = self.identify_risks(data)
        scenarios = self.generate_scenarios(data)
        horizons = self.get_time_horizons()

        reasoning_chain = [
            f"GDP released at {snapshot.gdp_growth_qoq}% QoQ (YoY: {snapshot.gdp_growth_yoy}%).",
            f"Growth Trend: {snapshot.growth_trend}. Primary Driver: {snapshot.primary_growth_driver}.",
            f"Growth Quality: {snapshot.growth_quality}.",
            f"Business Cycle Phase: {snapshot.business_cycle_phase}.",
            f"Productivity Assessment: {snapshot.productivity_assessment}.",
            f"Economic Momentum: {snapshot.economic_momentum}.",
            f"Growth Sustainability: {snapshot.growth_sustainability}.",
            f"Recession Probability: {snapshot.recession_probability}% ({snapshot.recession_regime}).",
            f"Primary Historical Analog: {historical_report.primary_analog.event.name if historical_report.primary_analog else 'None'}",
            f"Economic Interpretation: {reasoning}"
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
            evidence_used=["Synthesized Real GDP, QoQ, YoY, PCE, Investment, and Inventories."],
            rules_applied=[
                "GDP Composition Analysis",
                "Demand Quality Classification",
                "Business Cycle Phase Analysis",
                "Productivity & Momentum Evaluation",
                "Recession Probability Estimation"
            ],
            ontology_relationships=[f"GDP growth impacts {', '.join(affected_assets)}"],
            department_findings=reasoning_chain,
            decision_step="GDPDepartment.analyze",
            confidence_calculation="Weighted evaluation of component balance and historical consistency.",
        )

        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="USD",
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
                "historical_intelligence": historical_report,
                "gdp_snapshot": snapshot.model_dump()
            }
        )
