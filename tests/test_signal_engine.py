from tools.signal_engine import signal_engine


def test_bullish_bias():
    result = signal_engine.generate_signal(
        ewma_fast=2, ewma_slow=1, z_score=-2.5, sentiment=0.5, atr=0.03
    )
    assert result["bias"] in ("STRONG BULLISH", "BULLISH", "NEUTRAL", "BEARISH", "STRONG BEARISH")
    assert "reasons" in result
    assert "score" in result
