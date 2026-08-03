"""Intelligent Data Collector — manages adapter invocation."""

from __future__ import annotations

import logging
from core.data.adapters.base import BaseDataAdapter
from core.data.models import CanonicalMarketData

logger = logging.getLogger(__name__)


from core.data.event_bus import InternalEventBus
from core.data.models import ReleaseEvent, ReleaseState, ReleasePriority

class IntelligentDataCollector:
    """Understands update frequencies and delegates to adapters at the right time."""

    def __init__(self, adapters: list[BaseDataAdapter], event_bus: InternalEventBus | None = None) -> None:
        self.adapters = {adapter.provider_name: adapter for adapter in adapters}
        self.event_bus = event_bus

    def collect(self, indicator: str, provider_name: str) -> CanonicalMarketData | None:
        """Fetches and normalizes data using the specified adapter."""
        if provider_name not in self.adapters:
            logger.error(f"Unknown provider: {provider_name}")
            return None

        adapter = self.adapters[provider_name]
        try:
            raw_data = adapter.fetch(indicator)
            canonical = adapter.normalize(raw_data)
            
            # Emit to event bus
            if self.event_bus:
                event = ReleaseEvent(
                    event_id=canonical.id,
                    indicator=canonical.indicator,
                    priority=ReleasePriority.MEDIUM,
                    state=ReleaseState.COMPLETED if hasattr(ReleaseState, "COMPLETED") else ReleaseState.RELEASED,
                    data=canonical,
                    message=f"Collected {canonical.indicator} from {provider_name}"
                )
                self.event_bus.publish(event)
                
            return canonical
        except Exception as e:
            logger.error(f"Failed to collect {indicator} from {provider_name}: {e}")
            return None
