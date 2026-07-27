import pytest
from core.intelligence.context.models import IntelligenceContext, MarketSnapshotSummary
from core.intelligence.macro.departments.inflation import InflationDepartment
from core.intelligence.macro.departments.employment import EmploymentDepartment


@pytest.fixture
def empty_context():
    return IntelligenceContext(
        query="What is the macro outlook?",
        market=MarketSnapshotSummary()
    )


@pytest.mark.asyncio
async def test_inflation_department_execution(empty_context):
    dept = InflationDepartment()
    
    decision = await dept.analyze(empty_context)
    
    assert decision.department_id == "macro_inflation"
    assert len(decision.reasoning_chain) > 0
    assert len(decision.affected_assets) > 0
    assert decision.reasoning_trace is not None
    assert decision.time_horizons is not None
    assert "USD" in decision.affected_assets


@pytest.mark.asyncio
async def test_employment_department_execution(empty_context):
    dept = EmploymentDepartment()
    
    decision = await dept.analyze(empty_context)
    
    assert decision.department_id == "macro_employment"
    assert len(decision.reasoning_chain) > 0
    assert len(decision.affected_assets) > 0
    assert decision.reasoning_trace is not None
    assert decision.time_horizons is not None
