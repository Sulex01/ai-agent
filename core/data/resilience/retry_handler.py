"""Exponential backoff and retry handler for API data providers (Sprint 22)."""

from __future__ import annotations

import time
import random
import logging
from typing import Callable, Any, Type, Tuple, Optional

logger = logging.getLogger(__name__)


class RetryHandler:
    """Handles automatic retries with exponential backoff and jitter."""

    def __init__(
        self,
        max_retries: int = 3,
        base_delay_sec: float = 1.0,
        max_delay_sec: float = 30.0,
        retryable_exceptions: Tuple[Type[Exception], ...] = (Exception,),
    ) -> None:
        self.max_retries = max_retries
        self.base_delay_sec = base_delay_sec
        self.max_delay_sec = max_delay_sec
        self.retryable_exceptions = retryable_exceptions

    def execute(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        """Executes a function with retry logic."""
        retries = 0
        while True:
            try:
                return func(*args, **kwargs)
            except self.retryable_exceptions as e:
                retries += 1
                if retries > self.max_retries:
                    logger.error(f"Max retries ({self.max_retries}) exceeded for {func.__name__}: {e}")
                    raise

                delay = self._calculate_delay(retries)
                logger.warning(f"Retry {retries}/{self.max_retries} for {func.__name__} after {delay:.2f}s due to: {e}")
                time.sleep(delay)
            except Exception as e:
                # Unhandled exception, raise immediately
                logger.error(f"Non-retryable error in {func.__name__}: {e}")
                raise

    def _calculate_delay(self, retry_count: int) -> float:
        """Calculates exponential backoff with jitter."""
        # Exponential backoff
        delay = self.base_delay_sec * (2 ** (retry_count - 1))
        # Cap at max_delay
        delay = min(delay, self.max_delay_sec)
        # Add jitter (0 to 100% of delay)
        jitter = random.uniform(0, delay)
        # Combine (average delay is 1.5x of the calculated backoff, but more distributed)
        # Standard jitter is just replacing the value with a random value up to the delay
        return random.uniform(0, delay)
