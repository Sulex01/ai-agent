"""Event Scheduler — emits notifications for upcoming releases."""

from __future__ import annotations

import logging
from datetime import datetime
from core.data.models import ReleaseEvent, ReleasePriority, ReleaseState
from core.data.priority_system import PrioritySystem
import uuid

logger = logging.getLogger(__name__)


class EventScheduler:
    """Manages the macro calendar and schedules upcoming releases."""

    def __init__(self) -> None:
        self.priority_system = PrioritySystem()

    def schedule_event(self, indicator: str, expected_time: datetime) -> ReleaseEvent:
        """Schedules a new event in the system."""
        priority = self.priority_system.get_priority(indicator)
        
        event = ReleaseEvent(
            event_id=uuid.uuid4(),
            indicator=indicator,
            priority=priority,
            state=ReleaseState.SCHEDULED,
            message=f"{indicator} scheduled for {expected_time.isoformat()}"
        )
        logger.info(f"Scheduled {event.priority.value} priority event for {indicator}.")
        return event
