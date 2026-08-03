"""Exceptions for the Economic Calendar Intelligence Engine."""

from __future__ import annotations


class CalendarError(Exception):
    """Base exception for all calendar engine errors."""
    pass


class EventNotFoundError(CalendarError):
    """Raised when an event cannot be found in the registry."""
    pass


class InvalidEventTransitionError(CalendarError):
    """Raised when an event timeline transition is invalid."""
    pass


class ConflictDetectionError(CalendarError):
    """Raised when conflict detection fails."""
    pass
