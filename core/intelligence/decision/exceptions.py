"""Exceptions for the Institutional Decision Engine."""

from __future__ import annotations


class DecisionEngineError(Exception):
    """Base exception for all decision engine errors."""
    pass


class InsufficientContextError(DecisionEngineError):
    """Raised when insufficient department decisions are available."""
    pass


class ConflictResolutionError(DecisionEngineError):
    """Raised when conflict resolution cannot be performed."""
    pass


class ScenarioGenerationError(DecisionEngineError):
    """Raised when scenario generation fails."""
    pass


class PortfolioConstructionError(DecisionEngineError):
    """Raised when portfolio construction fails."""
    pass
