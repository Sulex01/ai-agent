"""Monitoring Engine — system-level tracking of all data operations."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from core.data.models import ProviderHealth

logger = logging.getLogger(__name__)


class MonitoringEngine:
    """Captures operational metrics across the entire data platform."""

    def __init__(self) -> None:
        self._events: list[dict] = []

    def record_event(self, event_type: str, indicator: str, provider: str, latency_ms: float) -> None:
        self._events.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "type": event_type,
            "indicator": indicator,
            "provider": provider,
            "latency_ms": latency_ms,
        })
        logger.debug(f"[Monitor] {event_type} | {indicator} | {provider} | {latency_ms:.1f}ms")

    def get_average_latency(self) -> float:
        if not self._events:
            return 0.0
        return sum(e["latency_ms"] for e in self._events) / len(self._events)

    def get_summary(self) -> dict:
        return {
            "total_events": len(self._events),
            "average_latency_ms": round(self.get_average_latency(), 2),
        }
