"""Data Provider Health Monitor (Sprint 22)."""

from __future__ import annotations

import time
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ProviderHealthStatus:
    """Status of a specific data provider."""
    provider_name: str
    is_healthy: bool = True
    error_count: int = 0
    last_error_time: float = 0.0
    last_success_time: float = 0.0
    consecutive_failures: int = 0
    history: List[bool] = field(default_factory=list)  # True for success, False for failure


class HealthMonitor:
    """Monitors the health of data providers and determines if they should be used."""

    def __init__(self, failure_threshold: int = 5, recovery_timeout_sec: float = 300.0) -> None:
        """
        Args:
            failure_threshold: Number of consecutive failures before marking as unhealthy.
            recovery_timeout_sec: Time in seconds before an unhealthy provider is given another chance.
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout_sec = recovery_timeout_sec
        self._statuses: Dict[str, ProviderHealthStatus] = {}

    def _get_status(self, provider_name: str) -> ProviderHealthStatus:
        if provider_name not in self._statuses:
            self._statuses[provider_name] = ProviderHealthStatus(provider_name=provider_name)
        return self._statuses[provider_name]

    def record_success(self, provider_name: str) -> None:
        """Records a successful operation for a provider."""
        status = self._get_status(provider_name)
        status.last_success_time = time.time()
        status.consecutive_failures = 0
        if not status.is_healthy:
            logger.info(f"Provider {provider_name} recovered and is now marked healthy.")
            status.is_healthy = True
        status.history.append(True)
        if len(status.history) > 100:
            status.history.pop(0)

    def record_failure(self, provider_name: str) -> None:
        """Records a failed operation for a provider."""
        status = self._get_status(provider_name)
        status.error_count += 1
        status.consecutive_failures += 1
        status.last_error_time = time.time()
        status.history.append(False)
        if len(status.history) > 100:
            status.history.pop(0)

        if status.is_healthy and status.consecutive_failures >= self.failure_threshold:
            logger.warning(
                f"Provider {provider_name} exceeded failure threshold ({self.failure_threshold}). Marking as unhealthy."
            )
            status.is_healthy = False

    def is_provider_usable(self, provider_name: str) -> bool:
        """Determines if a provider is currently usable (healthy or in recovery testing)."""
        status = self._get_status(provider_name)
        
        if status.is_healthy:
            return True
            
        # Check if enough time has passed to retry an unhealthy provider
        time_since_error = time.time() - status.last_error_time
        if time_since_error >= self.recovery_timeout_sec:
            logger.info(f"Provider {provider_name} recovery timeout reached. Allowing test request.")
            return True
            
        return False

    def get_provider_status(self, provider_name: str) -> Dict[str, Any]:
        """Gets the current status metrics for a provider."""
        status = self._get_status(provider_name)
        success_rate = 0.0
        if status.history:
            success_rate = sum(status.history) / len(status.history)
            
        return {
            "is_healthy": status.is_healthy,
            "error_count": status.error_count,
            "consecutive_failures": status.consecutive_failures,
            "success_rate": success_rate,
            "time_since_last_success": time.time() - status.last_success_time if status.last_success_time else None,
            "time_since_last_error": time.time() - status.last_error_time if status.last_error_time else None,
        }
