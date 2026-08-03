"""Internal Event Bus — Pub/Sub mechanism."""

from __future__ import annotations

import logging
from typing import Callable, Any
from core.data.models import ReleaseEvent

logger = logging.getLogger(__name__)


class InternalEventBus:
    """Manages subscriptions and distributes events across the system."""

    def __init__(self) -> None:
        # Maps indicator string to a list of callback functions
        self._subscribers: dict[str, list[Callable[[ReleaseEvent], Any]]] = {}

    def subscribe(self, indicator: str, callback: Callable[[ReleaseEvent], Any]) -> None:
        if indicator not in self._subscribers:
            self._subscribers[indicator] = []
        self._subscribers[indicator].append(callback)

    def publish(self, event: ReleaseEvent) -> None:
        logger.info(f"Publishing event for {event.indicator}: {event.state.value}")
        callbacks = self._subscribers.get(event.indicator, [])
        for callback in callbacks:
            try:
                callback(event)
            except Exception as e:
                logger.error(f"Error in subscriber callback for {event.indicator}: {e}")
