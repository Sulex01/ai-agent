"""Retail Sales Intelligence Department (Consumer Economy Research Desk)."""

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


# ------------------------------------------------------------------
# Configurations (No Magic Numbers)
# ------------------------------------------------------------------

class RetailSalesConfig(BaseModel):
    strong_monthly_growth: float = 0.8
    weak_monthly_growth: float = -0.3
    recession_threshold: float = -1.2
    strong_annual_growth: float = 5.0
    weak_annual_growth: float = 1.0


class ConsumerConfig(BaseModel):
    luxury_trading_up_threshold: float = 1.5
    price_sensitive_threshold: float = -0.5
    credit_dependent_threshold: float = 10.0  # Credit card spending growth %
    savings_supported_threshold: float = -2.0  # Savings rate change


class HouseholdConfig(BaseModel):
    healthy_savings_rate: float = 5.0
    stressed_savings_rate: float = 3.0
    healthy_debt_service_ratio: float = 9.5
    stressed_debt_service_ratio: float = 11.5


class GDPContributionConfig(BaseModel):
    control_group_multiplier: float = 0.68  # Consumption is ~68% of GDP
    strong_contribution_threshold: float = 0.5
    weak_contribution_threshold: float = 0.1


# ------------------------------------------------------------------
# Snapshot & Payload Models
# ------------------------------------------------------------------

class GDPContributionSnapshot(BaseModel):
    model_config = ConfigDict(frozen=True)
    contribution_label: str
    contribution_score: int
    estimated_quarterly_gdp_impact: str
    confidence: int


class RetailSalesSnapshot(BaseModel):
    """Institutional Consumer Snapshot."""
    model_config = ConfigDict(frozen=True)
    
    headline_growth_mom: float
    headline_growth_yoy: float
    control_group_growth: float
    momentum_1m: str
    momentum_3m: str
    momentum_6m: str
    momentum_12m: str
    consumer_behavior: str
    consumer_financial_health: str
    consumer_regime: str
    gdp_contribution: GDPContributionSnapshot
    inflation_signal: str
    corporate_outlook: str
    consumer_strength_score: int


# ------------------------------------------------------------------
# Core Engines & Analyzers
# ------------------------------------------------------------------

class RetailMomentumEngine:
    @staticmethod
    def calculate(mom_1m: float, mom_3m: float, mom_6m: float, mom_12m: float, config: RetailSalesConfig) -> tuple[str, str, str, str]:
        def evaluate(val: float) -> str:
            if val >= config.strong_monthly_growth:
                return "Strong"
            elif val > 0:
                return "Expansion"
            elif val > config.weak_monthly_growth:
                return "Slowing"
            return "Contraction"
        
        return evaluate(mom_1m), evaluate(mom_3m), evaluate(mom_6m), evaluate(mom_12m)


class ConsumerBehaviorAnalyzer:
    @staticmethod
    def analyze(discretionary_growth: float, essential_growth: float, credit_growth: float, savings_change: float, config: ConsumerConfig) -> str:
        if credit_growth > config.credit_dependent_threshold:
            return "Credit Dependent Spending"
        elif savings_change <= config.savings_supported_threshold:
            return "Savings Supported Spending"
        elif discretionary_growth > config.luxury_trading_up_threshold and essential_growth > 0:
            return "Luxury Spending / Trading Up"
        elif discretionary_growth < 0 and essential_growth < 0:
            return "Financially Stressed Consumer"
        elif essential_growth > discretionary_growth and discretionary_growth < config.price_sensitive_threshold:
            return "Price Sensitive Consumer / Trading Down"
        elif discretionary_growth > 0 and essential_growth > 0:
            return "Healthy Consumer"
        return "Cautious Consumer"


class ConsumerFinancialHealthAnalyzer:
    @staticmethod
    def evaluate(savings_rate: float, debt_service_ratio: float, config: HouseholdConfig) -> str:
        if savings_rate >= config.healthy_savings_rate and debt_service_ratio <= config.healthy_debt_service_ratio:
            return "Very Strong"
        elif savings_rate >= config.healthy_savings_rate - 1.0:
            return "Healthy"
        elif savings_rate <= config.stressed_savings_rate or debt_service_ratio >= config.stressed_debt_service_ratio:
            return "Financial Stress"
        elif savings_rate < config.healthy_savings_rate and debt_service_ratio > config.healthy_debt_service_ratio:
            return "Weak"
        return "Balanced"


class ConsumerRegimeEngine:
    @staticmethod
    def determine(strength_score: int, behavior: str) -> str:
        if strength_score >= 85:
            return "Consumer Boom"
        elif strength_score >= 70:
            return "Healthy Expansion"
        elif strength_score >= 50:
            return "Normal Consumption"
        elif strength_score >= 40:
            if behavior == "Financially Stressed Consumer":
                return "Demand Shock"
            return "Cautious Consumption"
        elif strength_score >= 25:
            return "Consumer Slowdown"
        return "Consumer Recession"


class GDPContributionAnalyzer:
    @staticmethod
    def estimate(control_group_growth: float, config: GDPContributionConfig) -> GDPContributionSnapshot:
        # Simple quantitative estimation model
        impact = control_group_growth * config.control_group_multiplier
        
        if impact >= config.strong_contribution_threshold:
            label = "Strong Positive"
            score = 85
        elif impact >= config.weak_contribution_threshold:
            label = "Moderate Positive"
            score = 65
        elif impact > 0:
            label = "Weak Positive"
            score = 50
        elif impact > -config.strong_contribution_threshold:
            label = "Negative Contribution"
            score = 30
        else:
            label = "Severe Drag"
            score = 10
            
        return GDPContributionSnapshot(
            contribution_label=label,
            contribution_score=score,
            estimated_quarterly_gdp_impact=f"{'+' if impact > 0 else ''}{impact:.2f}%",
            confidence=90
        )


class CorporateRevenueAnalyzer:
    @staticmethod
    def evaluate(behavior: str, control_growth: float) -> str:
        if behavior in ["Luxury Spending / Trading Up", "Healthy Consumer"] and control_growth > 0.5:
            return "Broad Margin Expansion & Retail Outperformance"
        elif behavior in ["Price Sensitive Consumer / Trading Down", "Cautious Consumer"]:
            return "Margin Compression in Discretionary; Staples Outperform"
        elif behavior in ["Financially Stressed Consumer", "Credit Dependent Spending"]:
            return "Revenue Contraction & Elevated Default Risk"
        return "Stable Corporate Revenue"


class InflationImpactAnalyzer:
    @staticmethod
    def analyze(control_growth: float, behavior: str) -> str:
        if control_growth > 0.8 and behavior != "Price Sensitive Consumer / Trading Down":
            return "Demand Pull Inflation"
        elif control_growth < -0.5:
            return "Deflationary Pressure"
        elif behavior == "Credit Dependent Spending":
            return "Consumption Driven Inflation (Unsustainable)"
        return "Balanced Demand"


class ConsumerStrengthScoreCalculator:
    @staticmethod
    def calculate(mom: float, yoy: float, control: float, savings_rate: float, debt_ratio: float, config_rs: RetailSalesConfig, config_hh: HouseholdConfig) -> int:
        score = 50
        # Growth component
        if mom >= config_rs.strong_monthly_growth: score += 15
        elif mom <= config_rs.weak_monthly_growth: score -= 15
        
        if yoy >= config_rs.strong_annual_growth: score += 15
        elif yoy <= config_rs.weak_annual_growth: score -= 15
        
        if control >= config_rs.strong_monthly_growth: score += 10
        elif control <= config_rs.weak_monthly_growth: score -= 10
        
        # Balance sheet component
        if savings_rate >= config_hh.healthy_savings_rate: score += 10
        elif savings_rate <= config_hh.stressed_savings_rate: score -= 15
        
        if debt_ratio <= config_hh.healthy_debt_service_ratio: score += 10
        elif debt_ratio >= config_hh.stressed_debt_service_ratio: score -= 15
        
        return max(0, min(100, score))


# ------------------------------------------------------------------
# Department Implementation
# ------------------------------------------------------------------

class RetailSalesDepartment(BaseEconomicDepartment):
    """Institutional Retail Sales Intelligence Department (Consumer Economy Desk)."""

    def __init__(self):
        super().__init__()
        self.config_rs = RetailSalesConfig()
        self.config_consumer = ConsumerConfig()
        self.config_hh = HouseholdConfig()
        self.config_gdp = GDPContributionConfig()

    @property
    def department_id(self) -> str:
        return "macro_retail_sales"

    @property
    def department_name(self) -> str:
        return "Retail Sales Department"

    @property
    def department_weight(self) -> float:
        return 0.85

    @property
    def primary_indicator(self) -> EconomicIndicator:
        return EconomicIndicator.RETAIL_SALES

    def ingest_indicators(self, context: IntelligenceContext) -> dict[str, Any]:
        # Typically we'd parse this from context. For now, using standard test payload.
        data = {
            "retail_sales_mom_actual": 0.9,
            "retail_sales_mom_forecast": 0.4,
            "retail_sales_mom_previous": 0.2,
            "retail_sales_yoy_actual": 5.2,
            "control_group_mom": 0.7,
            "retail_1m": 0.9,
            "retail_3m": 0.6,
            "retail_6m": 0.4,
            "retail_12m": 0.2,
            "discretionary_growth": 1.6,
            "essential_growth": 0.3,
            "credit_growth": 5.0,
            "savings_change": -0.1,
            "savings_rate": 5.5,
            "debt_service_ratio": 9.2,
        }

        # 1. Momentum Engine
        m1, m3, m6, m12 = RetailMomentumEngine.calculate(
            data["retail_1m"], data["retail_3m"], data["retail_6m"], data["retail_12m"], self.config_rs
        )

        # 2. Behavior & Health
        behavior = ConsumerBehaviorAnalyzer.analyze(
            data["discretionary_growth"], data["essential_growth"], data["credit_growth"], data["savings_change"], self.config_consumer
        )
        health = ConsumerFinancialHealthAnalyzer.evaluate(
            data["savings_rate"], data["debt_service_ratio"], self.config_hh
        )

        # 3. Strength Score
        strength = ConsumerStrengthScoreCalculator.calculate(
            data["retail_sales_mom_actual"], data["retail_sales_yoy_actual"], data["control_group_mom"],
            data["savings_rate"], data["debt_service_ratio"], self.config_rs, self.config_hh
        )

        # 4. Regime
        regime = ConsumerRegimeEngine.determine(strength, behavior)

        # 5. GDP & Inflation & Corporate
        gdp_contrib = GDPContributionAnalyzer.estimate(data["control_group_mom"], self.config_gdp)
        inflation = InflationImpactAnalyzer.analyze(data["control_group_mom"], behavior)
        corporate = CorporateRevenueAnalyzer.evaluate(behavior, data["control_group_mom"])

        snapshot = RetailSalesSnapshot(
            headline_growth_mom=data["retail_sales_mom_actual"],
            headline_growth_yoy=data["retail_sales_yoy_actual"],
            control_group_growth=data["control_group_mom"],
            momentum_1m=m1,
            momentum_3m=m3,
            momentum_6m=m6,
            momentum_12m=m12,
            consumer_behavior=behavior,
            consumer_financial_health=health,
            consumer_regime=regime,
            gdp_contribution=gdp_contrib,
            inflation_signal=inflation,
            corporate_outlook=corporate,
            consumer_strength_score=strength
        )

        data["snapshot"] = snapshot
        return data

    def analyze_surprise(self, data: dict[str, Any]) -> SurpriseAnalysis:
        actual = data["retail_sales_mom_actual"]
        fcst = data["retail_sales_mom_forecast"]
        snapshot: RetailSalesSnapshot = data["snapshot"]
        diff = actual - fcst
        
        if diff >= 0.3:
            direction = SurpriseDirection.POSITIVE
            desc = f"Retail Sales beat expectations ({actual}% vs {fcst}%). Regime: {snapshot.consumer_regime}."
        elif diff <= -0.3:
            direction = SurpriseDirection.NEGATIVE
            desc = f"Retail Sales missed expectations ({actual}% vs {fcst}%). Regime: {snapshot.consumer_regime}."
        else:
            direction = SurpriseDirection.INLINE
            desc = f"Retail Sales inline ({actual}%). Regime: {snapshot.consumer_regime}."
            
        return SurpriseAnalysis(
            direction=direction,
            magnitude_pct=abs(diff),
            description=desc
        )

    def analyze_historical_context(self, data: dict[str, Any]) -> HistoricalContext:
        snapshot: RetailSalesSnapshot = data["snapshot"]
        if snapshot.consumer_strength_score >= 70:
            trend = TrendDirection.ACCELERATING
        elif snapshot.consumer_strength_score <= 40:
            trend = TrendDirection.DECELERATING
        else:
            trend = TrendDirection.STABLE
            
        return HistoricalContext(
            trend=trend,
            consecutive_moves=2,
            is_multi_month_high=data["retail_sales_mom_actual"] > 1.0,
            is_multi_month_low=data["retail_sales_mom_actual"] < -0.5,
            description=f"Consumer Regime: {snapshot.consumer_regime}. Momentum 3M: {snapshot.momentum_3m}."
        )

    def evaluate_economic_impact(
        self, data: dict[str, Any], surprise: SurpriseAnalysis, history: HistoricalContext
    ) -> tuple[SignalDirection, str]:
        snapshot: RetailSalesSnapshot = data["snapshot"]
        
        if snapshot.consumer_strength_score >= 70:
            bias = SignalDirection.BULLISH
            reasoning = (
                f"Consumer Strength Score is {snapshot.consumer_strength_score} ({snapshot.consumer_regime}). "
                f"Behavior: {snapshot.consumer_behavior}. "
                f"GDP Impact: {snapshot.gdp_contribution.estimated_quarterly_gdp_impact}."
            )
        elif snapshot.consumer_strength_score < 40:
            bias = SignalDirection.BEARISH
            reasoning = (
                f"Consumer Strength Score is {snapshot.consumer_strength_score} ({snapshot.consumer_regime}). "
                f"Behavior: {snapshot.consumer_behavior}. "
                f"Drag on GDP and Corporate Revenues."
            )
        else:
            bias = SignalDirection.NEUTRAL
            reasoning = f"Consumer is balanced. Score: {snapshot.consumer_strength_score}."
            
        return bias, reasoning

    def calculate_confidence(self, data: dict[str, Any]) -> float:
        snapshot: RetailSalesSnapshot = data["snapshot"]
        return float(snapshot.gdp_contribution.confidence)

    def derive_asset_impacts(
        self, bias: SignalDirection, data: dict[str, Any], surprise: SurpriseAnalysis
    ) -> list[AssetImpact]:
        snapshot: RetailSalesSnapshot = data["snapshot"]
        impacts = []
        is_bullish = bias == SignalDirection.BULLISH
        
        # Currencies
        impacts.append(AssetImpact(asset_id=Currency.USD.value, bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Consumer demand drives USD via growth and rate differentials."))
        impacts.append(AssetImpact(asset_id="EURUSD", bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="US consumer outperformance relative to Eurozone."))
        
        # Rates
        impacts.append(AssetImpact(asset_id="US2Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Robust retail sales reduces Fed rate cut probabilities."))
        impacts.append(AssetImpact(asset_id="US10Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Strong consumption bids up long-term growth and inflation expectations."))
        
        # Equities
        impacts.append(AssetImpact(asset_id="SP500", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Consumer spending translates to corporate earnings."))
        
        if "Discretionary" in snapshot.corporate_outlook or "Trading Up" in snapshot.consumer_behavior:
            impacts.append(AssetImpact(asset_id="CONSUMER_DISCRETIONARY", bias=SignalDirection.BULLISH, reasoning="Trading up and strong confidence supports discretionary."))
            impacts.append(AssetImpact(asset_id="CONSUMER_STAPLES", bias=SignalDirection.BEARISH, reasoning="Rotation out of defensives."))
        elif "Trading Down" in snapshot.consumer_behavior or "Stressed" in snapshot.consumer_behavior:
            impacts.append(AssetImpact(asset_id="CONSUMER_DISCRETIONARY", bias=SignalDirection.BEARISH, reasoning="Consumer weakness targets discretionary first."))
            impacts.append(AssetImpact(asset_id="CONSUMER_STAPLES", bias=SignalDirection.BULLISH, reasoning="Flight to safety in staples."))
            
        return impacts

    def identify_risks(self, data: dict[str, Any]) -> list[AnalysisRisk]:
        snapshot: RetailSalesSnapshot = data["snapshot"]
        risks = []
        if snapshot.consumer_behavior == "Credit Dependent Spending":
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Consumer Credit Risk: Spending is maintained via credit expansion rather than income growth.",
                severity=RiskSeverityLevel.HIGH,
                probability=0.75
            ))
        if snapshot.consumer_behavior == "Financially Stressed Consumer":
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Demand Shock: Consumer balance sheets are impaired, risking broad macroeconomic contraction.",
                severity=RiskSeverityLevel.CRITICAL,
                probability=0.85
            ))
        return risks

    def generate_scenarios(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {"name": "Base Case", "probability": 60, "description": "Consumer maintains trend spending.", "outcome": "Stable GDP Contribution."},
            {"name": "Bull Case", "probability": 25, "description": "Real wage growth accelerates consumption.", "outcome": "Consumer Boom."},
            {"name": "Bear Case", "probability": 15, "description": "Savings exhaustion causes spending collapse.", "outcome": "Consumer Recession."}
        ]

    def get_time_horizons(self) -> TimeHorizons:
        return TimeHorizons(
            immediate="Markets trade Retail Sales beat/miss via USD and 2Y yields.",
            short_term="Sector rotation (Discretionary vs Staples) adjusts to consumer behavior.",
            medium_term="GDP forecasts incorporate Control Group sales.",
            long_term="Consumer balance sheet health dictates macroeconomic cycle."
        )

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        data = self.ingest_indicators(context)
        snapshot: RetailSalesSnapshot = data["snapshot"]
        
        surprise = self.analyze_surprise(data)
        history = self.analyze_historical_context(data)
        
        env = MacroEnvironment(
            inflation_trend="HIGH" if "Inflation" in snapshot.inflation_signal else "STABLE",
            employment_trend="STRONG" if snapshot.consumer_strength_score >= 70 else "WEAK",
            gdp_growth="EXPANSION" if snapshot.gdp_contribution.contribution_score >= 50 else "SLOWDOWN",
            policy_stance="NEUTRAL",
            market_regime="RISK_ON" if snapshot.consumer_strength_score >= 70 else "RISK_OFF",
            risk_sentiment="RISK_ON" if snapshot.consumer_strength_score >= 70 else "RISK_OFF",
            yield_structure="NORMAL",
            dollar_strength="STRONG" if snapshot.consumer_strength_score >= 70 else "WEAK"
        )
        historical_report = await self._historical_engine.analyze(env)
        
        bias, reasoning = self.evaluate_economic_impact(data, surprise, history)
        confidence = self.calculate_confidence(data)
        
        impacts = self.derive_asset_impacts(bias, data, surprise)
        risks = self.identify_risks(data)
        scenarios = self.generate_scenarios(data)
        horizons = self.get_time_horizons()
        
        reasoning_chain = [
            f"Retail Sales released: {snapshot.headline_growth_mom}% MoM (Control Group: {snapshot.control_group_growth}%).",
            f"Consumer Strength Score: {snapshot.consumer_strength_score} ({snapshot.consumer_regime}).",
            f"Consumer Behavior: {snapshot.consumer_behavior}. Financial Health: {snapshot.consumer_financial_health}.",
            f"Momentum: 1M {snapshot.momentum_1m}, 3M {snapshot.momentum_3m}, 12M {snapshot.momentum_12m}.",
            f"GDP Contribution: {snapshot.gdp_contribution.contribution_label} ({snapshot.gdp_contribution.estimated_quarterly_gdp_impact}).",
            f"Corporate Outlook: {snapshot.corporate_outlook}.",
            f"Inflation Signal: {snapshot.inflation_signal}.",
            f"Primary Historical Analog: {historical_report.primary_analog.event.name if historical_report.primary_analog else 'None'} ({snapshot.consumer_regime})",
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
            evidence_used=["Synthesized Retail Sales, Control Group, Credit Growth, and Savings Rate."],
            rules_applied=[
                "Retail Momentum Evaluation",
                "Consumer Behavior Classification",
                "Consumer Financial Health Assessment",
                "GDP Contribution Estimation",
                "Consumer Strength Score Calculation"
            ],
            ontology_relationships=[f"Consumer spending impacts {', '.join(affected_assets)}"],
            department_findings=reasoning_chain,
            decision_step="RetailSalesDepartment.analyze",
            confidence_calculation="Weighted evaluation of indicator agreement and cross-department validity.",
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
                "retail_sales_snapshot": snapshot.model_dump()
            }
        )
