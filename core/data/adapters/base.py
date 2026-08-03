"""Base interface for all Universal Data Adapters (CTO Upgrade 1)."""

from __future__ import annotations

import abc
from core.data.models import CanonicalMarketData, ProviderHealth


from core.data.resilience import RateLimiter, RetryHandler

class BaseDataAdapter(abc.ABC):
    """Universal interface for all external data providers."""

    def __init__(self) -> None:
        self.provider_name = self.__class__.__name__
        self.rate_limiter = RateLimiter(rate_per_sec=2.0)
        self.retry_handler = RetryHandler(max_retries=3)

    @abc.abstractmethod
    def connect(self) -> None:
        """Establish connection or authenticate with the provider."""
        pass

    @abc.abstractmethod
    def fetch(self, indicator: str, **kwargs) -> dict:
        """Fetch raw data payload from the provider."""
        pass

    @abc.abstractmethod
    def normalize(self, raw_data: dict) -> CanonicalMarketData:
        """Convert raw provider payload into the CanonicalMarketData object."""
        pass

    @abc.abstractmethod
    def validate(self, data: CanonicalMarketData) -> bool:
        """Validate the canonical data meets baseline requirements."""
        pass

    @abc.abstractmethod
    def health_check(self) -> ProviderHealth:
        """Return the current status of this provider."""
        pass

    @abc.abstractmethod
    def disconnect(self) -> None:
        """Close connections cleanly."""
        pass
