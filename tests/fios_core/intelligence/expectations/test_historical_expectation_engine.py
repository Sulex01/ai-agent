import pytest
from core.intelligence.expectations.historical_expectation_engine import HistoricalExpectationEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


@pytest.mark.asyncio
async def test_historical_expectation_engine():
    engine = HistoricalExpectationEngine()
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)

    match = await engine.find_expectation_match(surprise)

    assert match.match_name == "June 2022 CPI Beat"
    assert match.similarity_pct >= 85.0
    assert match.confidence >= 80.0
