import pytest
from core.data.adapters import (
    FredAdapter,
    BlsAdapter,
    BeaAdapter,
    FederalReserveAdapter,
    YahooFinanceAdapter
)
from core.data.resilience import RateLimiter, RetryHandler

def test_fred_adapter_initialization():
    adapter = FredAdapter()
    assert adapter.provider_name == "FredAdapter"
    assert hasattr(adapter, "rate_limiter")
    assert hasattr(adapter, "retry_handler")

def test_bls_adapter_initialization():
    adapter = BlsAdapter()
    assert adapter.provider_name == "BlsAdapter"

def test_bea_adapter_initialization():
    adapter = BeaAdapter()
    assert adapter.provider_name == "BeaAdapter"

def test_rate_limiter_initialization():
    limiter = RateLimiter(rate_per_sec=10)
    assert limiter.rate_per_sec == 10

def test_retry_handler_initialization():
    handler = RetryHandler(max_retries=2)
    assert handler.max_retries == 2
