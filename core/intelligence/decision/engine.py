"""Institutional Decision Engine — the apex brain of FIOS."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.decision.models import InstitutionalDecision, ExecutiveIntelligence
from core.intelligence.decision.conflict_engine import ConflictResolutionEngine
from core.intelligence.decision.consensus_engine import DecisionConsensusEngine
from core.intelligence.decision.conviction_engine import ConvictionEngine
from core.intelligence.decision.scenario_engine import ScenarioEngine
from core.intelligence.decision.risk_engine import DecisionRiskEngine
from core.intelligence.decision.timing_engine import TimingEngine
from core.intelligence.decision.recommendation_engine import RecommendationEngine
from core.intelligence.decision.portfolio_engine import PortfolioEngine
from core.intelligence.decision.capital_engine import CapitalEngine
from core.intelligence.decision.quality_engine import DecisionQualityEngine
from core.intelligence.decision.memory_engine import DecisionMemoryEngine
from core.intelligence.decision.playbook_engine import PlaybookEngine
from core.intelligence.decision.lifecycle_engine import LifecycleEngine
from core.intelligence.decision.scorecard_engine import ScorecardEngine
from core.intelligence.decision.reasoning_engine import ReasoningEngine
from core.intelligence.decision.confidence_engine import DecisionConfidenceEngine
from core.intelligence.decision.execution_engine import ExecutionEngine


class InstitutionalDecisionEngine:
    """The central brain of FIOS.

    Synthesizes Macro, Regime, Expectations, and Historical Context into
    a single InstitutionalDecision containing scenarios, risks, recommendations,
    portfolio construction, capital allocation, and an explainable reasoning graph.
    """

    def __init__(self) -> None:
        self.conflict_engine = ConflictResolutionEngine()
        self.consensus_engine = DecisionConsensusEngine()
        self.conviction_engine = ConvictionEngine()
        self.scenario_engine = ScenarioEngine()
        self.risk_engine = DecisionRiskEngine()
        self.recommendation_engine = RecommendationEngine()
        self.portfolio_engine = PortfolioEngine()
        self.capital_engine = CapitalEngine()
        self.quality_engine = DecisionQualityEngine()
        self.memory_engine = DecisionMemoryEngine()
        self.playbook_engine = PlaybookEngine()
        self.lifecycle_engine = LifecycleEngine()
        self.scorecard_engine = ScorecardEngine()
        self.reasoning_engine = ReasoningEngine()
        self.confidence_engine = DecisionConfidenceEngine()

    def process(
        self,
        decisions: list[DepartmentDecision],
        regime: str = "Expansion",
        regime_stability: float = 80.0,
        expectation_state: str = "Fully Priced",
        expectation_alignment: float = 75.0,
        historical_confidence: float = 80.0,
    ) -> InstitutionalDecision:
        """Process all upstream inputs into a definitive Institutional Decision."""
        
        # 1. Resolve conflicts and establish base consensus
        conflict = self.conflict_engine.resolve(decisions)
        
        # 2. Adjust confidence via confidence engine
        overall_confidence = self.confidence_engine.calculate_confidence(
            conflict_resolution=conflict,
            regime_stability=regime_stability,
            historical_confidence=historical_confidence
        )

        # 3. Calculate conviction (bet sizing)
        conviction = self.conviction_engine.calculate_conviction(
            decisions=decisions,
            confidence=overall_confidence,
            historical_similarity=historical_confidence,
            expectations_alignment=expectation_alignment,
            regime_stability=regime_stability
        )

        # 4. Generate scenarios and risks
        scenarios = self.scenario_engine.generate_scenarios(
            bias=conflict.resolved_bias,
            regime=regime,
            confidence=overall_confidence
        )
        risks = self.risk_engine.identify_risks(
            decisions=decisions,
            regime=regime,
            conflict_level=conflict.conflict_level
        )

        # 5. Get Playbook
        playbook = self.playbook_engine.get_playbook(regime=regime)

        # 6. Timing and Execution Signal
        execution_signal = ExecutionEngine.get_signal(
            conviction_score=conviction.conviction_score,
            conflict_level=conflict.conflict_level,
            expectation_state=expectation_state,
            regime=regime
        )

        # 7. Recommendations
        # Hardcode a target for now if not available
        target = "Broad Market"
        if decisions:
            target = decisions[0].bias_target or target
            
        recommendations, cross_asset = self.recommendation_engine.generate_recommendations(
            bias=conflict.resolved_bias,
            bias_target=target,
            conviction=conviction.conviction_score,
            regime=regime
        )

        # 8. Trade Lifecycle
        trade_lifecycles = []
        for rec in recommendations:
            lifecycle = self.lifecycle_engine.generate_lifecycle(
                recommendation=rec,
                conviction_score=conviction.conviction_score,
                bias=conflict.resolved_bias
            )
            trade_lifecycles.append(lifecycle)

        # 9. Portfolio and Capital Allocation
        portfolio = self.portfolio_engine.construct_portfolio(
            bias=conflict.resolved_bias,
            conviction=conviction,
            execution=execution_signal,
            regime=regime
        )
        capital = self.capital_engine.allocate_capital(
            conviction=conviction,
            conflict_level=conflict.conflict_level
        )

        # 10. Evaluate Quality & Create Scorecard
        grade = self.quality_engine.evaluate_quality(
            decisions=decisions,
            conflict_level=conflict.conflict_level,
            historical_support=historical_confidence,
            regime_stability=regime_stability,
            expectations_alignment=expectation_alignment
        )
        scorecard = self.scorecard_engine.generate_scorecard(decisions, grade.grade)

        # 11. Build Reasoning Graph
        reasoning_graph = self.reasoning_engine.build_graph(
            decisions=decisions,
            conflict=conflict,
            regime=regime
        )

        # 12. Record in Memory
        self.memory_engine.record_decision(
            bias=conflict.resolved_bias,
            confidence=overall_confidence,
            conviction=conviction.conviction_score,
            regime=regime
        )

        # 13. Create Executive Intelligence Summary
        executive = ExecutiveIntelligence(
            macro_bias=conflict.resolved_bias.value,
            confidence_pct=overall_confidence,
            conviction_pct=conviction.conviction_score,
            primary_driver=conflict.resolution_method,
            secondary_driver=f"Expectations: {expectation_state}",
            expected_duration=playbook.average_duration,
            historical_analog=f"{historical_confidence:.1f}% match to analog",
            best_trades=[rec.target for rec in recommendations],
            primary_risk=risks[0].risk_name if risks else "None identified",
            decision_grade=grade.grade
        )

        # Extract meta-lists
        supporting = [d.department_id for d in decisions if d.market_bias == conflict.resolved_bias]
        top_opps = playbook.typical_winners
        highest_risks = [r.risk_name for r in risks if r.severity in ["Critical", "High"]]
        catalysts = scenarios[0].catalysts if scenarios else []
        invalidations = recommendations[0].invalidation_conditions if recommendations else []
        holding_period = recommendations[0].time_horizon if recommendations else "N/A"

        return InstitutionalDecision(
            executive_bias=conflict.resolved_bias,
            bias_target=target,
            confidence=overall_confidence,
            conviction=conviction,
            portfolio=portfolio,
            capital=capital,
            grade=grade,
            scorecard=scorecard,
            executive=executive,
            scenarios=scenarios,
            risks=risks,
            execution_signal=execution_signal,
            recommendations=recommendations,
            cross_asset=cross_asset,
            trade_lifecycle=trade_lifecycles,
            conflict_resolution=conflict,
            reasoning_graph=reasoning_graph,
            playbook=playbook,
            supporting_departments=supporting,
            top_opportunities=top_opps,
            highest_risks=highest_risks,
            key_catalysts=catalysts,
            invalidation_conditions=invalidations,
            expected_holding_period=holding_period
        )
