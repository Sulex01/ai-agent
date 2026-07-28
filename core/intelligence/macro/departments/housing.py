"""Housing Intelligence Department (Housing & Real Estate Research Desk)."""

from __future__ import annotations

import logging
from typing import Any

from pydantic import BaseModel, ConfigDict

from core.domain.economic_indicators import EconomicIndicator
from core.domain.enums import RiskSeverityLevel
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
from core.intelligence.validation.cross_department import CrossDepartmentValidator

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------
# Configurations (No Magic Numbers)
# ------------------------------------------------------------------

class HousingActivityConfig(BaseModel):
    strong_starts_growth: float = 2.0
    weak_starts_growth: float = -1.0


class HousingDemandConfig(BaseModel):
    strong_sales_growth: float = 3.0
    weak_sales_growth: float = -2.0


class HousingSupplyConfig(BaseModel):
    shortage_months: float = 4.0
    oversupply_months: float = 7.0


class HousingPriceConfig(BaseModel):
    rapid_appreciation: float = 8.0
    healthy_appreciation: float = 4.0
    declining_threshold: float = -1.0


class MortgageConfig(BaseModel):
    highly_restrictive_rate: float = 7.0
    restrictive_rate: float = 5.5
    easy_rate: float = 3.5


class AffordabilityConfig(BaseModel):
    unaffordable_index: float = 90.0
    affordable_index: float = 120.0


class FinancialStressConfig(BaseModel):
    elevated_spread: float = 2.5
    systemic_spread: float = 3.5


# ------------------------------------------------------------------
# Snapshot & Payload Models
# ------------------------------------------------------------------

class HousingSnapshot(BaseModel):
    """Institutional Housing Snapshot (used internally before report generation)."""
    model_config = ConfigDict(frozen=True)
    
    housing_cycle: str
    construction_activity: str
    housing_demand: str
    housing_supply: str
    housing_prices: str
    mortgage_conditions: str
    affordability: str
    wealth_effect: str
    financial_stress: str


class HousingResearchReport(BaseModel):
    """The official Housing Intelligence Contract."""
    model_config = ConfigDict(frozen=True)

    executive_summary: str
    housing_snapshot: HousingSnapshot
    housing_strength_score: int
    housing_regime: str
    construction_cycle: str
    mortgage_environment: str
    price_dynamics: str
    demand_structure: str
    supply_structure: str
    affordability: str
    financial_stress: str
    historical_analog: str
    cross_asset_signals: list[str]
    confidence_explanation: str
    major_risks: list[str]
    key_drivers: list[str]
    supporting_evidence: list[str]
    transmission_chain: list[str]


# ------------------------------------------------------------------
# Core Engines & Analyzers
# ------------------------------------------------------------------

class ConstructionActivityAnalyzer:
    @staticmethod
    def evaluate(starts_growth: float, permits_growth: float, config: HousingActivityConfig) -> str:
        if starts_growth >= config.strong_starts_growth and permits_growth > 0:
            return "Strong"
        elif starts_growth <= config.weak_starts_growth and permits_growth < 0:
            return "Contracting"
        elif starts_growth < 0:
            return "Weak"
        return "Moderate"


class HousingDemandAnalyzer:
    @staticmethod
    def analyze(existing_sales_growth: float, new_sales_growth: float, mortgage_apps_growth: float, config: HousingDemandConfig) -> str:
        avg_sales_growth = (existing_sales_growth + new_sales_growth) / 2
        if avg_sales_growth >= config.strong_sales_growth and mortgage_apps_growth > 0:
            return "Strong Demand"
        elif avg_sales_growth <= config.weak_sales_growth and mortgage_apps_growth < 0:
            return "Demand Collapse"
        elif avg_sales_growth < 0:
            return "Weak Demand"
        return "Balanced"


class HousingSupplyAnalyzer:
    @staticmethod
    def evaluate(months_of_supply: float, config: HousingSupplyConfig) -> str:
        if months_of_supply <= config.shortage_months:
            return "Supply Shortage"
        elif months_of_supply >= config.oversupply_months:
            return "Oversupply"
        return "Balanced"


class HousingPriceAnalyzer:
    @staticmethod
    def analyze(cs_growth_yoy: float, config: HousingPriceConfig) -> str:
        if cs_growth_yoy >= config.rapid_appreciation:
            return "Rapid Appreciation"
        elif cs_growth_yoy >= config.healthy_appreciation:
            return "Healthy Appreciation"
        elif cs_growth_yoy >= 0:
            return "Stable"
        elif cs_growth_yoy >= config.declining_threshold:
            return "Declining"
        return "Housing Crash"


class MortgageMarketAnalyzer:
    @staticmethod
    def analyze(rate_30y: float, config: MortgageConfig) -> str:
        if rate_30y >= config.highly_restrictive_rate:
            return "Highly Restrictive"
        elif rate_30y >= config.restrictive_rate:
            return "Restrictive"
        elif rate_30y <= config.easy_rate:
            return "Easy"
        return "Normal"


class HousingAffordabilityAnalyzer:
    @staticmethod
    def evaluate(affordability_index: float, config: AffordabilityConfig) -> str:
        if affordability_index <= config.unaffordable_index:
            return "Unaffordable"
        elif affordability_index <= config.unaffordable_index + 10:
            return "Expensive"
        elif affordability_index >= config.affordable_index + 20:
            return "Highly Affordable"
        elif affordability_index >= config.affordable_index:
            return "Affordable"
        return "Neutral"


class WealthEffectAnalyzer:
    @staticmethod
    def determine(price_dynamics: str) -> str:
        if price_dynamics in ["Rapid Appreciation", "Healthy Appreciation"]:
            return "Positive Wealth Effect"
        elif price_dynamics in ["Declining", "Housing Crash"]:
            return "Negative Wealth Effect"
        return "Neutral"


class HousingFinancialStressAnalyzer:
    @staticmethod
    def evaluate(mortgage_spread: float, config: FinancialStressConfig) -> str:
        if mortgage_spread >= config.systemic_spread:
            return "Systemic"
        elif mortgage_spread >= config.elevated_spread:
            return "Elevated"
        elif mortgage_spread >= 1.5:
            return "Moderate"
        return "Low"


class HousingCycleAnalyzer:
    @staticmethod
    def determine(construction: str, demand: str, prices: str) -> str:
        if construction == "Strong" and demand == "Strong Demand":
            return "Expansion"
        elif construction == "Contracting" and demand == "Demand Collapse" and prices in ["Declining", "Housing Crash"]:
            return "Recession"
        elif construction == "Contracting" or demand in ["Weak Demand", "Demand Collapse"]:
            return "Correction"
        elif construction == "Moderate" and demand == "Balanced":
            return "Peak"
        elif demand == "Balanced" and prices == "Stable":
            return "Recovery"
        return "Cooling"


class HousingMomentumEngine:
    @staticmethod
    def compute(mom_1m: float, mom_3m: float, mom_6m: float, mom_12m: float) -> tuple[str, str, str, str]:
        def eval_mom(val: float) -> str:
            if val > 2.0: return "Strong"
            elif val > 0: return "Expansion"
            elif val > -1.0: return "Slowing"
            return "Contraction"
        return eval_mom(mom_1m), eval_mom(mom_3m), eval_mom(mom_6m), eval_mom(mom_12m)


class HousingStrengthScoreCalculator:
    @staticmethod
    def calculate(construction: str, demand: str, prices: str, affordability: str) -> int:
        score = 50
        
        # Construction
        if construction == "Strong": score += 15
        elif construction == "Contracting": score -= 15
        
        # Demand
        if demand == "Strong Demand": score += 15
        elif demand in ["Demand Collapse", "Weak Demand"]: score -= 15
        
        # Prices
        if prices in ["Healthy Appreciation", "Rapid Appreciation"]: score += 10
        elif prices in ["Declining", "Housing Crash"]: score -= 15
        
        # Affordability
        if affordability in ["Affordable", "Highly Affordable"]: score += 10
        elif affordability in ["Unaffordable", "Expensive"]: score -= 10
        
        return max(0, min(100, score))


class HousingRegimeEngine:
    @staticmethod
    def produce(score: int) -> str:
        if score >= 90:
            return "Housing Boom"
        elif score >= 75:
            return "Expansion"
        elif score >= 55:
            return "Balanced"
        elif score >= 40:
            return "Cooling"
        elif score >= 25:
            return "Correction"
        return "Housing Recession"


class HousingCrossAssetImpactAnalyzer:
    @staticmethod
    def generate(regime: str, mortgage_cond: str) -> list[AssetImpact]:
        impacts = []
        is_bullish = regime in ["Housing Boom", "Expansion"]
        
        # Currencies
        impacts.append(AssetImpact(asset_id="USD", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Housing strength implies broad economic resilience and higher yields, supporting USD."))
        impacts.append(AssetImpact(asset_id="EURUSD", bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="US housing strength supports USD relative to EUR."))
        
        # Rates
        impacts.append(AssetImpact(asset_id="US2Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Strong housing market deters Fed rate cuts."))
        impacts.append(AssetImpact(asset_id="US10Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Long-term growth expectations rise with housing booms."))
        
        # Equities
        impacts.append(AssetImpact(asset_id="SP500", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Wealth effect drives broader corporate earnings."))
        impacts.append(AssetImpact(asset_id="HOMEBUILDERS", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Direct exposure to construction and new home sales."))
        
        if mortgage_cond in ["Highly Restrictive", "Restrictive"]:
            impacts.append(AssetImpact(asset_id="REITS", bias=SignalDirection.BEARISH, reasoning="High financing costs and cap rates compress REIT valuations."))
        else:
            impacts.append(AssetImpact(asset_id="REITS", bias=SignalDirection.BULLISH, reasoning="Favorable financing conditions."))
            
        # Commodities
        impacts.append(AssetImpact(asset_id="LUMBER", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Direct input for housing construction."))
        impacts.append(AssetImpact(asset_id="COPPER", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Wiring and plumbing demand in new homes."))
        
        return impacts


class HousingTransmissionEngine:
    @staticmethod
    def model_chain(mortgage_cond: str, affordability: str, demand: str, construction: str, wealth_effect: str) -> list[str]:
        chain = []
        if mortgage_cond in ["Highly Restrictive", "Restrictive"]:
            chain.append("Fed/Market raises rates -> Mortgage Rates increase.")
        else:
            chain.append("Fed/Market lowers rates -> Mortgage Rates decrease.")
            
        if affordability in ["Unaffordable", "Expensive"]:
            chain.append("Housing Affordability declines.")
        else:
            chain.append("Housing Affordability improves.")
            
        if demand in ["Demand Collapse", "Weak Demand"]:
            chain.append("Mortgage Applications and Home Sales decline.")
        else:
            chain.append("Mortgage Applications and Home Sales rise.")
            
        if construction in ["Contracting", "Weak"]:
            chain.append("Housing Starts decline -> Construction slows -> Employment weakens.")
        else:
            chain.append("Housing Starts rise -> Construction accelerates -> Employment strengthens.")
            
        if wealth_effect == "Negative Wealth Effect":
            chain.append("Consumer Wealth falls -> Retail Spending slows -> GDP slows -> Inflation eases.")
        elif wealth_effect == "Positive Wealth Effect":
            chain.append("Consumer Wealth rises -> Retail Spending accelerates -> GDP grows -> Inflation pressures increase.")
        else:
            chain.append("Consumer Wealth remains stable -> Baseline consumption.")
            
        return chain


# ------------------------------------------------------------------
# Department Implementation
# ------------------------------------------------------------------

class HousingDepartment(BaseEconomicDepartment):
    """Institutional Housing Intelligence Department (Housing & Real Estate Desk)."""

    def __init__(self):
        super().__init__()
        self.config_act = HousingActivityConfig()
        self.config_dem = HousingDemandConfig()
        self.config_sup = HousingSupplyConfig()
        self.config_price = HousingPriceConfig()
        self.config_mortgage = MortgageConfig()
        self.config_afford = AffordabilityConfig()
        self.config_stress = FinancialStressConfig()

    @property
    def department_id(self) -> str:
        return "macro_housing"

    @property
    def department_name(self) -> str:
        return "Housing Department"

    @property
    def department_weight(self) -> float:
        return 0.85

    @property
    def primary_indicator(self) -> EconomicIndicator:
        return EconomicIndicator.HOUSING_STARTS

    def ingest_indicators(self, context: IntelligenceContext) -> dict[str, Any]:
        # Typical indicator parsing. For this test mock, use context or defaults.
        data = {
            "housing_starts_mom": 1.5,
            "housing_starts_fcst": 1.0,
            "building_permits_mom": 1.0,
            "existing_sales_growth": 2.0,
            "new_sales_growth": 1.0,
            "mortgage_apps_growth": 1.5,
            "months_of_supply": 5.0,
            "case_shiller_yoy": 5.0,
            "mortgage_rate_30y": 6.5,
            "affordability_index": 95.0,
            "mortgage_spread": 2.0,
            "housing_mom_1m": 1.5,
            "housing_mom_3m": 1.0,
            "housing_mom_6m": 0.5,
            "housing_mom_12m": -0.5,
        }

        # 1. Analyzers
        construction = ConstructionActivityAnalyzer.evaluate(data["housing_starts_mom"], data["building_permits_mom"], self.config_act)
        demand = HousingDemandAnalyzer.analyze(data["existing_sales_growth"], data["new_sales_growth"], data["mortgage_apps_growth"], self.config_dem)
        supply = HousingSupplyAnalyzer.evaluate(data["months_of_supply"], self.config_sup)
        prices = HousingPriceAnalyzer.analyze(data["case_shiller_yoy"], self.config_price)
        mortgage = MortgageMarketAnalyzer.analyze(data["mortgage_rate_30y"], self.config_mortgage)
        affordability = HousingAffordabilityAnalyzer.evaluate(data["affordability_index"], self.config_afford)
        wealth = WealthEffectAnalyzer.determine(prices)
        stress = HousingFinancialStressAnalyzer.evaluate(data["mortgage_spread"], self.config_stress)
        cycle = HousingCycleAnalyzer.determine(construction, demand, prices)

        # 2. Engines
        m1, m3, m6, m12 = HousingMomentumEngine.compute(
            data["housing_mom_1m"], data["housing_mom_3m"], data["housing_mom_6m"], data["housing_mom_12m"]
        )
        score = HousingStrengthScoreCalculator.calculate(construction, demand, prices, affordability)
        regime = HousingRegimeEngine.produce(score)
        
        # 3. Transmission Chain
        transmission_chain = HousingTransmissionEngine.model_chain(mortgage, affordability, demand, construction, wealth)

        # 4. Create Snapshot
        snapshot = HousingSnapshot(
            housing_cycle=cycle,
            construction_activity=construction,
            housing_demand=demand,
            housing_supply=supply,
            housing_prices=prices,
            mortgage_conditions=mortgage,
            affordability=affordability,
            wealth_effect=wealth,
            financial_stress=stress
        )

        data["snapshot"] = snapshot
        data["score"] = score
        data["regime"] = regime
        data["transmission_chain"] = transmission_chain
        
        return data

    def analyze_surprise(self, data: dict[str, Any]) -> SurpriseAnalysis:
        actual = data["housing_starts_mom"]
        fcst = data["housing_starts_fcst"]
        diff = actual - fcst
        
        if diff >= 0.5:
            direction = SurpriseDirection.POSITIVE
            desc = f"Housing Starts beat expectations by {diff:.1f}%."
        elif diff <= -0.5:
            direction = SurpriseDirection.NEGATIVE
            desc = f"Housing Starts missed expectations by {abs(diff):.1f}%."
        else:
            direction = SurpriseDirection.INLINE
            desc = f"Housing Starts in line with expectations."
            
        return SurpriseAnalysis(
            direction=direction,
            magnitude_pct=abs(diff),
            description=desc
        )

    def analyze_historical_context(self, data: dict[str, Any]) -> HistoricalContext:
        score = data["score"]
        if score >= 75:
            trend = TrendDirection.ACCELERATING
        elif score <= 40:
            trend = TrendDirection.DECELERATING
        else:
            trend = TrendDirection.STABLE
            
        return HistoricalContext(
            trend=trend,
            consecutive_moves=2,
            is_multi_month_high=data["housing_starts_mom"] > 2.0,
            is_multi_month_low=data["housing_starts_mom"] < -2.0,
            description=f"Housing Regime: {data['regime']}."
        )

    def evaluate_economic_impact(
        self, data: dict[str, Any], surprise: SurpriseAnalysis, history: HistoricalContext
    ) -> tuple[SignalDirection, str]:
        score = data["score"]
        if score >= 75:
            return SignalDirection.BULLISH, "Housing expansion supports broader economic growth and positive wealth effect."
        elif score <= 40:
            return SignalDirection.BEARISH, "Housing contraction drags on growth and threatens consumer balance sheets."
        return SignalDirection.NEUTRAL, "Housing market is balanced, neutral impact on broader economy."

    def calculate_confidence(self, data: dict[str, Any]) -> float:
        # Base confidence calculation
        return 80.0

    def derive_asset_impacts(
        self, bias: SignalDirection, data: dict[str, Any], surprise: SurpriseAnalysis
    ) -> list[AssetImpact]:
        snapshot: HousingSnapshot = data["snapshot"]
        regime = data["regime"]
        return HousingCrossAssetImpactAnalyzer.generate(regime, snapshot.mortgage_conditions)

    def identify_risks(self, data: dict[str, Any]) -> list[AnalysisRisk]:
        snapshot: HousingSnapshot = data["snapshot"]
        risks = []
        if snapshot.financial_stress in ["Systemic", "Elevated"]:
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="High Mortgage Spread indicates systemic housing financial stress.",
                severity=RiskSeverityLevel.CRITICAL if snapshot.financial_stress == "Systemic" else RiskSeverityLevel.HIGH,
                probability=0.8
            ))
        if snapshot.affordability == "Unaffordable":
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Extreme unaffordability capping demand, risking sharp price correction.",
                severity=RiskSeverityLevel.MEDIUM,
                probability=0.6
            ))
        return risks

    def generate_scenarios(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {"name": "Base Case", "probability": 60, "description": "Housing continues current trend.", "outcome": data["regime"]},
            {"name": "Bull Case", "probability": 20, "description": "Mortgage rates drop sharply.", "outcome": "Housing Boom"},
            {"name": "Bear Case", "probability": 20, "description": "Inventory surges as demand collapses.", "outcome": "Housing Recession"}
        ]

    def get_time_horizons(self) -> TimeHorizons:
        return TimeHorizons(
            immediate="Homebuilder stocks react to Housing Starts release.",
            short_term="Mortgage spread adjustments price into REITs.",
            medium_term="Wealth effect begins influencing Retail Sales.",
            long_term="Construction employment impacts overall labor market."
        )

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        data = self.ingest_indicators(context)
        snapshot: HousingSnapshot = data["snapshot"]
        score = data["score"]
        regime = data["regime"]
        
        surprise = self.analyze_surprise(data)
        history = self.analyze_historical_context(data)
        
        env = MacroEnvironment(
            inflation_trend="STABLE",
            employment_trend="STRONG" if score >= 75 else "WEAK",
            gdp_growth="EXPANSION" if score >= 75 else "SLOWDOWN",
            policy_stance="NEUTRAL",
            market_regime="RISK_ON" if score >= 75 else "RISK_OFF",
            risk_sentiment="RISK_ON" if score >= 75 else "RISK_OFF",
            yield_structure="NORMAL",
            dollar_strength="STRONG" if score >= 75 else "WEAK"
        )
        historical_report = await self._historical_engine.analyze(env)
        
        bias, reasoning = self.evaluate_economic_impact(data, surprise, history)
        base_confidence = self.calculate_confidence(data)
        
        # Cross Department Validation
        retail_ctx = getattr(context, "retail_sales_context", None)
        employ_ctx = getattr(context, "employment_context", None)
        # In a real environment, we'd extract context safely. 
        final_confidence, val_notes = CrossDepartmentValidator.validate(
            primary_department_name=self.department_name,
            primary_regime=regime,
            base_confidence=base_confidence,
            retail_sales_context=retail_ctx,
            employment_context=employ_ctx,
        )
        
        impacts = self.derive_asset_impacts(bias, data, surprise)
        risks = self.identify_risks(data)
        scenarios = self.generate_scenarios(data)
        horizons = self.get_time_horizons()
        
        # Build the Housing Research Report
        report = HousingResearchReport(
            executive_summary=f"Housing Regime is {regime} with a strength score of {score}. " + reasoning,
            housing_snapshot=snapshot,
            housing_strength_score=score,
            housing_regime=regime,
            construction_cycle=snapshot.construction_activity,
            mortgage_environment=snapshot.mortgage_conditions,
            price_dynamics=snapshot.housing_prices,
            demand_structure=snapshot.housing_demand,
            supply_structure=snapshot.housing_supply,
            affordability=snapshot.affordability,
            financial_stress=snapshot.financial_stress,
            historical_analog=historical_report.primary_analog.event.name if historical_report.primary_analog else "None",
            cross_asset_signals=[i.reasoning for i in impacts],
            confidence_explanation=" ".join(val_notes) if val_notes else "Based on internal technical indicators.",
            major_risks=[r.description for r in risks],
            key_drivers=["Mortgage Rates", "Housing Starts", "Inventory"],
            supporting_evidence=[f"Starts MoM: {data['housing_starts_mom']}%", f"30Y Rate: {data['mortgage_rate_30y']}%"],
            transmission_chain=data["transmission_chain"]
        )
        
        reasoning_chain = [
            f"Housing Starts released: {data['housing_starts_mom']}% MoM.",
            f"Housing Strength Score: {score} ({regime}).",
            f"Mortgage Conditions: {snapshot.mortgage_conditions}. Affordability: {snapshot.affordability}.",
            f"Transmission: {' -> '.join(data['transmission_chain'])}",
            f"Validation Notes: {val_notes}",
            f"Economic Interpretation: {reasoning}"
        ]
        
        affected_assets = [i.asset_id for i in impacts]
        signals = [
            AnalysisSignal(
                department_id=self.department_id,
                direction=i.bias,
                asset_or_pair=i.asset_id,
                strength=0.8,
                conviction=final_confidence,
                rationale=i.reasoning,
            ) for i in impacts
        ]
        
        trace = ReasoningTrace(
            evidence_used=["Housing Starts, Sales, Inventory, Mortgage Rates"],
            rules_applied=[
                "Construction Activity Evaluator",
                "Housing Demand Analyzer",
                "Mortgage Market Evaluator",
                "Housing Transmission Engine",
                "Cross Department Validator"
            ],
            ontology_relationships=[f"Housing impacts {', '.join(affected_assets)}"],
            department_findings=reasoning_chain,
            decision_step="HousingDepartment.analyze",
            confidence_calculation="Cross-departmental confluence adjustment.",
        )
        
        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="HOMEBUILDERS",
            confidence=final_confidence,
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
                "housing_research_report": report.model_dump()
            }
        )
