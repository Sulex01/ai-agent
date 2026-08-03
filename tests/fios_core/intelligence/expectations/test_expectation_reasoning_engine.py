from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.expectations.reasoning_engine import ExpectationReasoningEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_expectation_reasoning_engine():
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)
    decisions = [
        DepartmentDecision(
            department_id="macro_inflation",
            department_name="Inflation",
            department_weight=1.0,
            market_bias=SignalDirection.BULLISH,
            confidence=85.0,
            priority=80,
        )
    ]

    graph = ExpectationReasoningEngine.build_graph(decisions, surprise)

    assert len(graph.nodes) == 4
    assert len(graph.edges) == 3
    assert graph.nodes[0].department == "expectations_consensus"
