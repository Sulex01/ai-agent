"""Typed exceptions for the Macro Intelligence Engine."""

from __future__ import annotations


class MacroEngineError(Exception):
    """Base exception for all Macro Engine errors."""


class MacroScoringError(MacroEngineError):
    """Raised when the scoring engine encounters invalid data or thresholds."""


class MissingIndicatorError(MacroEngineError):
    """Raised when required macroeconomic indicator data is missing from context."""


class InvalidDepartmentDecisionError(MacroEngineError):
    """Raised when a specialist department returns an invalid decision."""
