"""Event Clustering Engine — classifies weekly macro event density."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from core.intelligence.calendar.models import (
    EconomicEvent,
    EventCluster,
    EventImportanceLevel,
    WeekType,
)
from core.intelligence.calendar.importance_engine import EventImportanceEngine

_DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class EventClusteringEngine:
    """Classifies the macro volatility profile of an entire calendar week."""

    @staticmethod
    def classify(events: list[EconomicEvent], week_label: str) -> EventCluster:
        by_day: dict[str, list[str]] = defaultdict(list)
        critical, high, medium, low = 0, 0, 0, 0

        for event in events:
            day_name = _DAY_NAMES[event.scheduled_time.weekday()]
            by_day[day_name].append(event.indicator)

            level = EventImportanceEngine.score(event.indicator).level
            if level == EventImportanceLevel.CRITICAL:
                critical += 1
            elif level == EventImportanceLevel.HIGH:
                high += 1
            elif level == EventImportanceLevel.MEDIUM:
                medium += 1
            else:
                low += 1

        # Classify week type
        if critical >= 2 or (critical >= 1 and high >= 2):
            week_type = WeekType.HIGH_VOLATILITY
            summary = (
                f"🔴 HIGH VOLATILITY WEEK — {critical} critical + {high} high-importance events. "
                "Expect elevated cross-asset volatility and possible regime shifts."
            )
        elif critical == 1 or high >= 2:
            week_type = WeekType.MEDIUM_VOLATILITY
            summary = (
                f"🟡 MEDIUM VOLATILITY WEEK — {critical} critical + {high} high-importance events. "
                "Moderate market sensitivity expected."
            )
        elif high == 1 or medium >= 2:
            week_type = WeekType.LOW_VOLATILITY
            summary = (
                f"🟢 LOW VOLATILITY WEEK — {medium} medium-importance events. "
                "Range-bound trading likely."
            )
        else:
            week_type = WeekType.QUIET
            summary = "⚪ QUIET WEEK — No major economic releases scheduled."

        return EventCluster(
            week_label=week_label,
            week_type=week_type,
            events_by_day=dict(by_day),
            total_critical=critical,
            total_high=high,
            total_medium=medium,
            total_low=low,
            summary=summary,
        )
