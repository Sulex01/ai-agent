from core.intelligence.expectations.pricing_engine import PricingEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_pricing_engine():
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)
    assessment = PricingEngine.evaluate_pricing(surprise)

    assert assessment.pricing_status == "Completely Unexpected"
    assert assessment.mispricing.score == 95.0
    assert assessment.mispricing.label == "Massively Underpriced"
