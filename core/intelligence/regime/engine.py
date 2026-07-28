"""Market Regime Intelligence Engine Orchestrator."""

from __future__ import annotations

import logging
from typing import Any

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.regime.classifier import MacroRegimeClassifier
from core.intelligence.regime.confidence_engine import RegimeConfidenceEngine, RegimeHealthEngine
from core.intelligence.regime.cross_asset_engine import CrossAssetEngine
from core.intelligence.regime.forecast_engine import RegimeForecastEngine
from core.intelligence.regime.historical_regime_engine import HistoricalRegimeEngine
from core.intelligence.regime.memory import RegimeMemoryEngine
from core.intelligence.regime.models import (
    MarketRegimeDashboard,
    MarketRegimeReport,
    RegimeMemory,
    RegimeRisk,
    RegimeTimeline,
    RegimeTimelineStep,
)
from core.intelligence.regime.portfolio_engine import PortfolioEngine
from core.intelligence.regime.probability_engine import RegimeProbabilityEngine
from core.intelligence.regime.reasoning_engine import RegimeReasoningEngine
from core.intelligence.regime.transition_engine import RegimeTransitionEngine

logger = logging.getLogger(__name__)


class MarketRegimeEngine:
    """Institutional Meta-Intelligence Engine that synthesizes Department Decisions into unified MarketRegimeReports."""

    def __init__(self, historical_engine: HistoricalRegimeEngine | None = None):
        self.classifier = MacroRegimeClassifier()
        self.forecast_engine = RegimeForecastEngine()
        self.probability_engine = RegimeProbabilityEngine()
        self.transition_engine = RegimeTransitionEngine()
        self.historical_engine = historical_engine or HistoricalRegimeEngine()
        self.cross_asset_engine = CrossAssetEngine()
        self.portfolio_engine = PortfolioEngine()
        self.confidence_engine = RegimeConfidenceEngine()
        self.health_engine = RegimeHealthEngine()
        self.reasoning_engine = RegimeReasoningEngine()
        self.memory_engine = RegimeMemoryEngine()

    async def analyze(
        self,
        decisions: list[DepartmentDecision],
        previous_memory: RegimeMemory | None = None,
    ) -> tuple[MarketRegimeReport, MarketRegimeDashboard]:
        """Main orchestrator synthesizing department decisions into a MarketRegimeReport and MarketRegimeDashboard."""

        # 1. Classify multi-dimensional snapshot
        snapshot = self.classifier.classify(decisions)

        # 2. Process memory & trajectory
        memory = self.memory_engine.process_memory(
            current_regime=snapshot.economic_regime,
            previous_memory=previous_memory,
        )

        # 3. Forecast next regime
        forecast = self.forecast_engine.forecast(snapshot, decisions)

        # 4. Probability distribution
        probabilities = self.probability_engine.calculate_probabilities(snapshot, decisions)

        # 5. Transition modeling
        transition = self.transition_engine.evaluate_transition(snapshot, forecast, decisions)

        # 6. Historical analog
        historical_match, similarity, lesson = await self.historical_engine.find_analog(snapshot)

        # 7. Cross-asset expectations
        expectations = self.cross_asset_engine.generate_expectations(snapshot)

        # 8. Portfolio implications
        portfolio_tilts = self.portfolio_engine.generate_implications(snapshot)

        # 9. Stability & Confidence calculation
        stability, conf_explanation = self.confidence_engine.calculate_stability(snapshot, decisions)

        # 10. Macro Health Score
        health = self.health_engine.calculate_health(snapshot, decisions)

        # 11. Reasoning chain & graph
        reasoning_chain, reasoning_graph = self.reasoning_engine.build_reasoning(snapshot, decisions)

        # 12. Timeline
        timeline_steps = [
            RegimeTimelineStep(period="Previous", regime_name=memory.previous_regime, status="Historical"),
            RegimeTimelineStep(period="Today", regime_name=snapshot.economic_regime, status="Active"),
            RegimeTimelineStep(period="Projected", regime_name=forecast.next_regime, status="Projected"),
        ]
        timeline = RegimeTimeline(steps=timeline_steps)

        # Risks
        risks = [
            RegimeRisk(
                risk_name=f"{snapshot.monetary_regime} Persistence",
                severity="High",
                probability_pct=65.0,
                mitigation_strategy="Maintain defensive portfolio allocation and overweight cash.",
            )
        ]

        supporting_depts = [d.department_id for d in decisions]

        # Construct MarketRegimeReport
        report = MarketRegimeReport(
            executive_summary=(
                f"Macro environment classified as {snapshot.economic_regime} ({snapshot.monetary_regime}). "
                f"Macro Health Score is {health.health_score} ({health.health_label}). "
                f"Historical Analog matches {historical_match} ({similarity}% similarity)."
            ),
            current_regime=snapshot.economic_regime,
            regime_snapshot=snapshot,
            regime_probabilities=probabilities,
            forecast=forecast,
            transition=transition,
            memory=memory,
            stability=stability,
            health=health,
            historical_analog=f"{historical_match} ({similarity}% similarity) - {lesson}",
            cross_asset_expectations=expectations,
            portfolio_implications=portfolio_tilts,
            major_risks=risks,
            confidence_explanation=conf_explanation,
            reasoning_chain=reasoning_chain,
            reasoning_graph=reasoning_graph,
            timeline=timeline,
            supporting_departments=supporting_depts,
            expected_duration=forecast.expected_duration,
            previous_regime=memory.previous_regime,
            potential_next_regime=forecast.next_regime,
        )

        # Construct MarketRegimeDashboard for Mission Control
        dashboard = MarketRegimeDashboard(
            health_score=health.health_score,
            health_label=health.health_label,
            stability_score=stability.stability_score,
            transition_risk_pct=stability.transition_risk_pct,
            current_regime=snapshot.economic_regime,
            previous_regime=memory.previous_regime,
            next_regime=forecast.next_regime,
            forecast_probability_pct=forecast.probability_pct,
            cross_asset_biases={e.asset_symbol: e.bias.value for e in expectations},
            top_portfolio_tilts=[f"{p.action} {p.target}" for p in portfolio_tilts],
            overall_confidence=stability.confidence_score,
            historical_match_name=historical_match,
            timeline=[{"period": s.period, "regime": s.regime_name, "status": s.status} for s in timeline_steps],
        )

        return report, dashboard
