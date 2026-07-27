from tools.quant_engine import quant_engine


def test_ewma():
    prices = [100, 101, 102, 104, 106, 108, 110, 111, 113, 115,
              117, 119, 121, 122, 124, 126, 127, 128, 130, 132]
    result = quant_engine.ewma(prices)
    assert result is not None
    assert result > 100


def test_z_score():
    prices = [100, 101, 102, 104, 106, 108, 110, 111, 113, 115,
              117, 119, 121, 122, 124, 126, 127, 128, 130, 132]
    result = quant_engine.z_score(prices)
    assert result is not None
