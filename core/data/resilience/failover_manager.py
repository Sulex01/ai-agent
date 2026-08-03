"""Failover manager for data providers (Sprint 22)."""

from __future__ import annotations

import logging
from typing import Callable, Any, List, Optional, Tuple, Type
from .health_monitor import HealthMonitor

logger = logging.getLogger(__name__)


class FailoverManager:
    """Manages fallback mechanisms when a primary data provider fails."""

    def __init__(self, health_monitor: HealthMonitor) -> None:
        self.health_monitor = health_monitor

    def execute_with_failover(
        self,
        operations: List[Tuple[str, Callable[..., Any], Tuple[Any, ...], dict[str, Any]]],
        catch_exceptions: Tuple[Type[Exception], ...] = (Exception,)
    ) -> Any:
        """
        Executes a sequence of operations until one succeeds.
        
        Args:
            operations: List of tuples containing (provider_name, func, args, kwargs)
            catch_exceptions: Tuple of exceptions to catch and trigger failover
            
        Returns:
            The result of the first successful operation
            
        Raises:
            Exception: If all providers fail or are unusable
        """
        errors = []
        
        for provider_name, func, args, kwargs in operations:
            if not self.health_monitor.is_provider_usable(provider_name):
                logger.debug(f"Skipping provider {provider_name} as it is marked unhealthy")
                continue
                
            logger.debug(f"Attempting operation with provider: {provider_name}")
            try:
                result = func(*args, **kwargs)
                self.health_monitor.record_success(provider_name)
                if errors:
                    logger.info(f"Operation succeeded with fallback provider {provider_name}")
                return result
            except catch_exceptions as e:
                logger.warning(f"Provider {provider_name} failed: {e}")
                self.health_monitor.record_failure(provider_name)
                errors.append(f"{provider_name}: {e}")
            except Exception as e:
                # Unexpected exception, record failure but don't failover if not in catch_exceptions
                self.health_monitor.record_failure(provider_name)
                logger.error(f"Unexpected error in provider {provider_name}: {e}")
                raise
                
        # If we got here, all providers failed
        error_msg = f"All providers failed. Errors: {'; '.join(errors)}"
        logger.error(error_msg)
        raise RuntimeError(error_msg)
