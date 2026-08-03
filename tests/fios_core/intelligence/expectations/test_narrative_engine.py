from core.intelligence.expectations.narrative_engine import NarrativeEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_narrative_engine():
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)
    narrative = NarrativeEngine.evaluate_narrative(surprise)

    assert narrative.dominant_narrative.narrative_name == "Inflation"
    assert narrative.dominant_narrative.confidence_pct == 88.0
    assert narrative.dominant_narrative.fragility == "Low"
