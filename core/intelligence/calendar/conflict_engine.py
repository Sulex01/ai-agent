"""Calendar Conflict Engine — detects high-impact events in close proximity."""

from __future__ import annotations

from datetime import datetime, timedelta
from core.intelligence.calendar.models import (
    EconomicEvent,
    CalendarConflict,
    EventImportanceLevel,
)
from core.intelligence.calendar.importance_engine import EventImportanceEngine


class CalendarConflictEngine:
    """Detects when multiple high-impact events cluster within a short window."""

    def __init__(self, window_minutes: int = 90) -> None:
        self.window_minutes = window_minutes

    def detect(self, events: list[EconomicEvent]) -> list[CalendarConflict]:
        """
        Finds sets of events that fall within `window_minutes` of each other
        and at least one has MEDIUM+ importance.
        """
        conflicts: list[CalendarConflict] = []
        sorted_events = sorted(events, key=lambda e: e.scheduled_time)
        used: set[int] = set()

        for i, anchor in enumerate(sorted_events):
            if i in used:
                continue

            group = [anchor]
            window_end = anchor.scheduled_time + timedelta(minutes=self.window_minutes)

            for j, candidate in enumerate(sorted_events):
                if j <= i or j in used:
                    continue
                if candidate.scheduled_time <= window_end:
                    group.append(candidate)
                    used.add(j)

            if len(group) < 2:
                continue

            importance_levels = [
                EventImportanceEngine.score(e.indicator).level
                for e in group
            ]

            level_rank = {
                EventImportanceLevel.CRITICAL: 4,
                EventImportanceLevel.HIGH: 3,
                EventImportanceLevel.MEDIUM: 2,
                EventImportanceLevel.LOW: 1,
            }
            max_level = max(importance_levels, key=lambda lvl: level_rank[lvl])

            # Only raise conflict for MEDIUM or above
            if level_rank[max_level] < 2:
                continue

            names = [e.indicator for e in group]
            conflict = CalendarConflict(
                events=names,
                window_minutes=self.window_minutes,
                max_importance_level=max_level,
                warning_message=(
                    f"⚠️ CONFLICT: {len(names)} events within {self.window_minutes} minutes — "
                    f"{', '.join(names)}. "
                    f"Maximum importance: {max_level.value}. "
                    "Increased uncertainty; cross-event volatility expected."
                ),
            )
            conflicts.append(conflict)

        return conflicts
