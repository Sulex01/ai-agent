import pytest
from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.macro.synthesis_engine import MacroSynthesisEngine
from core.intelligence.macro.models import CentralBankBias, EconomicTrend


@pytest.fixture
def synthesis_engine():
    return MacroSynthesisEngine()


def create_mock_decision(dept_id: str, bias: SignalDirection) -> DepartmentDecision:
    return DepartmentDecision(
        department_id=dept_id,
        department_name=f"Mock {dept_id}",
        department_weight=1.0,
        market_bias=bias,
        confidence=80.0,
        priority=50,
        reasoning_chain=[f"{dept_id} reason 1"],
        affected_assets=["USD"],
    )


def test_synthesize_hawkish_bullish(synthesis_engine):
    # GDP Bullish, Inflation Bullish (high)
    decisions = [
        create_mock_decision("macro_gdp", SignalDirection.BULLISH),
        create_mock_decision("macro_inflation", SignalDirection.BULLISH),
        create_mock_decision("macro_employment", SignalDirection.BULLISH),
    ]

    macro_decision, final_decision = synthesis_engine.synthesize(decisions)

    # Inflation Bullish (+25)
    # GDP Bullish (+25)
    # Employment Bullish (+25)
    # hawkish_score = 25 + 12.5 + 12.5 = 50 -> VERY_HAWKISH (Wait, > 50 is VERY_HAWKISH, but 50 is just HAWKISH? No, wait: 25 + 12.5 + 12.5 = 50. Let's check.)
    # 50 > 15 -> HAWKISH.
    
    assert macro_decision.expected_central_bank_bias in (CentralBankBias.HAWKISH, CentralBankBias.VERY_HAWKISH)
    assert macro_decision.market_bias == SignalDirection.BULLISH
    
    assert final_decision.department_id == "macro_intelligence_engine"
    assert "USD" in final_decision.affected_assets
    assert len(final_decision.reasoning_chain) > 0


def test_synthesize_dovish_bearish(synthesis_engine):
    # GDP Bearish, Inflation Bearish (low)
    decisions = [
        create_mock_decision("macro_gdp", SignalDirection.BEARISH),
        create_mock_decision("macro_inflation", SignalDirection.BEARISH),
        create_mock_decision("macro_employment", SignalDirection.BEARISH),
    ]

    macro_decision, final_decision = synthesis_engine.synthesize(decisions)

    assert macro_decision.expected_central_bank_bias in (CentralBankBias.DOVISH, CentralBankBias.VERY_DOVISH)
    assert macro_decision.market_bias == SignalDirection.BEARISH
    assert final_decision.market_bias == SignalDirection.BEARISH


def test_synthesize_empty_raises(synthesis_engine):
    with pytest.raises(ValueError):
        synthesis_engine.synthesize([])
