from core.intelligence.expectations.confidence_engine import ExpectationConfidenceEngine
from core.intelligence.expectations.consensus_engine import ConsensusEngine
from core.intelligence.expectations.divergence_engine import ExpectationDivergenceEngine
from core.intelligence.expectations.surprise_engine import SurpriseEngine


def test_expectation_confidence_engine():
    consensus = ConsensusEngine.analyze_consensus(3.2, 3.0)
    surprise = SurpriseEngine.calculate_surprise(actual=4.2, forecast=3.2)
    div = ExpectationDivergenceEngine.calculate_divergence(surprise)

    conf = ExpectationConfidenceEngine.calculate_confidence(consensus, surprise, div, alignment_score=85.0)

    assert conf.confidence_score > 50.0
    assert len(conf.explanation) > 0
