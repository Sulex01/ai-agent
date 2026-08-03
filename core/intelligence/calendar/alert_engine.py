"""Event Alert Engine — generates institutional alerts before and after releases."""

from __future__ import annotations

from core.intelligence.calendar.models import (
    EventAlert,
    EventImportance,
    EventImportanceLevel,
    EventTimelineStage,
    AlertSeverity,
)
from core.intelligence.calendar.dependency_engine import EventDependencyEngine


def _level_to_severity(level: EventImportanceLevel) -> AlertSeverity:
    return {
        EventImportanceLevel.CRITICAL: AlertSeverity.CRITICAL,
        EventImportanceLevel.HIGH:     AlertSeverity.HIGH,
        EventImportanceLevel.MEDIUM:   AlertSeverity.MEDIUM,
        EventImportanceLevel.LOW:      AlertSeverity.INFO,
    }[level]


class EventAlertEngine:
    """Produces institutional alerts across the event timeline lifecycle."""

    @staticmethod
    def generate(
        importance: EventImportance,
        stage: EventTimelineStage,
    ) -> EventAlert:
        severity = _level_to_severity(importance.level)
        dep = EventDependencyEngine.get_dependency(importance.indicator)

        _stage_messages: dict[EventTimelineStage, str] = {
            EventTimelineStage.T_MINUS_7D: (
                f"📅 [{importance.indicator}] Scheduled in 7 days. "
                f"Importance: {importance.level.value}. Begin monitoring."
            ),
            EventTimelineStage.T_MINUS_3D: (
                f"🔔 [{importance.indicator}] 3 days to release. "
                f"Positioning review recommended. Risk: {importance.level.value}."
            ),
            EventTimelineStage.T_MINUS_24H: (
                f"⚠️  [{importance.indicator}] 24 hours to release. "
                f"Activate pre-release intelligence protocols."
            ),
            EventTimelineStage.T_MINUS_1H: (
                f"🚨 [{importance.indicator}] 1 HOUR TO RELEASE. "
                f"All departments on standby. Expected volatility: {importance.level.value}."
            ),
            EventTimelineStage.RELEASED: (
                f"📢 [{importance.indicator}] DATA RELEASED. "
                f"Triggering downstream analysis pipeline."
            ),
            EventTimelineStage.POST_ANALYSIS: (
                f"✅ [{importance.indicator}] Post-release analysis complete. "
                f"Archiving event data."
            ),
            EventTimelineStage.ARCHIVED: (
                f"📦 [{importance.indicator}] Archived. "
                f"Data available in historical replay engine."
            ),
        }

        _stage_actions: dict[EventTimelineStage, str] = {
            EventTimelineStage.T_MINUS_7D:   "Monitor positioning and consensus drift.",
            EventTimelineStage.T_MINUS_3D:   "Review historical analogs; update scenario probabilities.",
            EventTimelineStage.T_MINUS_24H:  "Finalize scenario analysis; brief all departments.",
            EventTimelineStage.T_MINUS_1H:   "Enter monitoring mode; set volatility alerts.",
            EventTimelineStage.RELEASED:     "Run full intelligence pipeline immediately.",
            EventTimelineStage.POST_ANALYSIS:"Update historical database and validation records.",
            EventTimelineStage.ARCHIVED:     "No action required.",
        }

        return EventAlert(
            indicator=importance.indicator,
            severity=severity,
            timeline_stage=stage,
            message=_stage_messages.get(stage, f"[{importance.indicator}] Stage update: {stage.value}"),
            affected_departments=dep.affected_departments,
            action_required=_stage_actions.get(stage, "Monitor."),
        )
