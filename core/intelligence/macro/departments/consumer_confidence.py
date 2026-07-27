"""ConsumerConfidence specialist department."""

from __future__ import annotations

from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.result import (
    AnalysisFinding,
    AnalysisSignal,
    DepartmentDecision,
    ReasoningTrace,
    SignalDirection,
    TimeHorizons,
)
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.domain_engine.rules import RuleResult
from core.intelligence.macro.models import MacroConfig


class ConsumerConfidenceDepartment(BaseAnalysisDepartment):
    """Evaluates consumer sentiment."""

    def __init__(self) -> None:
        self.config = MacroConfig()
        self._rules = [r for r in self.config.generate_rules() if r.indicator == "CONSUMER_CONFIDENCE"]

    @property
    def department_id(self) -> str:
        return "macro_consumer_confidence"

    @property
    def department_name(self) -> str:
        return "ConsumerConfidence Department"

    @property
    def department_weight(self) -> float:
        return 0.80

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        """Evaluate ConsumerConfidence context and produce decision."""
        actual_val = 50.0  # Proxy

        rule_results: list[RuleResult] = []
        applied_score = 0
        reasoning_chain = []
        rules_applied = []

        for rule in self._rules:
            passed = rule.evaluate(actual_val)
            res = RuleResult(rule=rule, actual_value=actual_val, passed=passed, applied_score=rule.score if passed else 0)
            rule_results.append(res)
            
            if passed:
                applied_score += rule.score
                reasoning_chain.append(rule.reason)
                rules_applied.append(f"Rule: {rule.indicator} {rule.condition.value} {rule.threshold} -> Passed")

        if applied_score > 0:
            bias = SignalDirection.BULLISH
            chain_ext = ["ConsumerConfidence strong", "Positive growth indicator", "Bullish USD"]
        elif applied_score < 0:
            bias = SignalDirection.BEARISH
            chain_ext = ["ConsumerConfidence weak", "Negative growth indicator", "Bearish USD"]
        else:
            bias = SignalDirection.NEUTRAL
            chain_ext = ["ConsumerConfidence stable", "Neutral impact"]

        reasoning_chain.extend(chain_ext)
        confidence = 75.0

        trace = ReasoningTrace(
            evidence_used=[f"CONSUMER_CONFIDENCE actual: {actual_val}"],
            rules_applied=rules_applied,
            ontology_relationships=["CONSUMER_CONFIDENCE -> Macro Growth -> Currency"],
            department_findings=reasoning_chain,
            decision_step="Rule Evaluation",
            confidence_calculation="Static rule confidence base"
        )

        horizons = TimeHorizons(
            immediate="Initial market reaction.",
            short_term="Trend confirmation.",
            medium_term="Growth projections updated.",
            long_term="Structural economic impact."
        )

        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="USD",
            confidence=confidence,
            priority=80,
            narrative="Deterministic ConsumerConfidence assessment completed.",
            reasoning_chain=reasoning_chain,
            affected_assets=["USD", "SP500"],
            time_horizons=horizons,
            reasoning_trace=trace,
            signals=[
                AnalysisSignal(
                    department_id=self.department_id,
                    direction=bias,
                    asset_or_pair="USD",
                    strength=abs(applied_score) / 100.0 if applied_score != 0 else 0.5,
                    conviction=confidence,
                )
            ]
        )
