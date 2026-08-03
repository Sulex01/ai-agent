"""Registry — singleton provider for the Calendar Intelligence Engine."""

from __future__ import annotations

from core.intelligence.calendar.engine import CalendarIntelligenceEngine

_instance: CalendarIntelligenceEngine | None = None


def get_calendar_engine() -> CalendarIntelligenceEngine:
    global _instance
    if _instance is None:
        _instance = CalendarIntelligenceEngine()
    return _instance


def reset_calendar_engine() -> None:
    """Resets the singleton — useful in tests."""
    global _instance
    _instance = None
