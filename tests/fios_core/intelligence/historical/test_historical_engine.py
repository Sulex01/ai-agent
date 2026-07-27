import pytest
from datetime import datetime, timezone

from core.intelligence.historical.models import (
    AnalogCategory,
    MacroEnvironment,
)
from core.intelligence.historical.pattern_store import MockHistoricalKnowledgeStore
from core.intelligence.historical.engine import HistoricalPatternEngine


@pytest.fixture
def engine():
    return HistoricalPatternEngine(MockHistoricalKnowledgeStore())


@pytest.fixture
def current_environment_2026():
    # Matches the 2022 analog very closely
    return MacroEnvironment(
        inflation_trend="ACCELERATING",
        employment_trend="STRONG",
        gdp_growth="SLOWING",
        policy_stance="HAWKISH",
        market_regime="BEAR_MARKET",
        risk_sentiment="RISK_OFF",
        yield_structure="BEAR_FLATTENING",
        dollar_strength="STRONG",
    )


@pytest.fixture
def current_environment_2026_divergent():
    # Matches 2018 Goldilocks but with key divergences
    return MacroEnvironment(
        inflation_trend="STABLE",
        employment_trend="WEAK",  # Divergence from 2018 (which was STRONG)
        gdp_growth="ACCELERATING",
        policy_stance="GRADUAL_HIKING",
        market_regime="BULL_MARKET",
        risk_sentiment="RISK_ON",
        yield_structure="BEAR_FLATTENING",
        dollar_strength="WEAK",
    )


@pytest.mark.asyncio
async def test_historical_engine_pipeline(engine, current_environment_2026):
    report = await engine.analyze(current_environment_2026)
    
    # Assert Primary Analog matched
    assert report.primary_analog is not None
    assert report.primary_analog.event.event_id == "CPI_JUNE_2022"
    
    # Assert similarity score is 1.0 (100% exact match)
    assert report.primary_analog.similarity_score == 1.0
    
    # No divergences on an exact match
    assert len(report.primary_analog.divergences) == 0
    
    # Assert Contradictory Analogs exist (2011 and 2018 have scores < 0.50 against 2026)
    assert len(report.contradictory_analogs) == 2
    
    # Outcome Confidence should be computed
    assert report.outcome_confidence.overall_confidence > 0.0
    assert report.outcome_confidence.sample_size == 3
    
    # Timeline should exist
    assert len(report.timeline.events_in_order) == 3
    
    # Win rates and avg reactions
    assert "USD" in report.average_asset_reactions
    assert "USD" in report.win_rates


@pytest.mark.asyncio
async def test_historical_engine_divergence(engine, current_environment_2026_divergent):
    report = await engine.analyze(current_environment_2026_divergent)
    
    # The 2018 event should be the closest match, but not 100%
    primary = report.primary_analog
    if primary is None:
        # If it dropped to supporting due to low score, check supporting
        assert len(report.supporting_analogs) > 0
        best_match = report.supporting_analogs[0]
    else:
        best_match = primary

    assert best_match.event.event_id == "CPI_JAN_2018"
    assert best_match.similarity_score < 1.0
    
    # There should be exactly one explicit divergence detected (employment_trend)
    assert len(best_match.divergences) == 1
    assert best_match.divergences[0].factor == "Employment Trend"
    assert best_match.divergences[0].current_value == "WEAK"
    assert best_match.divergences[0].historical_value == "STRONG"


def test_similarity_partial_match(engine):
    env1 = MacroEnvironment(
        inflation_trend="STABLE",
        employment_trend="STRONG",
        gdp_growth="SLOWING",
        policy_stance="HAWKISH",
        market_regime="BULL_MARKET",
        risk_sentiment="RISK_ON",
        yield_structure="NORMAL",
        dollar_strength="WEAK",
    )
    env2 = MacroEnvironment(
        inflation_trend="ACCELERATING",  # Partial match to STABLE
        employment_trend="STRONG",
        gdp_growth="SLOWING",
        policy_stance="GRADUAL_HIKING",  # Partial match to HAWKISH
        market_regime="BULL_MARKET",
        risk_sentiment="RISK_ON",
        yield_structure="NORMAL",
        dollar_strength="WEAK",
    )
    
    score = engine._matcher._analog_engine.compute_match_quality(env1, env2)
    assert 0.5 < score < 1.0  # It's a high score, but heavily penalised by partials


def test_confidence_engine(engine):
    from core.intelligence.historical.confidence import ConfidenceEngine
    from core.intelligence.historical.models import HistoricalAnalog, AnalogCategory, HistoricalEvent, HistoricalLesson, InstitutionalPlaybook
    
    ce = ConfidenceEngine()
    
    # Mocking two analogs with contradictory USD outcomes
    ev1 = HistoricalEvent(
        event_id="1", date=datetime.now(timezone.utc), name="1",
        environment=MacroEnvironment(
            inflation_trend="A", employment_trend="A", gdp_growth="A", policy_stance="A",
            market_regime="A", risk_sentiment="A", yield_structure="A", dollar_strength="A"
        ),
        lesson=HistoricalLesson(what_happened="A", why_it_happened="A", key_takeaway="A"),
        playbook=InstitutionalPlaybook(duration_stance="A", currency_stance="A", equity_style="A", commodity_stance="A", key_trades=[]),
        asset_reactions={"USD": 5.0} # Positive
    )
    ev2 = HistoricalEvent(
        event_id="2", date=datetime.now(timezone.utc), name="2",
        environment=ev1.environment, lesson=ev1.lesson, playbook=ev1.playbook,
        asset_reactions={"USD": -5.0} # Negative (Contradictory)
    )
    
    a1 = HistoricalAnalog(event=ev1, category=AnalogCategory.PRIMARY, similarity_score=0.9, match_quality=0.9, divergences=[])
    a2 = HistoricalAnalog(event=ev2, category=AnalogCategory.SUPPORTING, similarity_score=0.8, match_quality=0.8, divergences=[])
    
    conf = ce.calculate_confidence(a1, [a1, a2], "USD")
    
    # 1 positive, 1 negative -> Consistency is 0.5 (Neutral)
    assert conf.outcome_consistency_score == 0.5
    # Match quality 0.9 * 0.4 + 0.5 * 0.4 + (2/5)*0.2 = 0.36 + 0.2 + 0.08 = 0.64
    assert abs(conf.overall_confidence - 0.64) < 0.01
