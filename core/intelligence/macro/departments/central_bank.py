"""Central Bank Intelligence Department (Federal Reserve & Multi-CB Policy Engine)."""

from __future__ import annotations

import logging
from enum import Enum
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


class CentralBankID(str, Enum):
    FED = "FED"
    ECB = "ECB"
    BOE = "BOE"
    BOJ = "BOJ"
    SNB = "SNB"
    BOC = "BOC"
    RBA = "RBA"
    RBNZ = "RBNZ"
    PBOC = "PBOC"


class DotPlotSimulation(BaseModel):
    model_config = ConfigDict(frozen=True)
    median_path: list[float]  # [Current, Next Meeting, 3M, 6M, 12M]
    upper_range: list[float]
    lower_range: list[float]
    expected_direction: str  # "Hike", "Hold", "Cut"


class CommitteeBreakdown(BaseModel):
    model_config = ConfigDict(frozen=True)
    hawks_count: int
    doves_count: int
    neutral_count: int
    committee_bias: str


class CentralBankSnapshot(BaseModel):
    """Monetary Policy Dashboard & Snapshot."""
    model_config = ConfigDict(frozen=True)

    central_bank: CentralBankID = CentralBankID.FED
    current_stance: str
    policy_rate: float
    neutral_rate: float
    reaction_function_score: int  # 0 - 100
    hawkish_score: int            # 0 - 100
    dovish_score: int             # 0 - 100
    inflation_assessment: str
    employment_assessment: str
    growth_assessment: str
    financial_conditions: str
    active_constraints: list[str]
    dot_plot: DotPlotSimulation
    voting_committee: CommitteeBreakdown
    communication_credibility: str
    transmission_stage: str
    market_pricing_divergence: str
    recession_risk: str
    primary_historical_mistake: str


class ReactionFunctionEngine:
    @staticmethod
    def calculate(
        inflation_pressure: int,
        employment_pressure: int,
        growth_pressure: int,
        financial_stability_stress: int
    ) -> tuple[int, str]:
        # Weighted reaction function score
        score = (
            int(inflation_pressure * 0.40) +
            int(employment_pressure * 0.30) +
            int(growth_pressure * 0.15) +
            int((100 - financial_stability_stress) * 0.15)
        )
        score = max(0, min(100, score))
        
        if score >= 80:
            category = "Very Hawkish"
        elif score >= 60:
            category = "Hawkish"
        elif score >= 40:
            category = "Neutral"
        elif score >= 20:
            category = "Dovish"
        else:
            category = "Very Dovish"
            
        return score, category


class PolicyConstraintAnalyzer:
    @staticmethod
    def analyze(financial_stress: int, credit_tightening: bool) -> list[str]:
        constraints = []
        if financial_stress > 70:
            constraints.append("Banking Stress / Liquidity Risk")
        if credit_tightening:
            constraints.append("Credit Conditions Tightening")
        if not constraints:
            constraints.append("None (Unconstrained)")
        return constraints


class DotPlotSimulator:
    @staticmethod
    def simulate(current_rate: float, reaction_category: str) -> DotPlotSimulation:
        if "Hawkish" in reaction_category:
            step = 0.25 if reaction_category == "Hawkish" else 0.50
            direction = "Hike"
            median = [current_rate, current_rate + step, current_rate + step, current_rate + step, current_rate]
            upper = [r + 0.25 for r in median]
            lower = [r - 0.25 for r in median]
        elif "Dovish" in reaction_category:
            step = 0.25 if reaction_category == "Dovish" else 0.50
            direction = "Cut"
            median = [current_rate, current_rate - step, current_rate - (step * 2), current_rate - (step * 3), current_rate - (step * 4)]
            upper = [r + 0.25 for r in median]
            lower = [r - 0.25 for r in median]
        else:
            direction = "Hold"
            median = [current_rate] * 5
            upper = [current_rate + 0.25] * 5
            lower = [current_rate - 0.25] * 5
            
        return DotPlotSimulation(
            median_path=median,
            upper_range=upper,
            lower_range=lower,
            expected_direction=direction
        )


class VotingCommitteeModel:
    @staticmethod
    def evaluate(reaction_category: str) -> CommitteeBreakdown:
        if "Very Hawkish" in reaction_category:
            return CommitteeBreakdown(hawks_count=9, doves_count=1, neutral_count=2, committee_bias="Strongly Hawkish")
        elif "Hawkish" in reaction_category:
            return CommitteeBreakdown(hawks_count=7, doves_count=3, neutral_count=2, committee_bias="Hawkish")
        elif "Dovish" in reaction_category:
            return CommitteeBreakdown(hawks_count=2, doves_count=8, neutral_count=2, committee_bias="Dovish")
        elif "Very Dovish" in reaction_category:
            return CommitteeBreakdown(hawks_count=0, doves_count=10, neutral_count=2, committee_bias="Strongly Dovish")
        return CommitteeBreakdown(hawks_count=4, doves_count=4, neutral_count=4, committee_bias="Balanced")


class CommunicationCredibilityAnalyzer:
    @staticmethod
    def analyze(statement_tone: str, decision_bias: str) -> tuple[str, str]:
        if ("Hawkish" in statement_tone and "Hawkish" in decision_bias) or ("Dovish" in statement_tone and "Dovish" in decision_bias):
            return "High", "Communication aligns fully with monetary policy actions."
        elif "Neutral" in statement_tone and decision_bias != "Neutral":
            return "Moderate", "Communication is data-dependent while policy retains directional bias."
        return "Divergent", "Communication diverges significantly from policy stance."


class PolicyTransmissionAnalyzer:
    @staticmethod
    def trace(policy_rate: float, stance: str) -> str:
        if "Tightening" in stance or "Hawkish" in stance:
            return "Higher Rates -> Credit Tightening -> Housing Slowdown -> Labor Normalization -> Lower Inflation"
        elif "Easing" in stance or "Dovish" in stance:
            return "Lower Rates -> Liquidity Expansion -> Credit Growth -> Labor Market Support -> Inflation Recovery"
        return "Stable Rates -> Constant Cost of Capital -> Balanced Credit & Economic Demand"


class MarketPricingDivergenceAnalyzer:
    @staticmethod
    def compare(dot_plot_cuts: int, market_cuts: int) -> str:
        diff = market_cuts - dot_plot_cuts
        if diff >= 2:
            return "High Risk: Market pricing significantly more cuts than Fed model."
        elif diff <= -2:
            return "High Risk: Market pricing significantly fewer cuts than Fed model."
        return "Low Divergence: Market pricing aligns with Fed reaction function."


class CentralBankDepartment(BaseEconomicDepartment):
    """Institutional Central Bank Policy Intelligence Department (Federal Reserve)."""

    @property
    def department_id(self) -> str:
        return "macro_central_bank"

    @property
    def department_name(self) -> str:
        return "Central Bank Department"

    @property
    def department_weight(self) -> float:
        return 1.0  # Highest weight: Synthesizes top-level policy

    @property
    def primary_indicator(self) -> EconomicIndicator:
        return EconomicIndicator.INTEREST_RATE_DECISION

    # ------------------------------------------------------------------
    # Lifecycle Implementations
    # ------------------------------------------------------------------

    def ingest_indicators(self, context: IntelligenceContext) -> dict[str, Any]:
        # Synthesize Inflation, Employment, Growth & Financial Conditions data
        data = {
            "policy_rate": 5.25,
            "neutral_rate": 2.75,
            "cpi_actual": 3.4,
            "pce_core": 3.1,
            "nfp_actual": 210,
            "unemployment_rate": 3.9,
            "wage_growth": 4.1,
            "gdp_growth": 2.1,
            "pmi_composite": 51.2,
            "financial_stress_score": 25,  # 0 (no stress) to 100 (panic)
            "credit_tightening": False,
            "statement_tone": "Hawkish",
            "market_implied_cuts": 3,
            "fed_model_cuts": 1,
        }

        # 1. Analyzers
        reaction_score, reaction_category = ReactionFunctionEngine.calculate(
            inflation_pressure=85,
            employment_pressure=70,
            growth_pressure=50,
            financial_stability_stress=data["financial_stress_score"]
        )
        
        constraints = PolicyConstraintAnalyzer.analyze(data["financial_stress_score"], data["credit_tightening"])
        dot_plot = DotPlotSimulator.simulate(data["policy_rate"], reaction_category)
        committee = VotingCommitteeModel.evaluate(reaction_category)
        credibility, cred_desc = CommunicationCredibilityAnalyzer.analyze(data["statement_tone"], reaction_category)
        transmission = PolicyTransmissionAnalyzer.trace(data["policy_rate"], reaction_category)
        pricing_div = MarketPricingDivergenceAnalyzer.compare(data["fed_model_cuts"], data["market_implied_cuts"])

        snapshot = CentralBankSnapshot(
            central_bank=CentralBankID.FED,
            current_stance="Restrictive Hold",
            policy_rate=data["policy_rate"],
            neutral_rate=data["neutral_rate"],
            reaction_function_score=reaction_score,
            hawkish_score=reaction_score,
            dovish_score=100 - reaction_score,
            inflation_assessment="Above Target & Persistent",
            employment_assessment="Tight & Resilient",
            growth_assessment="Moderating",
            financial_conditions="Restrictive",
            active_constraints=constraints,
            dot_plot=dot_plot,
            voting_committee=committee,
            communication_credibility=credibility,
            transmission_stage=transmission,
            market_pricing_divergence=pricing_div,
            recession_risk="Moderate",
            primary_historical_mistake="1970s Premature Easing / 2018 Over-tightening"
        )

        data["snapshot"] = snapshot
        return data

    def analyze_surprise(self, data: dict[str, Any]) -> SurpriseAnalysis:
        snapshot: CentralBankSnapshot = data["snapshot"]
        if "Hawkish" in snapshot.voting_committee.committee_bias:
            direction = SurpriseDirection.POSITIVE
            desc = f"Hawkish central bank reaction function ({snapshot.reaction_function_score}/100)."
        else:
            direction = SurpriseDirection.NEGATIVE
            desc = f"Dovish central bank reaction function ({snapshot.reaction_function_score}/100)."
            
        return SurpriseAnalysis(
            direction=direction,
            magnitude_pct=float(snapshot.reaction_function_score),
            description=desc
        )

    def analyze_historical_context(self, data: dict[str, Any]) -> HistoricalContext:
        snapshot: CentralBankSnapshot = data["snapshot"]
        return HistoricalContext(
            trend=TrendDirection.STABLE,
            consecutive_moves=3,
            is_multi_month_high=True,
            is_multi_month_low=False,
            description=f"Policy Stance: {snapshot.current_stance}. Primary Mistake Analog: {snapshot.primary_historical_mistake}."
        )

    def evaluate_economic_impact(
        self, data: dict[str, Any], surprise: SurpriseAnalysis, history: HistoricalContext
    ) -> tuple[SignalDirection, str]:
        snapshot: CentralBankSnapshot = data["snapshot"]
        
        if snapshot.hawkish_score >= 60:
            bias = SignalDirection.BULLISH
            reasoning = (
                f"Reaction Function Score: {snapshot.reaction_function_score}/100 ({snapshot.voting_committee.committee_bias}). "
                f"Fed prioritizes inflation target ({snapshot.inflation_assessment}) over slowing growth. "
                f"Policy Transmission: {snapshot.transmission_stage}."
            )
        elif snapshot.hawkish_score <= 40:
            bias = SignalDirection.BEARISH
            reasoning = (
                f"Reaction Function Score: {snapshot.reaction_function_score}/100 ({snapshot.voting_committee.committee_bias}). "
                f"Central bank pivots toward easing to support employment and growth."
            )
        else:
            bias = SignalDirection.NEUTRAL
            reasoning = "Central bank in balanced hold stance awaiting economic data clarity."
            
        return bias, reasoning

    def calculate_confidence(self, data: dict[str, Any]) -> float:
        snapshot: CentralBankSnapshot = data["snapshot"]
        # High confidence if communication credibility is high
        return 90.0 if snapshot.communication_credibility == "High" else 75.0

    def derive_asset_impacts(
        self, bias: SignalDirection, data: dict[str, Any], surprise: SurpriseAnalysis
    ) -> list[AssetImpact]:
        snapshot: CentralBankSnapshot = data["snapshot"]
        impacts = []
        is_hawkish = bias == SignalDirection.BULLISH

        # Currencies
        impacts.append(AssetImpact(asset_id=Currency.USD.value, bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning=f"Hawkish Fed stance ({snapshot.hawkish_score}/100) maintains yield superiority."))
        impacts.append(AssetImpact(asset_id="EURUSD", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Policy rate divergence favors USD."))
        impacts.append(AssetImpact(asset_id="GBPUSD", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="USD yield support pressures GBP."))
        impacts.append(AssetImpact(asset_id="USDJPY", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Wide rate differential vs BoJ bid USDJPY."))

        # Rates
        impacts.append(AssetImpact(asset_id="US2Y", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Short end reflects terminal rate expectations."))
        impacts.append(AssetImpact(asset_id="US10Y", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="10Y pricing restrictive policy duration."))
        impacts.append(AssetImpact(asset_id="US30Y", bias=SignalDirection.BULLISH if is_hawkish else SignalDirection.BEARISH, reasoning="Long end incorporates policy transmission lag."))

        # Commodities
        impacts.append(AssetImpact(asset_id=Commodity.GOLD.value, bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="High real interest rates depress Gold."))
        impacts.append(AssetImpact(asset_id=Commodity.SILVER.value, bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Industrial & precious metals headwind."))
        impacts.append(AssetImpact(asset_id=Commodity.OIL_WTI.value, bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Demand destruction risk under restrictive monetary policy."))

        # Equities
        impacts.append(AssetImpact(asset_id="SP500", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Valuation discount rate pressure."))
        impacts.append(AssetImpact(asset_id="NASDAQ", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Long duration tech stocks face valuation headwind."))
        impacts.append(AssetImpact(asset_id="DOW", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Cyclicals impacted by credit transmission."))
        impacts.append(AssetImpact(asset_id="RUSSELL2000", bias=SignalDirection.BEARISH if is_hawkish else SignalDirection.BULLISH, reasoning="Small caps highly vulnerable to high refinancing costs."))

        return impacts

    def identify_risks(self, data: dict[str, Any]) -> list[AnalysisRisk]:
        snapshot: CentralBankSnapshot = data["snapshot"]
        risks = []
        if snapshot.hawkish_score > 75:
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description="Overtightening Policy Mistake Risk: Prolonged restrictive rate risks economic recession.",
                severity=RiskSeverityLevel.HIGH,
                probability=0.65
            ))
        if "High Risk" in snapshot.market_pricing_divergence:
            risks.append(AnalysisRisk(
                department_id=self.department_id,
                description=f"Market Pricing Divergence Risk: {snapshot.market_pricing_divergence}",
                severity=RiskSeverityLevel.HIGH,
                probability=0.75
            ))
        return risks

    def generate_scenarios(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {"name": "Base Case", "probability": 60, "description": "Fed maintains restrictive hold until inflation reaches 2.5%.", "outcome": "Soft Landing."},
            {"name": "Bull Case", "probability": 25, "description": "Rapid disinflation allows early Fed rate cuts.", "outcome": "Goldilocks Market Rally."},
            {"name": "Bear Case", "probability": 15, "description": "Inflation re-accelerates, forcing additional Fed rate hikes.", "outcome": "Hard Landing / Recession."}
        ]

    def get_time_horizons(self) -> TimeHorizons:
        return TimeHorizons(
            immediate="Algos re-price FOMC statement & rate decision.",
            short_term="Yield curve shifts based on press conference & Dot Plot.",
            medium_term="Policy transmission affects bank lending and corporate credit.",
            long_term="Terminal rate and neutral rate anchor macro equilibrium."
        )

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        data = self.ingest_indicators(context)
        snapshot: CentralBankSnapshot = data["snapshot"]

        surprise = self.analyze_surprise(data)
        history = self.analyze_historical_context(data)

        # Historical Pattern Engine
        env = MacroEnvironment(
            inflation_trend="HIGH",
            employment_trend="STRONG",
            gdp_growth="SLOWING",
            policy_stance="HAWKISH",
            market_regime="BEAR_MARKET",
            risk_sentiment="RISK_OFF",
            yield_structure="INVERTED",
            dollar_strength="STRONG"
        )
        historical_report = await self._historical_engine.analyze(env)

        bias, reasoning = self.evaluate_economic_impact(data, surprise, history)
        confidence = self.calculate_confidence(data)

        impacts = self.derive_asset_impacts(bias, data, surprise)
        risks = self.identify_risks(data)
        scenarios = self.generate_scenarios(data)
        horizons = self.get_time_horizons()

        reasoning_chain = [
            f"Central Bank Analysis: {snapshot.central_bank.value} Policy Rate at {snapshot.policy_rate}% (Neutral: {snapshot.neutral_rate}%).",
            f"Reaction Function Score: {snapshot.reaction_function_score}/100 -> {snapshot.voting_committee.committee_bias}.",
            f"Inflation Assessment: {snapshot.inflation_assessment}.",
            f"Employment Assessment: {snapshot.employment_assessment}.",
            f"Financial Conditions: {snapshot.financial_conditions}.",
            f"Active Constraints: {', '.join(snapshot.active_constraints)}.",
            f"Dot Plot Simulation: Median {snapshot.dot_plot.median_path} -> Expected {snapshot.dot_plot.expected_direction}.",
            f"Policy Transmission: {snapshot.transmission_stage}.",
            f"Primary Historical Mistake Analog: {snapshot.primary_historical_mistake}.",
            f"Policy Decision Rationale: {reasoning}"
        ]

        affected_assets = [i.asset_id for i in impacts]
        signals = [
            AnalysisSignal(
                department_id=self.department_id,
                direction=i.bias,
                asset_or_pair=i.asset_id,
                strength=0.9,
                conviction=confidence,
                rationale=i.reasoning,
            ) for i in impacts
        ]

        trace = ReasoningTrace(
            evidence_used=["Synthesized Inflation, Employment, Growth, and Financial Conditions into Central Bank Reaction Function."],
            rules_applied=[
                "Reaction Function Scoring Engine",
                "Policy Constraint Analysis",
                "Dot Plot Simulation",
                "Voting Committee Model",
                "Communication Credibility Analysis",
                "Policy Transmission Mechanism",
                "Market Pricing Divergence"
            ],
            ontology_relationships=[f"Central Bank policy impacts {', '.join(affected_assets)}"],
            department_findings=reasoning_chain,
            decision_step="CentralBankDepartment.analyze",
            confidence_calculation="Weighted score of evidence, communication credibility, and historical consistency.",
        )

        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="USD",
            confidence=confidence,
            priority=95,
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
                "central_bank_snapshot": snapshot.model_dump()
            }
        )
