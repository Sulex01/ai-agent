"""Token bucket rate limiter for API data providers (Sprint 22)."""

from __future__ import annotations

import time
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class RateLimitExceeded(Exception):
    """Raised when rate limits are exceeded."""
    pass


class RateLimiter:
    """Thread-safe / Async token bucket rate limiter per provider."""

    def __init__(self, rate_per_sec: float = 5.0, max_tokens: float = 10.0) -> None:
        self.rate_per_sec = rate_per_sec
        self.max_tokens = max_tokens
        self.tokens = max_tokens
        self.last_refill = time.monotonic()

    def _refill(self) -> None:
        now = time.monotonic()
        delta = now - self.last_refill
        self.tokens = min(self.max_tokens, self.tokens + delta * self.rate_per_sec)
        self.last_refill = now

    def acquire(self, tokens: float = 1.0) -> bool:
        """Attempts to acquire tokens without blocking. Returns True if successful."""
        self._refill()
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False

    def wait_and_acquire(self, tokens: float = 1.0, max_wait_sec: float = 5.0) -> bool:
        """Blocks until tokens are available or max_wait_sec expires."""
        start = time.monotonic()
        while True:
            if self.acquire(tokens):
                return True
            if time.monotonic() - start > max_wait_sec:
                logger.warning(f"Rate limiter timed out after {max_wait_sec}s")
                raise RateLimitExceeded(f"Rate limiter timed out after {max_wait_sec}s")
            time.sleep(0.05)

    def wait(self, tokens: float = 1.0, max_wait_sec: float = 5.0) -> None:
        """Blocks until tokens are available or raises RateLimitExceeded."""
        self.wait_and_acquire(tokens, max_wait_sec)


class ProviderRateLimiterRegistry:
    """Registry managing rate limiters per provider."""

    def __init__(self) -> None:
        self._limiters: Dict[str, RateLimiter] = {}

    def get_limiter(self, provider_name: str, rate_per_sec: float = 5.0) -> RateLimiter:
        if provider_name not in self._limiters:
            self._limiters[provider_name] = RateLimiter(rate_per_sec=rate_per_sec)
        return self._limiters[provider_name]
