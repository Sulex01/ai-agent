"""Macro Synthesis Engine.

Merges the outputs of all specialist macro departments (Inflation, GDP, Employment, etc.)
into a single unified Institutional MacroDecision and a final DepartmentDecision.
"""

from __future__ import annotations

import logging

from core.intelligence.analysis.result import (
    AnalysisRisk,
    AnalysisSignal,
    DepartmentDecision,
    ReasoningTrace,
    SignalDirection,
    TimeHorizons,
)
from core.intelligence.domain_engine.base import BaseSynthesisEngine

from .models import (
    CentralBankBias,
    EconomicTrend,
    MacroDecision,
    MacroScenario,
)

logger = logging.getLogger(__name__)


class MacroSynthesisEngine(BaseSynthesisEngine[MacroDecision]):
    """Synthesizes specialist macro decisions into a unified domain view.

    Produces both the `MacroDecision` (internal strong-typed model) and the
    `DepartmentDecision` (the contract for the Institutional Decision Engine).
    """

    def synthesize(
        self,
        specialist_decisions: list[DepartmentDecision],
    ) -> tuple[MacroDecision, DepartmentDecision]:
        """Merge all specialist outputs."""
        if not specialist_decisions:
            raise ValueError("Cannot synthesize empty specialist decisions.")

        # 1. Aggregate scores and metadata
        growth_score = 0
        inflation_score = 0
        employment_score = 0
        demand_score = 0
        business_score = 0
        trade_score = 0

        contributing_departments: list[str] = []
        all_signals: list[AnalysisSignal] = []
        all_risks: list[AnalysisRisk] = []
        all_reasoning: list[str] = []
        all_assets: set[str] = set()
        total_confidence = 0.0

        for d in specialist_decisions:
            contributing_departments.append(d.department_id)
            all_signals.extend(d.signals)
            all_risks.extend(d.risks)
            total_confidence += d.confidence
            
            if d.reasoning_chain:
                all_reasoning.extend(d.reasoning_chain)
            if d.affected_assets:
                all_assets.update(d.affected_assets)

            # Route scores based on department id
            if "gdp" in d.department_id.lower():
                # Bullish GDP is positive growth
                growth_score += 25 if d.market_bias == SignalDirection.BULLISH else -25 if d.market_bias == SignalDirection.BEARISH else 0
            elif "inflation" in d.department_id.lower():
                # Bullish inflation means higher inflation pressure
                inflation_score += 25 if d.market_bias == SignalDirection.BULLISH else -25 if d.market_bias == SignalDirection.BEARISH else 0
            elif "employment" in d.department_id.lower():
                employment_score += 25 if d.market_bias == SignalDirection.BULLISH else -25 if d.market_bias == SignalDirection.BEARISH else 0
            elif "retail" in d.department_id.lower() or "consumer" in d.department_id.lower():
                demand_score += 15 if d.market_bias == SignalDirection.BULLISH else -15 if d.market_bias == SignalDirection.BEARISH else 0
            elif "pmi" in d.department_id.lower() or "manufacturing" in d.department_id.lower():
                business_score += 15 if d.market_bias == SignalDirection.BULLISH else -15 if d.market_bias == SignalDirection.BEARISH else 0
            elif "trade" in d.department_id.lower():
                trade_score += 10 if d.market_bias == SignalDirection.BULLISH else -10 if d.market_bias == SignalDirection.BEARISH else 0

        avg_confidence = total_confidence / len(specialist_decisions)

        # 2. Derive overall metrics
        overall_health = (growth_score + employment_score + demand_score + business_score + trade_score) - abs(inflation_score)
        
        # Clamp health to [-100, 100]
        overall_health = max(-100, min(100, overall_health))

        # Determine Trend
        if overall_health > 40:
            trend = EconomicTrend.ACCELERATING
        elif overall_health < -40:
            trend = EconomicTrend.CONTRACTING
        elif -15 <= overall_health <= 15:
            trend = EconomicTrend.STABLE
        elif overall_health > 0:
            trend = EconomicTrend.MIXED
        else:
            trend = EconomicTrend.DECELERATING

        # Determine CB Bias (Simplified deterministic logic: high inflation & growth = hawkish)
        hawkish_score = inflation_score + (growth_score * 0.5) + (employment_score * 0.5)
        if hawkish_score > 50:
            cb_bias = CentralBankBias.VERY_HAWKISH
        elif hawkish_score > 15:
            cb_bias = CentralBankBias.HAWKISH
        elif hawkish_score < -50:
            cb_bias = CentralBankBias.VERY_DOVISH
        elif hawkish_score < -15:
            cb_bias = CentralBankBias.DOVISH
        else:
            cb_bias = CentralBankBias.NEUTRAL

        # Determine Market Bias (USD proxy)
        if cb_bias in (CentralBankBias.HAWKISH, CentralBankBias.VERY_HAWKISH):
            market_bias = SignalDirection.BULLISH
        elif cb_bias in (CentralBankBias.DOVISH, CentralBankBias.VERY_DOVISH):
            market_bias = SignalDirection.BEARISH
        else:
            market_bias = SignalDirection.NEUTRAL

        # 3. Scenario Analysis
        base_scenario = MacroScenario(
            name="Base Case",
            probability_pct=60,
            description=f"Current trend continues: {trend.value.lower()}.",
            expected_outcome=f"Central Bank remains {cb_bias.value.lower()}.",
        )
        bull_scenario = MacroScenario(
            name="Bull Case",
            probability_pct=25,
            description="Growth accelerates while inflation normalizes.",
            expected_outcome="Risk assets rally, USD moderates.",
        )
        bear_scenario = MacroScenario(
            name="Bear Case",
            probability_pct=15,
            description="Inflation remains sticky or growth contracts sharply.",
            expected_outcome="Stagflation risks rise, USD acts as safe haven.",
        )

        macro_decision = MacroDecision(
            growth_score=growth_score,
            inflation_score=inflation_score,
            employment_score=employment_score,
            demand_score=demand_score,
            business_score=business_score,
            trade_score=trade_score,
            overall_economic_health=overall_health,
            economic_outlook=trend,
            expected_central_bank_bias=cb_bias,
            market_bias=market_bias,
            confidence=avg_confidence,
            executive_summary=f"Synthesized macro view: {trend.value}, CB Bias: {cb_bias.value}",
            contributing_departments=contributing_departments,
            top_signals=all_signals,
            major_risks=all_risks,
            scenarios=[base_scenario, bull_scenario, bear_scenario],
        )

        # 4. Construct the Institutional Output (DepartmentDecision)
        reasoning_trace = ReasoningTrace(
            evidence_used=[f"Aggregated {len(specialist_decisions)} specialist decisions."],
            rules_applied=[f"Calculated hawkish score: {hawkish_score}"],
            decision_step="MacroSynthesisEngine.synthesize",
            confidence_calculation="Average of specialist confidences",
        )

        time_horizons = TimeHorizons(
            immediate=f"Market prices in {cb_bias.value} CB stance.",
            short_term=f"Assets track {trend.value} growth expectations.",
            medium_term="Policy divergence drives structural flows.",
            long_term="Macro cycle shift determines asset class winners."
        )

        # Deduplicate and sort reasoning/assets
        final_reasoning = list(dict.fromkeys(all_reasoning))
        final_assets = sorted(list(all_assets))

        final_decision = DepartmentDecision(
            department_id="macro_intelligence_engine",
            department_name="Macro Intelligence Engine",
            department_weight=0.95,
            market_bias=market_bias,
            bias_target="USD",
            confidence=avg_confidence,
            priority=95,
            narrative=macro_decision.executive_summary,
            signals=all_signals,
            risks=all_risks,
            reasoning_chain=final_reasoning,
            affected_assets=final_assets,
            time_horizons=time_horizons,
            reasoning_trace=reasoning_trace,
        )

        return macro_decision, final_decision
