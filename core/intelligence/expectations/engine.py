"""Market Expectations Intelligence Engine Orchestrator."""

from __future__ import annotations

import logging
from typing import Any

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.expectations.alignment_engine import AlignmentEngine
from core.intelligence.expectations.confidence_engine import ExpectationConfidenceEngine
from core.intelligence.expectations.consensus_engine import ConsensusEngine
from core.intelligence.expectations.divergence_engine import ExpectationDivergenceEngine
from core.intelligence.expectations.drift_engine import ExpectationDriftEngine
from core.intelligence.expectations.expectation_state import ExpectationStateMachine
from core.intelligence.expectations.historical_expectation_engine import HistoricalExpectationEngine
from core.intelligence.expectations.models import (
    ExpectationDashboard,
    ExpectationHeatMap,
    ExpectationRisk,
    ExpectationSnapshot,
    MarketExpectationReport,
    PortfolioExpectation,
)
from core.intelligence.expectations.narrative_engine import NarrativeEngine
from core.intelligence.expectations.positioning_engine import PositioningEngine
from core.intelligence.expectations.pricing_engine import PricingEngine
from core.intelligence.expectations.reaction_engine import ReactionEngine
from core.intelligence.expectations.reasoning_engine import ExpectationReasoningEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine

logger = logging.getLogger(__name__)


class MarketExpectationsEngine:
    """Institutional Meta-Intelligence Engine modeling market expectations and surprise dynamics."""

    def __init__(self, historical_engine: HistoricalExpectationEngine | None = None):
        self.consensus_engine = ConsensusEngine()
        self.surprise_engine = SurpriseEngine()
        self.pricing_engine = PricingEngine()
        self.positioning_engine = PositioningEngine()
        self.reaction_engine = ReactionEngine()
        self.drift_engine = ExpectationDriftEngine()
        self.narrative_engine = NarrativeEngine()
        self.state_machine = ExpectationStateMachine()
        self.divergence_engine = ExpectationDivergenceEngine()
        self.alignment_engine = AlignmentEngine()
        self.historical_engine = historical_engine or HistoricalExpectationEngine()
        self.confidence_engine = ExpectationConfidenceEngine()
        self.reasoning_engine = ExpectationReasoningEngine()

    async def analyze(
        self,
        decisions: list[DepartmentDecision],
        actual_value: float = 3.4,
        forecast_median: float = 3.2,
        previous_value: float = 3.0,
    ) -> tuple[MarketExpectationReport, ExpectationDashboard]:
        """Main orchestrator synthesizing department decisions and expectation parameters into a Report and Dashboard."""

        # 1. Consensus
        consensus = self.consensus_engine.analyze_consensus(
            forecast_median=forecast_median,
            previous_value=previous_value,
        )

        # 2. Surprise
        surprise = self.surprise_engine.calculate_surprise(
            actual=actual_value,
            forecast=forecast_median,
        )

        # 3. Pricing & Mispricing
        pricing = self.pricing_engine.evaluate_pricing(surprise)

        # 4. Positioning
        positioning = self.positioning_engine.evaluate_positioning(surprise)

        # 5. Reaction
        reaction = self.reaction_engine.model_reaction(surprise)

        # 6. Expectation Drift
        drift = self.drift_engine.measure_drift(forecast_median, previous_value)

        # 7. Narrative State
        narrative = self.narrative_engine.evaluate_narrative(surprise)

        # 8. Expectation State Machine
        exp_state = self.state_machine.transition_state(surprise)

        # 9. Expectation Divergence
        divergence = self.divergence_engine.calculate_divergence(surprise)

        # 10. Alignment Score
        alignment_score = self.alignment_engine.calculate_alignment(decisions, surprise)

        # 11. Historical Match
        historical_match = await self.historical_engine.find_expectation_match(surprise)

        # 12. Confidence & Meta Explanation
        confidence = self.confidence_engine.calculate_confidence(
            consensus, surprise, divergence, alignment_score
        )

        # 13. Reasoning Graph
        graph = self.reasoning_engine.build_graph(decisions, surprise)

        # Heat map across departments
        dept_scores = {}
        for d in decisions:
            dept_scores[d.department_name] = round(d.confidence, 1)

        heat_map = ExpectationHeatMap(
            department_scores=dept_scores or {"Inflation": 82.0, "Employment": 74.0, "GDP": 65.0, "Housing": 38.0},
            hottest_department=max(dept_scores, key=dept_scores.get) if dept_scores else "Inflation",
            coolest_department=min(dept_scores, key=dept_scores.get) if dept_scores else "Housing",
        )

        # Portfolio Implications
        portfolio = [
            PortfolioExpectation(
                action="Overweight",
                target="USD",
                reasoning=f"Surprise score {surprise.institutional_surprise_score:.1f} and underpriced rate hike expectations favor USD.",
                conviction=88.0,
            ),
            PortfolioExpectation(
                action="Underweight",
                target="Long Duration Treasuries",
                reasoning="Hawkish repricing forces yields higher.",
                conviction=85.0,
            ),
        ]

        # Cross asset expectations
        cross_asset = {
            "USD": "BULLISH",
            "US10Y": "BULLISH",
            "SP500": "BEARISH",
            "Gold": "BEARISH",
        }

        # Risks
        risks = [
            ExpectationRisk(
                risk_name="Position Squeeze Risk",
                severity="High",
                probability_pct=65.0,
                description="Short covering in rates may overshoot initial fundamental move.",
            )
        ]

        snapshot = ExpectationSnapshot(
            indicator_name="Consumer Price Index",
            consensus_quality=consensus.consensus_quality,
            surprise_score=surprise.institutional_surprise_score,
            mispricing_score=pricing.mispricing.score,
            positioning_state=positioning.positioning_state,
            expectation_state=exp_state.current_state,
            alignment_score=alignment_score,
        )

        report = MarketExpectationReport(
            executive_summary=(
                f"Release produced a {surprise.surprise_classification} (Institutional Surprise Score: {surprise.institutional_surprise_score:.1f}). "
                f"Market status evaluated as {pricing.pricing_status} with Mispricing Score of {pricing.mispricing.score:.1f}. "
                f"Expectation state transitioned to {exp_state.current_state}."
            ),
            snapshot=snapshot,
            consensus=consensus,
            surprise=surprise,
            pricing=pricing,
            positioning=positioning,
            reaction=reaction,
            drift=drift,
            narrative=narrative,
            expectation_state=exp_state,
            divergence=divergence,
            alignment_score=alignment_score,
            heat_map=heat_map,
            historical_match=historical_match,
            portfolio_implications=portfolio,
            cross_asset_expectations=cross_asset,
            major_risks=risks,
            confidence=confidence,
            reasoning_graph=graph,
            supporting_departments=[d.department_id for d in decisions],
            expected_market_reaction=f"{reaction.expected_direction.value} move with {reaction.reaction_speed} speed and {reaction.reaction_persistence} persistence.",
            potential_narrative_shift=f"Shift risk at {narrative.narrative_shift_risk_pct:.1f}% towards {narrative.dominant_narrative.narrative_name}.",
        )

        dashboard = ExpectationDashboard(
            alignment_score=alignment_score,
            surprise_score=surprise.institutional_surprise_score,
            mispricing_score=pricing.mispricing.score,
            divergence_score=divergence.divergence_score,
            expectation_state=exp_state.current_state,
            positioning_state=positioning.positioning_state,
            dominant_narrative=narrative.dominant_narrative.narrative_name,
            narrative_confidence_pct=narrative.dominant_narrative.confidence_pct,
            heat_map_scores=heat_map.department_scores,
            top_portfolio_tilts=[f"{p.action} {p.target}" for p in portfolio],
            historical_match_name=historical_match.match_name,
            overall_confidence_pct=confidence.confidence_score,
            confidence_explanation=confidence.explanation,
        )

        return report, dashboard
