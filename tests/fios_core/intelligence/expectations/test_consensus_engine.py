from core.intelligence.expectations.consensus_engine import ConsensusEngine


def test_consensus_engine_aggregation():
    estimates = [3.1, 3.2, 3.2, 3.3, 3.4]
    profile = ConsensusEngine.analyze_consensus(
        forecast_median=3.2,
        previous_value=3.0,
        estimates=estimates,
    )

    assert profile.forecast_median == 3.2
    assert profile.highest_estimate == 3.4
    assert profile.lowest_estimate == 3.1
    assert profile.consensus_quality in ["Strong Consensus", "Weak Consensus"]
