from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.expectations.alignment_engine import AlignmentEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_alignment_engine():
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

    score = AlignmentEngine.calculate_alignment(decisions, surprise)
    assert score >= 80.0
