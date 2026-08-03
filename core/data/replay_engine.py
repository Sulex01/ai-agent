"""Replay Engine — replay any historical period exactly as FIOS experienced it."""

from __future__ import annotations

import logging
from datetime import datetime
from core.data.models import CanonicalMarketData, ReleaseEvent, ReleaseState, ReleasePriority
from core.data.event_bus import InternalEventBus
from core.data.priority_system import PrioritySystem
import uuid

logger = logging.getLogger(__name__)


class HistoricalReplayEngine:
    """
    Replays historical data periods in chronological order,
    simulating the exact conditions FIOS would have experienced.
    """

    def __init__(self, event_bus: InternalEventBus) -> None:
        self.event_bus = event_bus
        self.priority_system = PrioritySystem()
        self._replay_sessions: list[dict] = []

    def load_period(self, name: str, records: list[CanonicalMarketData]) -> None:
        """Load a named historical period for replay."""
        # Sort by release time to ensure correct chronological order
        sorted_records = sorted(records, key=lambda r: r.release_time)
        self._replay_sessions.append({
            "name": name,
            "records": sorted_records,
        })
        logger.info(f"Loaded replay session '{name}' with {len(sorted_records)} records.")

    def replay(self, session_name: str) -> list[ReleaseEvent]:
        """Replays a named session, publishing events in chronological order."""
        session = next((s for s in self._replay_sessions if s["name"] == session_name), None)
        if not session:
            raise ValueError(f"Replay session '{session_name}' not found.")

        events_published: list[ReleaseEvent] = []
        logger.info(f"Starting replay: {session_name}")

        for record in session["records"]:
            priority = self.priority_system.get_priority(record.indicator)
            event = ReleaseEvent(
                event_id=uuid.uuid4(),
                indicator=record.indicator,
                priority=priority,
                state=ReleaseState.RELEASED,
                data=record,
                message=f"[REPLAY] {record.indicator} @ {record.release_time.isoformat()} | actual={record.actual}",
            )
            self.event_bus.publish(event)
            events_published.append(event)

        logger.info(f"Replay '{session_name}' complete. Published {len(events_published)} events.")
        return events_published
