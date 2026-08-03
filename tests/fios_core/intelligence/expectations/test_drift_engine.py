from core.intelligence.expectations.drift_engine import ExpectationDriftEngine


def test_drift_engine():
    drift = ExpectationDriftEngine.measure_drift(forecast_median=3.5, previous_value=3.0, drift_1w=0.4)

    assert drift.drift_since_previous == 0.5
    assert drift.drift_direction == "Expectations Rising"
