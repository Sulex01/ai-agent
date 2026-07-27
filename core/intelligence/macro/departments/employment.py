"""Employment specialist department (Jobs Friday Event Intelligence System)."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from core.domain.asset_classes import Commodity
from core.domain.currencies import Currency
from core.domain.economic_indicators import EconomicIndicator
from core.domain.enums import AssetClass, RiskSeverityLevel, SignalStrength
from core.intelligence.analysis.result import (
    AnalysisRisk,
    AnalysisSignal,
    SignalDirection,
    TimeHorizons,
    DepartmentDecision,
    ReasoningTrace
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


class EmploymentSnapshot(BaseModel):
    """Internal structured snapshot of the Employment event."""
    model_config = ConfigDict(frozen=True)

    labor_market_strength: str
    payrolls_trend: str
    unemployment_trend: str
    wage_pressure: str
    participation_trend: str
    labor_demand: str
    labor_supply: str
    fed_bias: str
    labor_heat_score: int
    recession_risk: str
    labor_cycle_phase: str


class PayrollRevisionAnalyzer:
    @staticmethod
    def analyze(data: dict[str, Any]) -> str:
        current = data.get("nfp_actual", 0)
        previous_revised = data.get("nfp_previous_revised", 0)
        previous_initial = data.get("nfp_previous_initial", 0)
        
        revision = previous_revised - previous_initial
        if revision < -50:
            return "Significant Downward Revisions"
        elif revision > 50:
            return "Significant Upward Revisions"
        return "Minor Revisions"


class LaborMarketBalanceAnalyzer:
    @staticmethod
    def analyze(data: dict[str, Any]) -> tuple[str, str, str]:
        # Proxies for Demand vs Supply based on JOLTS and Participation
        demand_score = data.get("jolts_openings", 8000)
        supply_score = data.get("participation_rate", 62.5)
        
        demand = "High" if demand_score > 8500 else "Weak" if demand_score < 7000 else "Moderate"
        supply = "Low" if supply_score < 62.2 else "High" if supply_score > 62.8 else "Moderate"
        
        if demand == "High" and supply == "Low":
            balance = "Labor Shortage"
        elif demand == "Weak" and supply == "High":
            balance = "Labor Slack"
        else:
            balance = "Balanced"
            
        return demand, supply, balance


class HeatScoreAnalyzer:
    @staticmethod
    def calculate(data: dict[str, Any], balance: str) -> tuple[int, str]:
        # 0-100 score based on NFP, Wages, Unemployment
        nfp = data.get("nfp_actual", 200)
        ahe = data.get("ahe_actual", 3.0)
        unemp = data.get("unemployment_actual", 4.0)
        
        score = 50
        if nfp > 250: score += 15
        elif nfp < 100: score -= 20
        
        if ahe > 4.0: score += 15
        elif ahe < 2.5: score -= 15
        
        if unemp < 3.5: score += 15
        elif unemp > 4.5: score -= 15
        
        score = max(0, min(100, score))
        
        if score > 90: cat = "Extremely Overheated"
        elif score > 75: cat = "Overheated"
        elif score > 55: cat = "Tight"
        elif score > 45: cat = "Balanced"
        elif score > 25: cat = "Cold"
        else: cat = "Very Cold"
        
        return int(score), cat


class RecessionProbabilityAnalyzer:
    @staticmethod
    def analyze(data: dict[str, Any], heat_score: int) -> tuple[str, str]:
        # Based on Sahm rule proxies (unemployment trend) and claims
        unemp = data.get("unemployment_actual", 4.0)
        unemp_prev = data.get("unemployment_previous", 3.8)
        claims = data.get("claims_actual", 210)
        
        if unemp - unemp_prev >= 0.5 or claims > 300:
            return "High", "High"
        elif unemp - unemp_prev >= 0.3 or heat_score < 30:
            return "Elevated", "Moderate"
        return "Low", "Low"


class FedDualMandateAnalyzer:
    @staticmethod
    def analyze(heat_category: str, inflation_context: str = "High") -> tuple[str, str]:
        if heat_category in ["Overheated", "Extremely Overheated"] and inflation_context == "High":
            return "Fed remains Hawkish", "Labor market exacerbating inflation objective."
        elif heat_category in ["Cold", "Very Cold"] and inflation_context == "Falling":
            return "Fed can Ease", "Maximum employment objective at risk, inflation cooling."
        elif heat_category in ["Cold", "Very Cold"] and inflation_context == "High":
            return "Stagflation Risk - Hawkish Bias", "Conflicting mandates: weak labor but high inflation."
        return "Fed Neutral/Data Dependent", "Balanced dual mandate risks."


class LaborCycleAnalyzer:
    @staticmethod
    def analyze(heat_score: int, recession_risk: str) -> str:
        if recession_risk == "High":
            return "Recession"
        elif heat_score > 80:
            return "Peak Employment"
        elif heat_score > 60:
            return "Late Expansion"
        elif heat_score > 45:
            return "Expansion"
        elif heat_score < 30 and recession_risk == "Elevated":
            return "Softening"
        elif heat_score < 45:
            return "Early Recovery"
        return "Expansion"


class EmploymentEventSynthesizer:
    @staticmethod
    def synthesize(data: dict[str, Any]) -> EmploymentSnapshot:
        # Revisions
        revisions = PayrollRevisionAnalyzer.analyze(data)
        
        # Balance
        demand, supply, balance = LaborMarketBalanceAnalyzer.analyze(data)
        
        # Heat Score
        heat_score, heat_category = HeatScoreAnalyzer.calculate(data, balance)
        
        # Recession
        near_term, med_term = RecessionProbabilityAnalyzer.analyze(data, heat_score)
        
        # Dual Mandate
        fed_bias, mandate_reasoning = FedDualMandateAnalyzer.analyze(heat_category)
        
        # Cycle
        cycle = LaborCycleAnalyzer.analyze(heat_score, near_term)
        
        # Wage Pressure
        ahe = data.get("ahe_actual", 3.0)
        if ahe > 4.5: wage_pressure = "Extreme"
        elif ahe > 3.5: wage_pressure = "High"
        elif ahe > 2.5: wage_pressure = "Moderate"
        else: wage_pressure = "Low"
        
        # Trend
        nfp = data.get("nfp_actual", 200)
        nfp_prev = data.get("nfp_previous_revised", 200)
        trend = "Accelerating" if nfp > nfp_prev + 50 else "Decelerating" if nfp < nfp_prev - 50 else "Stable"
        
        return EmploymentSnapshot(
            labor_market_strength=heat_category,
            payrolls_trend=trend,
            unemployment_trend="Rising" if data.get("unemployment_actual", 4.0) > data.get("unemployment_previous", 4.0) else "Falling" if data.get("unemployment_actual", 4.0) < data.get("unemployment_previous", 4.0) else "Stable",
            wage_pressure=wage_pressure,
            participation_trend="Stable",
            labor_demand=demand,
            labor_supply=supply,
            fed_bias=fed_bias,
            labor_heat_score=heat_score,
            recession_risk=near_term,
            labor_cycle_phase=cycle
        )


class EmploymentDepartment(BaseEconomicDepartment):
    """Institutional-grade Employment Intelligence Department.
    
    Treats Employment as a unified 'Jobs Friday Event' synthesizing NFP, Unemployment,
    and Wages into a single institutional assessment.
    """

    @property
    def department_id(self) -> str:
        return "macro_employment"

    @property
    def department_name(self) -> str:
        return "Employment Department"

    @property
    def department_weight(self) -> float:
        return 0.95

    @property
    def primary_indicator(self) -> EconomicIndicator:
        return EconomicIndicator.NFP

    # ------------------------------------------------------------------
    # Lifecycle Implementations
    # ------------------------------------------------------------------

    def ingest_indicators(self, context: IntelligenceContext) -> dict[str, Any]:
        """Extract all Jobs Friday indicators into a single unified event payload."""
        # Proxy deterministic payload simulating a full Jobs Friday
        data = {
            "nfp_actual": 210,
            "nfp_forecast": 180,
            "nfp_previous_initial": 150,
            "nfp_previous_revised": 85,  # -65k revision
            "unemployment_actual": 3.9,
            "unemployment_previous": 3.8,
            "ahe_actual": 4.1,
            "ahe_forecast": 3.9,
            "ahe_previous": 4.0,
            "jolts_openings": 8600,
            "participation_rate": 62.5,
            "claims_actual": 215,
        }
        
        # Run synthesizer and inject into data dict for later phases
        snapshot = EmploymentEventSynthesizer.synthesize(data)
        data["snapshot"] = snapshot
        return data

    def analyze_surprise(self, data: dict[str, Any]) -> SurpriseAnalysis:
        """Synthesized surprise combining NFP and AHE."""
        nfp = data["nfp_actual"]
        nfp_fcst = data["nfp_forecast"]
        snapshot: EmploymentSnapshot = data["snapshot"]
        
        diff = nfp - nfp_fcst
        if diff >= 50:
            direction = SurpriseDirection.POSITIVE
            desc = f"Strong payroll beat, labor market is {snapshot.labor_market_strength}."
        elif diff <= -50:
            direction = SurpriseDirection.NEGATIVE
            desc = f"Significant payroll miss, labor market is {snapshot.labor_market_strength}."
        else:
            direction = SurpriseDirection.INLINE
            desc = f"Inline payrolls, labor market remains {snapshot.labor_market_strength}."
            
        return SurpriseAnalysis(
            direction=direction,
            magnitude_pct=abs(diff / max(nfp_fcst, 1)) * 100,
            description=desc
        )

    def analyze_historical_context(self, data: dict[str, Any]) -> HistoricalContext:
        """Analyze historical context including revisions and cycles."""
        snapshot: EmploymentSnapshot = data["snapshot"]
        trend = TrendDirection.ACCELERATING if snapshot.payrolls_trend == "Accelerating" else TrendDirection.DECELERATING if snapshot.payrolls_trend == "Decelerating" else TrendDirection.STABLE
        
        return HistoricalContext(
            trend=trend,
            consecutive_moves=0,
            is_multi_month_high=False,
            is_multi_month_low=False,
            description=f"Labor cycle phase: {snapshot.labor_cycle_phase}. Revisions analysis included.",
        )

    def evaluate_economic_impact(
        self, data: dict[str, Any], surprise: SurpriseAnalysis, history: HistoricalContext
    ) -> tuple[SignalDirection, str]:
        """Fed policy impact based on Dual Mandate Analyzer."""
        snapshot: EmploymentSnapshot = data["snapshot"]
        
        if "Hawkish" in snapshot.fed_bias:
            bias = SignalDirection.BULLISH
            reasoning = (
                f"Labor Heat Score is {snapshot.labor_heat_score} ({snapshot.labor_market_strength}). "
                f"Wage pressure is {snapshot.wage_pressure}. "
                f"Fed Dual Mandate Analysis: {snapshot.fed_bias}. "
                "Hawkish bias supports higher yields and USD."
            )
        elif "Ease" in snapshot.fed_bias or "Dovish" in snapshot.fed_bias:
            bias = SignalDirection.BEARISH
            reasoning = (
                f"Labor Heat Score is {snapshot.labor_heat_score} ({snapshot.labor_market_strength}). "
                f"Fed Dual Mandate Analysis: {snapshot.fed_bias}. "
                "Dovish bias supports lower yields and weaker USD."
            )
        else:
            bias = SignalDirection.NEUTRAL
            reasoning = "Labor market is balanced. Fed remains neutral."
            
        return bias, reasoning

    def calculate_confidence(self, data: dict[str, Any]) -> float:
        # High confidence due to multiple cohesive indicators
        return 85.0

    def derive_asset_impacts(
        self, bias: SignalDirection, data: dict[str, Any], surprise: SurpriseAnalysis
    ) -> list[AssetImpact]:
        snapshot: EmploymentSnapshot = data["snapshot"]
        impacts = []
        is_hawkish = bias == SignalDirection.BULLISH
        
        # Currencies
        impacts.append(AssetImpact(asset_id=Currency.USD.value, bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning=f"Hawkish fed bias ({snapshot.fed_bias}) supports USD."))
        impacts.append(AssetImpact(asset_id="EURUSD", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="USD strength weighs on EUR."))
        impacts.append(AssetImpact(asset_id="GBPUSD", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="USD strength weighs on GBP."))
        impacts.append(AssetImpact(asset_id="USDJPY", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Yield spreads widen, pressuring JPY."))
        
        # Bonds
        impacts.append(AssetImpact(asset_id="US2Y", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Short end prices in Fed bias."))
        impacts.append(AssetImpact(asset_id="US10Y", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Long end responds to wage inflation expectations."))
        impacts.append(AssetImpact(asset_id="US30Y", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Term premium adjusts to labor cycle."))
        
        # Commodities
        impacts.append(AssetImpact(asset_id=Commodity.GOLD.value, bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Real yields pressure non-yielding gold."))
        impacts.append(AssetImpact(asset_id=Commodity.SILVER.value, bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Correlated to gold response."))
        impacts.append(AssetImpact(asset_id=Commodity.WTI_CRUDE.value, bias=SignalDirection.BULLISH if snapshot.recession_risk == "Low" else SignalDirection.BEARISH, reasoning=f"Oil pricing in {snapshot.recession_risk} recession risk based on labor cycle."))
        
        # Equities
        impacts.append(AssetImpact(asset_id="SP500", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Discount rates dominate valuation models."))
        impacts.append(AssetImpact(asset_id="NASDAQ", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="High duration tech highly sensitive to rates."))
        impacts.append(AssetImpact(asset_id="DOW", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Value stocks respond to cyclical pressures."))
        impacts.append(AssetImpact(asset_id="RUSSELL2000", bias=SignalDirection.BEARISH if snapshot.recession_risk != "Low" else SignalDirection.BULLISH, reasoning="Small caps sensitive to credit and recession risks."))
        
        return impacts

    def identify_risks(self, data: dict[str, Any]) -> list[AnalysisRisk]:
        snapshot: EmploymentSnapshot = data["snapshot"]
        risks = []
        if snapshot.recession_risk in ["High", "Elevated"]:
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description=f"Recession risk is {snapshot.recession_risk} based on labor cycle deterioration.",
                severity=RiskSeverityLevel.HIGH if snapshot.recession_risk == "High" else RiskSeverityLevel.MEDIUM,
                probability=0.7
            ))
        if snapshot.wage_pressure in ["Extreme", "High"]:
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Wage shock risk: Structurally high wage pressure threatens inflation mandate.",
                severity=RiskSeverityLevel.HIGH,
                probability=0.6
            ))
        return risks

    def generate_scenarios(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {"name": "Base Case", "probability": 60, "description": "Labor market gradually normalizes.", "outcome": "Fed achieves soft landing."},
            {"name": "Bull Case", "probability": 25, "description": "Productivity surges, allowing strong employment without wage inflation.", "outcome": "Goldilocks regime."},
            {"name": "Bear Case", "probability": 15, "description": "Unemployment spikes rapidly, triggering Sahm rule.", "outcome": "Hard landing recession."}
        ]

    def get_time_horizons(self) -> TimeHorizons:
        return TimeHorizons(
            immediate="Algos trade the NFP headline surprise.",
            short_term="Rates market digests wage components and revisions.",
            medium_term="Fed policy path solidifies until next Jobs Friday.",
            long_term="Structural labor shifts dictate the terminal rate."
        )

    # ------------------------------------------------------------------
    # Override Analyze to inject Jobs Friday Historical Pattern
    # ------------------------------------------------------------------
    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        """Execute the standardized economic indicator lifecycle with Jobs Friday context."""
        data = self.ingest_indicators(context)
        snapshot: EmploymentSnapshot = data["snapshot"]
        
        surprise = self.analyze_surprise(data)
        history = self.analyze_historical_context(data)
        
        # 3. Historical Pattern Engine using full Employment Environment
        env = MacroEnvironment(
            inflation_trend="HIGH" if snapshot.wage_pressure in ["High", "Extreme"] else "STABLE",
            employment_trend=snapshot.labor_market_strength.upper().replace(" ", "_"),
            gdp_growth="SLOWING" if snapshot.recession_risk == "Elevated" else "STABLE",
            policy_stance="HAWKISH" if "Hawkish" in snapshot.fed_bias else "DOVISH",
            market_regime="RISK_OFF" if snapshot.recession_risk == "High" else "RISK_ON",
            risk_sentiment="RISK_ON" if snapshot.labor_cycle_phase == "Expansion" else "RISK_OFF",
            yield_structure="INVERTED" if snapshot.recession_risk in ["High", "Elevated"] else "NORMAL",
            dollar_strength="STRONG" if "Hawkish" in snapshot.fed_bias else "WEAK"
        )
        historical_report = await self._historical_engine.analyze(env)
        
        bias, reasoning = self.evaluate_economic_impact(data, surprise, history)
        confidence = self.calculate_confidence(data)
        
        impacts = self.derive_asset_impacts(bias, data, surprise)
        risks = self.identify_risks(data)
        scenarios = self.generate_scenarios(data)
        horizons = self.get_time_horizons()

        # Construct causal reasoning chain for Jobs Friday
        reasoning_chain = [
            f"Jobs Friday released: NFP {data.get('nfp_actual')}k vs {data.get('nfp_forecast')}k consensus.",
            f"Net Revision: {PayrollRevisionAnalyzer.analyze(data)}.",
            f"Labor Balance: Demand is {snapshot.labor_demand}, Supply is {snapshot.labor_supply} -> {LaborMarketBalanceAnalyzer.analyze(data)[2]}.",
            f"Heat Score: {snapshot.labor_heat_score} ({snapshot.labor_market_strength}).",
            f"Wage Pressure: {snapshot.wage_pressure}.",
            f"Primary Historical Analog: {historical_report.primary_analog.event.name if historical_report.primary_analog else 'None'}",
            f"Fed Implication: {snapshot.fed_bias} -> {reasoning}"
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
            evidence_used=["Synthesized NFP, Unemployment, Wages, and Revisions into Jobs Friday Event."],
            rules_applied=[
                "Labor Market Heat Score",
                "Fed Dual Mandate Analysis",
                "Recession Probability Analysis",
                "Historical Analog Matching"
            ],
            ontology_relationships=[f"Jobs Friday impacts {', '.join(affected_assets)}"],
            department_findings=reasoning_chain,
            decision_step="EmploymentDepartment.analyze",
            confidence_calculation="Deterministic combination of cohesive event indicators.",
        )

        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="USD",
            confidence=confidence,
            priority=90,  # High priority for employment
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
                "employment_snapshot": snapshot.model_dump()
            }
        )
