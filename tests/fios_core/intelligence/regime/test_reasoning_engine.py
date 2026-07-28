from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.regime.models import MarketRegimeSnapshot
from core.intelligence.regime.reasoning_engine import RegimeReasoningEngine


def test_reasoning_engine():
    snapshot = MarketRegimeSnapshot(
        economic_regime="Expansion",
        inflation_regime="Moderate Inflation",
        monetary_regime="Neutral",
        liquidity_regime="Normal",
        risk_appetite_regime="Risk On",
        credit_regime="Normal Credit",
        volatility_regime="Low",
    )

    decisions = [
        DepartmentDecision(
            department_id="macro_gdp",
            department_name="GDP Department",
            department_weight=1.0,
            market_bias=SignalDirection.BULLISH,
            confidence=85.0,
            priority=80,
        )
    ]

    chain, graph = RegimeReasoningEngine.build_reasoning(snapshot, decisions)

    assert len(chain) == 2
    assert len(graph.nodes) == 2
    assert len(graph.edges) == 1
    assert graph.nodes[0].department == "macro_gdp"
