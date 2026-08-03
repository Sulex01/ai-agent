"""Exceptions for the Mission Control Platform (Sprint 21)."""

from __future__ import annotations


class MissionControlError(Exception):
    """Base exception for Mission Control."""
    pass


class DashboardError(MissionControlError):
    """Raised when dashboard aggregation fails."""
    pass


class WidgetRenderError(MissionControlError):
    """Raised when a widget cannot be rendered."""
    pass


class EventBridgeError(MissionControlError):
    """Raised when an event subscription or routing error occurs."""
    pass


class StateEngineError(MissionControlError):
    """Raised when UI state management fails."""
    pass


class AlertCenterError(MissionControlError):
    """Raised during alert processing."""
    pass


class NotificationError(MissionControlError):
    """Raised during notification delivery."""
    pass


class MarketReplayError(MissionControlError):
    """Raised during historical market replay."""
    pass


class APIError(MissionControlError):
    """Raised during API request handling."""
    pass
