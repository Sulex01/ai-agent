"""Provider Health Monitor."""

from __future__ import annotations

from core.data.adapters.base import BaseDataAdapter
from core.data.models import ProviderHealth


class ProviderHealthMonitor:
    """Tracks the status of all configured adapters."""

    def __init__(self, adapters: list[BaseDataAdapter]) -> None:
        self.adapters = adapters

    def check_all(self) -> dict[str, ProviderHealth]:
        health_status = {}
        for adapter in self.adapters:
            try:
                status = adapter.health_check()
                health_status[adapter.provider_name] = status
            except Exception as e:
                health_status[adapter.provider_name] = ProviderHealth(
                    provider_name=adapter.provider_name,
                    status="Offline",
                    latency_ms=0.0,
                    error_message=str(e)
                )
        return health_status
