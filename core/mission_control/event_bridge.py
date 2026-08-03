"""Event Bridge — subscribes to InternalEventBus and routes intelligence updates."""

from __future__ import annotations

import logging
from typing import Any, Callable
from core.data.event_bus import InternalEventBus

logger = logging.getLogger(__name__)


class EventBridge:
    """Connects the Data Intelligence Event Bus to Mission Control state handlers."""

    def __init__(self, event_bus: InternalEventBus | None = None) -> None:
        self.event_bus = event_bus or InternalEventBus()
        self._handlers: list[Callable[[str, Any], None]] = []

    def register_handler(self, handler: Callable[[str, Any], None]) -> None:
        """Registers a callback handler for incoming event notifications."""
        self._handlers.append(handler)

    def subscribe_all(self, indicators: list[str] | None = None) -> None:
        """Subscribes to relevant topic keys on the InternalEventBus."""
        targets = indicators or [
            "CPI", "NFP", "FOMC", "GDP", "PCE", "PMI", "Retail_Sales",
            "InstitutionalDecision", "MarketExpectationReport",
            "MarketRegimeReport", "CrossAssetReport", "CalendarReport",
            "ValidationReport", "AlertEvent"
        ]

        for target in targets:
            self.event_bus.subscribe(target, self._on_event_received)
        logger.info(f"EventBridge subscribed to {len(targets)} event streams.")

    def _on_event_received(self, event: Any) -> None:
        """Internal callback when an event arrives on the bus."""
        event_type = getattr(event, "indicator", "GenericEvent")
        logger.info(f"EventBridge received event: {event_type}")

        for handler in self._handlers:
            try:
                handler(event_type, event)
            except Exception as e:
                logger.error(f"Error executing event handler for {event_type}: {e}")

    def dispatch(self, topic: str, payload: Any) -> None:
        """Manually dispatches an event (useful for historical replay and testing)."""
        logger.info(f"EventBridge manually dispatching topic: {topic}")
        for handler in self._handlers:
            try:
                handler(topic, payload)
            except Exception as e:
                logger.error(f"Error in manual dispatch for {topic}: {e}")
