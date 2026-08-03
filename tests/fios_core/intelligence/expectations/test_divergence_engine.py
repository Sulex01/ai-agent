from core.intelligence.expectations.divergence_engine import ExpectationDivergenceEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_divergence_engine():
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)
    div = ExpectationDivergenceEngine.calculate_divergence(surprise)

    assert div.divergence_score >= 40.0
    assert div.divergence_tier in ["Moderate Divergence", "Extreme Divergence"]
