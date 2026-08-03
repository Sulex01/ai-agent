from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_surprise_engine_zscore_and_score():
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2, historical_std_dev=0.5)

    assert surprise.absolute_surprise == 1.0
    assert surprise.standardized_surprise_zscore == 2.0
    assert surprise.institutional_surprise_score == 90.0
    assert surprise.surprise_classification == "Extreme Upside Surprise"
    assert surprise.unexpectedness_tier == "Extremely Unexpected"
