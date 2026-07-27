"""Typed exception hierarchy for the Executive Briefing package.

All exceptions derive from :class:`BriefingError` so callers can catch the
base class or be specific about the failure mode.
"""

from __future__ import annotations


class BriefingError(Exception):
    """Base exception for all briefing package errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __repr__(self) -> str:  # pragma: no cover
        return f"{self.__class__.__name__}(message={self.message!r})"


class BriefingBuildError(BriefingError):
    """Raised when the ExecutiveBriefBuilder cannot produce a valid brief."""


class BriefingSerializationError(BriefingError):
    """Raised when a serializer fails to transform an ExecutiveBrief."""


class InsufficientIntelligenceError(BriefingError):
    """Raised when the ExecutiveDecision lacks enough information to brief."""

    def __init__(self, reason: str) -> None:
        super().__init__(
            f"Cannot produce Executive Brief — insufficient intelligence: {reason}"
        )
        self.reason = reason
