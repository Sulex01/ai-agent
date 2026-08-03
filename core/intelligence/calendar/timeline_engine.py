"""Event Timeline Engine — tracks the deterministic lifecycle of a release."""

from __future__ import annotations

from uuid import UUID
from core.intelligence.calendar.models import EventTimeline, EventTimelineStage
from core.intelligence.calendar.exceptions import InvalidEventTransitionError


# Valid forward transitions
_VALID_TRANSITIONS: dict[EventTimelineStage, EventTimelineStage] = {
    EventTimelineStage.T_MINUS_7D:    EventTimelineStage.T_MINUS_3D,
    EventTimelineStage.T_MINUS_3D:    EventTimelineStage.T_MINUS_24H,
    EventTimelineStage.T_MINUS_24H:   EventTimelineStage.T_MINUS_1H,
    EventTimelineStage.T_MINUS_1H:    EventTimelineStage.RELEASED,
    EventTimelineStage.RELEASED:       EventTimelineStage.POST_ANALYSIS,
    EventTimelineStage.POST_ANALYSIS:  EventTimelineStage.ARCHIVED,
}


class EventTimelineEngine:
    """Manages the deterministic lifecycle stages of an economic event."""

    def __init__(self) -> None:
        self._timelines: dict[UUID, EventTimeline] = {}

    def initialize(self, timeline: EventTimeline) -> EventTimeline:
        """Register a new event timeline starting at T-7 Days."""
        init = EventTimeline(
            event_id=timeline.event_id,
            indicator=timeline.indicator,
            current_stage=EventTimelineStage.T_MINUS_7D,
            stage_history=[EventTimelineStage.T_MINUS_7D.value],
            scheduled_release=timeline.scheduled_release,
            actual_release=None,
        )
        self._timelines[init.event_id] = init
        return init

    def advance(self, event_id: UUID) -> EventTimeline:
        """Advances an event to the next valid stage."""
        if event_id not in self._timelines:
            raise InvalidEventTransitionError(f"Timeline {event_id} not found.")

        current = self._timelines[event_id]
        next_stage = _VALID_TRANSITIONS.get(current.current_stage)

        if next_stage is None:
            raise InvalidEventTransitionError(
                f"Event {current.indicator} is already at final stage: {current.current_stage.value}"
            )

        updated_history = list(current.stage_history) + [next_stage.value]
        updated = current.model_copy(update={
            "current_stage": next_stage,
            "stage_history": updated_history,
        })
        self._timelines[event_id] = updated
        return updated

    def get(self, event_id: UUID) -> EventTimeline | None:
        return self._timelines.get(event_id)
