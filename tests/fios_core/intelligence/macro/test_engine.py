import pytest
from core.intelligence.context.models import IntelligenceContext, MarketSnapshotSummary
from core.intelligence.macro.engine import MacroIntelligenceEngine


@pytest.fixture
def empty_context():
    return IntelligenceContext(
        query="What is the macro outlook?",
        market=MarketSnapshotSummary()
    )


@pytest.mark.asyncio
async def test_macro_engine_execution(empty_context):
    engine = MacroIntelligenceEngine()
    
    decision = await engine.analyze(empty_context)
    
    assert decision.department_id == "macro_intelligence_engine"
    assert decision.department_name == "Macro Intelligence Engine"
    
    # We expect 9 specialists to run and provide their chains
    assert len(decision.reasoning_chain) > 0
    assert len(decision.affected_assets) > 0
    assert decision.reasoning_trace is not None
    assert decision.time_horizons is not None
