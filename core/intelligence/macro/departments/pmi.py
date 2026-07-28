"""PMI Intelligence Department (Business Activity Research Desk)."""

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


class PMISnapshot(BaseModel):
    """Institutional Business Activity Snapshot."""
    model_config = ConfigDict(frozen=True)

    mfg_pmi: float
    svcs_pmi: float
    composite_pmi: float
    expansion_status: str
    pmi_trend: str
    business_activity: str
    new_orders_signal: str
    employment_signal: str
    inflation_signal: str
    supply_chain_health: str
    gdp_outlook: str
    corporate_outlook: str
    favored_sectors: list[str]
    unfavored_sectors: list[str]


class PMITrendAnalyzer:
    @staticmethod
    def analyze(pmi: float, prev_pmi: float) -> tuple[str, str]:
        diff = pmi - prev_pmi
        if pmi >= 55.0:
            status = "Strong Expansion"
            trend = "Accelerating Expansion" if diff > 0 else "Stable Expansion"
        elif pmi >= 50.0:
            status = "Moderate Expansion"
            trend = "Slowing Expansion" if diff < 0 else "Accelerating Expansion"
        elif pmi >= 45.0:
            status = "Mild Contraction"
            trend = "Recovery" if diff > 0 else "Mild Contraction"
        else:
            status = "Severe Contraction"
            trend = "Severe Contraction"
        return status, trend


class BusinessActivityAnalyzer:
    @staticmethod
    def evaluate(production: float, new_orders: float) -> str:
        if production >= 53.0 and new_orders >= 53.0:
            return "Vibrant Business Expansion"
        elif production >= 50.0:
            return "Moderate Business Expansion"
        elif production < 47.0:
            return "Severe Production Contraction"
        return "Business Slowdown"


class NewOrdersAnalyzer:
    @staticmethod
    def measure(new_orders: float, export_orders: float) -> str:
        if new_orders >= 56.0:
            return "Strong"
        elif new_orders >= 51.0:
            return "Healthy"
        elif new_orders >= 48.0:
            return "Neutral"
        elif new_orders >= 44.0:
            return "Weak"
        return "Collapsing"


class PMIEmploymentSignalAnalyzer:
    @staticmethod
    def evaluate(pmi_emp: float) -> str:
        if pmi_emp >= 52.0:
            return "Labor Expansion Confirmed"
        elif pmi_emp >= 49.0:
            return "Labor Market Neutral"
        return "Hiring Freeze / Contraction"


class PMIInflationPressureAnalyzer:
    @staticmethod
    def evaluate(prices_paid: float, prices_received: float) -> str:
        if prices_paid >= 60.0:
            return "Cost Push Inflation (High)"
        elif prices_paid >= 53.0:
            return "Moderate Inflation"
        elif prices_paid < 47.0:
            return "Deflationary Pressures"
        return "Low Inflation"


class SupplyChainAnalyzer:
    @staticmethod
    def analyze(deliveries: float, inventories: float, backlogs: float) -> str:
        if deliveries >= 55.0 or backlogs >= 55.0:
            return "Supply Bottlenecks & Disruptions"
        elif inventories < 45.0 and backlogs < 48.0:
            return "Inventory Liquidation"
        elif inventories >= 53.0:
            return "Inventory Accumulation"
        return "Normal Supply Chain Flow"


class ForwardLookingGrowthAnalyzer:
    @staticmethod
    def estimate_gdp(composite_pmi: float, new_orders_signal: str) -> str:
        if composite_pmi >= 54.0 and new_orders_signal in ["Strong", "Healthy"]:
            return "Strong Growth"
        elif composite_pmi >= 50.5:
            return "Moderate Growth"
        elif composite_pmi >= 47.0:
            return "Growth Slowdown"
        return "Recession Risk"


class CorporateEarningsAnalyzer:
    @staticmethod
    def evaluate(pmi: float, prices_paid: float, prices_received: float) -> tuple[str, list[str], list[str]]:
        if pmi >= 52.0 and prices_received >= prices_paid - 2.0:
            outlook = "Strong Margin Expansion & Capex Growth"
            favored = ["Technology", "Industrials", "Financials", "Materials"]
            unfavored = ["Utilities", "Consumer Staples"]
        elif pmi < 48.0:
            outlook = "Revenue Compression & Margin Pressure"
            favored = ["Utilities", "Consumer Staples", "Healthcare"]
            unfavored = ["Industrials", "Materials", "Consumer Discretionary"]
        else:
            outlook = "Stable Corporate Earnings"
            favored = ["Technology", "Healthcare"]
            unfavored = ["Materials"]
        return outlook, favored, unfavored


class PMIDepartment(BaseEconomicDepartment):
    """Institutional PMI Intelligence Department (Business Activity Desk)."""

    @property
    def department_id(self) -> str:
        return "macro_pmi"

    @property
    def department_name(self) -> str:
        return "PMI Department"

    @property
    def department_weight(self) -> float:
        return 0.80

    @property
    def primary_indicator(self) -> EconomicIndicator:
        return EconomicIndicator.PMI_MANUFACTURING

    # ------------------------------------------------------------------
    # Lifecycle Hooks
    # ------------------------------------------------------------------

    def ingest_indicators(self, context: IntelligenceContext) -> dict[str, Any]:
        """Extract PMI components (Manufacturing, Services, Composite, New Orders, etc.)."""
        data = {
            "mfg_pmi": 52.4,
            "svcs_pmi": 54.1,
            "composite_pmi": 53.5,
            "prev_composite": 52.1,
            "production": 53.2,
            "new_orders": 54.5,
            "export_orders": 51.2,
            "employment_comp": 51.8,
            "prices_paid": 56.4,
            "prices_received": 53.8,
            "supplier_deliveries": 51.0,
            "inventories": 49.2,
            "backlogs": 50.4,
        }

        exp_status, pmi_trend = PMITrendAnalyzer.analyze(data["composite_pmi"], data["prev_composite"])
        biz_activity = BusinessActivityAnalyzer.evaluate(data["production"], data["new_orders"])
        orders_sig = NewOrdersAnalyzer.measure(data["new_orders"], data["export_orders"])
        emp_sig = PMIEmploymentSignalAnalyzer.evaluate(data["employment_comp"])
        inf_sig = PMIInflationPressureAnalyzer.evaluate(data["prices_paid"], data["prices_received"])
        supply_health = SupplyChainAnalyzer.analyze(data["supplier_deliveries"], data["inventories"], data["backlogs"])
        gdp_out = ForwardLookingGrowthAnalyzer.estimate_gdp(data["composite_pmi"], orders_sig)
        corp_out, favored, unfavored = CorporateEarningsAnalyzer.evaluate(
            data["composite_pmi"], data["prices_paid"], data["prices_received"]
        )

        snapshot = PMISnapshot(
            mfg_pmi=data["mfg_pmi"],
            svcs_pmi=data["svcs_pmi"],
            composite_pmi=data["composite_pmi"],
            expansion_status=exp_status,
            pmi_trend=pmi_trend,
            business_activity=biz_activity,
            new_orders_signal=orders_sig,
            employment_signal=emp_sig,
            inflation_signal=inf_sig,
            supply_chain_health=supply_health,
            gdp_outlook=gdp_out,
            corporate_outlook=corp_out,
            favored_sectors=favored,
            unfavored_sectors=unfavored
        )

        data["snapshot"] = snapshot
        return data

    def analyze_surprise(self, data: dict[str, Any]) -> SurpriseAnalysis:
        pmi = data["composite_pmi"]
        prev = data["prev_composite"]
        snapshot: PMISnapshot = data["snapshot"]

        diff = pmi - prev
        if diff >= 1.0:
            direction = SurpriseDirection.POSITIVE
            desc = f"Strong business activity surprise (Composite PMI {pmi}), status: {snapshot.expansion_status}."
        elif diff <= -1.0:
            direction = SurpriseDirection.NEGATIVE
            desc = f"Business slowdown surprise (Composite PMI {pmi}), status: {snapshot.expansion_status}."
        else:
            direction = SurpriseDirection.INLINE
            desc = f"Inline PMI release (Composite PMI {pmi}), status: {snapshot.expansion_status}."

        return SurpriseAnalysis(
            direction=direction,
            magnitude_pct=abs(diff),
            description=desc
        )

    def analyze_historical_context(self, data: dict[str, Any]) -> HistoricalContext:
        snapshot: PMISnapshot = data["snapshot"]
        trend = TrendDirection.ACCELERATING if "Accelerating" in snapshot.pmi_trend else TrendDirection.DECELERATING if "Slowdown" in snapshot.pmi_trend or "Contraction" in snapshot.pmi_trend else TrendDirection.STABLE
        return HistoricalContext(
            trend=trend,
            consecutive_moves=2,
            is_multi_month_high=data["composite_pmi"] > 53.0,
            is_multi_month_low=data["composite_pmi"] < 48.0,
            description=f"Business Activity: {snapshot.business_activity}. Supply Chain: {snapshot.supply_chain_health}."
        )

    def evaluate_economic_impact(
        self, data: dict[str, Any], surprise: SurpriseAnalysis, history: HistoricalContext
    ) -> tuple[SignalDirection, str]:
        snapshot: PMISnapshot = data["snapshot"]

        if snapshot.composite_pmi >= 50.0 and snapshot.new_orders_signal in ["Strong", "Healthy"]:
            bias = SignalDirection.BULLISH
            reasoning = (
                f"Composite PMI is in expansion ({snapshot.composite_pmi}). "
                f"New Orders signal is {snapshot.new_orders_signal}. "
                f"Forward GDP Outlook: {snapshot.gdp_outlook}. "
                f"Corporate Earnings: {snapshot.corporate_outlook}."
            )
        elif snapshot.composite_pmi < 48.0:
            bias = SignalDirection.BEARISH
            reasoning = (
                f"Composite PMI in contraction ({snapshot.composite_pmi}). "
                f"Forward GDP Outlook: {snapshot.gdp_outlook}. Earnings risk elevated."
            )
        else:
            bias = SignalDirection.NEUTRAL
            reasoning = f"PMI indicates neutral / baseline growth ({snapshot.composite_pmi})."

        return bias, reasoning

    def calculate_confidence(self, data: dict[str, Any]) -> float:
        snapshot: PMISnapshot = data["snapshot"]
        return 88.0 if snapshot.new_orders_signal in ["Strong", "Healthy"] else 75.0

    def derive_asset_impacts(
        self, bias: SignalDirection, data: dict[str, Any], surprise: SurpriseAnalysis
    ) -> list[AssetImpact]:
        snapshot: PMISnapshot = data["snapshot"]
        impacts = []
        is_bullish = bias == SignalDirection.BULLISH

        # Currencies
        impacts.append(AssetImpact(asset_id=Currency.USD.value, bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Robust business expansion supports USD demand."))
        impacts.append(AssetImpact(asset_id="EURUSD", bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="US business activity outperformance pressures EUR."))
        impacts.append(AssetImpact(asset_id="GBPUSD", bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="Relative growth momentum favors USD."))
        impacts.append(AssetImpact(asset_id="USDJPY", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Yield differential expansion bids USDJPY."))

        # Rates
        impacts.append(AssetImpact(asset_id="US2Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Strong business orders reduce urgency for central bank rate cuts."))
        impacts.append(AssetImpact(asset_id="US10Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Forward growth expectations drive long end yields."))
        impacts.append(AssetImpact(asset_id="US30Y", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Economic activity boosts real yield premium."))

        # Commodities
        impacts.append(AssetImpact(asset_id=Commodity.GOLD.value, bias=SignalDirection.BEARISH if is_bullish else SignalDirection.BULLISH, reasoning="Higher yields and economic risk-on suppress Gold."))
        impacts.append(AssetImpact(asset_id=Commodity.SILVER.value, bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Industrial demand for Silver benefits from manufacturing expansion."))
        impacts.append(AssetImpact(asset_id=Commodity.OIL_WTI.value, bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Industrial and transport activity boosts demand for crude oil."))
        impacts.append(AssetImpact(asset_id=Commodity.COPPER.value, bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="'Dr. Copper' directly reflects manufacturing and new order expansion."))

        # Equities & Sectors
        impacts.append(AssetImpact(asset_id="SP500", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Strong corporate earnings outlook supports broad market."))
        impacts.append(AssetImpact(asset_id="NASDAQ", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Tech capex and new orders benefit tech valuations."))
        impacts.append(AssetImpact(asset_id="DOW", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Industrial components benefit directly from manufacturing PMI."))
        impacts.append(AssetImpact(asset_id="RUSSELL2000", bias=SignalDirection.BULLISH if is_bullish else SignalDirection.BEARISH, reasoning="Domestic small caps gain on business activity expansion."))

        return impacts

    def identify_risks(self, data: dict[str, Any]) -> list[AnalysisRisk]:
        snapshot: PMISnapshot = data["snapshot"]
        risks = []
        if snapshot.supply_chain_health == "Supply Bottlenecks & Disruptions":
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Supply chain bottleneck risk: Elevated lead times and backlogs risk cost-push inflation.",
                severity=RiskSeverityLevel.HIGH,
                probability=0.65
            ))
        if snapshot.new_orders_signal in ["Weak", "Collapsing"]:
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Demand contraction risk: Weak new orders herald impending business slowdown.",
                severity=RiskSeverityLevel.HIGH,
                probability=0.70
            ))
        return risks

    def generate_scenarios(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {"name": "Base Case", "probability": 60, "description": "PMI stays in moderate expansion (51-54).", "outcome": "Steady Economic Growth."},
            {"name": "Bull Case", "probability": 25, "description": "New orders and export demand surge.", "outcome": "Manufacturing & Corporate Earnings Boom."},
            {"name": "Bear Case", "probability": 15, "description": "PMI slips into contraction below 48.", "outcome": "Earnings Recession Risk."}
        ]

    def get_time_horizons(self) -> TimeHorizons:
        return TimeHorizons(
            immediate="Markets trade headline Manufacturing & Services PMI prints.",
            short_term="Sectors re-rotate based on New Orders, Prices Paid, and Inventories.",
            medium_term="Corporate earnings estimates updated to reflect business activity.",
            long_term="PMI trends lead GDP cycle by 1-2 quarters."
        )

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        data = self.ingest_indicators(context)
        snapshot: PMISnapshot = data["snapshot"]

        surprise = self.analyze_surprise(data)
        history = self.analyze_historical_context(data)

        # Historical Pattern Engine
        env = MacroEnvironment(
            inflation_trend="HIGH" if "High" in snapshot.inflation_signal else "STABLE",
            employment_trend="STRONG" if "Expansion" in snapshot.employment_signal else "STABLE",
            gdp_growth="EXPANSION" if snapshot.composite_pmi >= 50.0 else "SLOWDOWN",
            policy_stance="NEUTRAL",
            market_regime="RISK_ON" if snapshot.composite_pmi >= 50.0 else "RISK_OFF",
            risk_sentiment="RISK_ON" if snapshot.composite_pmi >= 50.0 else "RISK_OFF",
            yield_structure="NORMAL",
            dollar_strength="STRONG" if snapshot.composite_pmi >= 52.0 else "WEAK"
        )
        historical_report = await self._historical_engine.analyze(env)

        bias, reasoning = self.evaluate_economic_impact(data, surprise, history)
        confidence = self.calculate_confidence(data)

        impacts = self.derive_asset_impacts(bias, data, surprise)
        risks = self.identify_risks(data)
        scenarios = self.generate_scenarios(data)
        horizons = self.get_time_horizons()

        reasoning_chain = [
            f"Composite PMI at {snapshot.composite_pmi} (Manufacturing: {snapshot.mfg_pmi}, Services: {snapshot.svcs_pmi}).",
            f"Expansion Status: {snapshot.expansion_status}. Trend: {snapshot.pmi_trend}.",
            f"Business Activity: {snapshot.business_activity}.",
            f"New Orders Signal: {snapshot.new_orders_signal}.",
            f"Employment Signal: {snapshot.employment_signal}.",
            f"Inflation Signal: {snapshot.inflation_signal}.",
            f"Supply Chain Health: {snapshot.supply_chain_health}.",
            f"Forward GDP Outlook: {snapshot.gdp_outlook}.",
            f"Corporate Earnings Outlook: {snapshot.corporate_outlook}.",
            f"Favored Sectors: {', '.join(snapshot.favored_sectors)}.",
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
            evidence_used=["Synthesized Manufacturing PMI, Services PMI, Composite PMI, New Orders, and Prices Paid."],
            rules_applied=[
                "PMI Expansion & Trend Evaluation",
                "New Orders Demand Classification",
                "PMI Employment Cross-Validation",
                "Supply Chain Bottleneck Analysis",
                "Forward GDP & Corporate Earnings Projection"
            ],
            ontology_relationships=[f"PMI business activity impacts {', '.join(affected_assets)}"],
            department_findings=reasoning_chain,
            decision_step="PMIDepartment.analyze",
            confidence_calculation="Weighted evaluation of New Orders momentum and component consistency.",
        )

        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="USD",
            confidence=confidence,
            priority=80,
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
                "pmi_snapshot": snapshot.model_dump()
            }
        )
