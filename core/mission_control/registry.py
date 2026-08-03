"""Registry for the Mission Control Platform."""

from __future__ import annotations

from core.mission_control.engine import MissionControlEngine

_mission_control_instance: MissionControlEngine | None = None


def get_mission_control() -> MissionControlEngine:
    """Returns the singleton instance of the Mission Control Engine."""
    global _mission_control_instance
    if _mission_control_instance is None:
        _mission_control_instance = MissionControlEngine()
    return _mission_control_instance


def reset_mission_control() -> None:
    """Resets the singleton instance (useful for unit tests)."""
    global _mission_control_instance
    _mission_control_instance = None
