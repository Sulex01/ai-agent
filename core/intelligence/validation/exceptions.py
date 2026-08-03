"""Exceptions for the Market Validation Framework."""

from __future__ import annotations


class ValidationError(Exception):
    """Base exception for all validation errors."""
    pass


class MarketDataMissingError(ValidationError):
    """Raised when required market outcome data is missing."""
    pass


class PnLCalculationError(ValidationError):
    """Raised when paper trade PnL cannot be calculated."""
    pass


class PredictionNotFoundError(ValidationError):
    """Raised when a prediction cannot be found in the tracker."""
    pass
