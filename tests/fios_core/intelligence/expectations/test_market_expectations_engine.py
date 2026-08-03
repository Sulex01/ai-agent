import pytest
from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.expectations.engine import MarketExpectationsEngine


@pytest.mark.asyncio
async def test_market_expectations_engine_full_lifecycle():
    engine = MarketExpectationsEngine()

    decisions = [
        DepartmentDecision(
            department_id="macro_inflation",
            department_name="Inflation Department",
            department_weight=1.0,
            market_bias=SignalDirection.BULLISH,
            confidence=85.0,
            priority=80,
            narrative="High Inflation Persistent",
        ),
        DepartmentDecision(
            department_id="macro_gdp",
            department_name="GDP Department",
            department_weight=1.0,
            market_bias=SignalDirection.BULLISH,
            confidence=80.0,
            priority=80,
            narrative="Growth resilient",
        ),
    ]

    report, dashboard = await engine.analyze(
        decisions=decisions,
        actual_value=3.6,
        forecast_median=3.2,
        previous_value=3.0,
    )

    # Test Report
    assert report.surprise.institutional_surprise_score > 50.0
    assert report.pricing.mispricing.score >= 50.0
    assert report.expectation_state.current_state in ["Repricing", "Underpriced", "Building"]
    assert report.alignment_score > 0
    assert len(report.reasoning_graph.nodes) > 0

    # Test Dashboard Contract
    assert dashboard.surprise_score == report.surprise.institutional_surprise_score
    assert dashboard.mispricing_score == report.pricing.mispricing.score
    assert dashboard.historical_match_name == report.historical_match.match_name
    assert dashboard.overall_confidence_pct > 0
