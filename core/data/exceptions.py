"""Exceptions for the Data Intelligence Platform."""

from __future__ import annotations


class DataEngineError(Exception):
    """Base exception for all data engine errors."""
    pass


class DataFetchError(DataEngineError):
    """Raised when data cannot be retrieved from a provider."""
    pass


class ProviderOfflineError(DataFetchError):
    """Raised when a specific data provider is offline or unreachable."""
    pass


class RateLimitExceededError(DataFetchError):
    """Raised when a provider rate limit has been exceeded."""
    pass


class DataValidationError(DataEngineError):
    """Raised when data fails quality checks."""
    pass


class DataNormalizationError(DataEngineError):
    """Raised when data cannot be normalized into canonical format."""
    pass


class HistoricalReplayError(DataEngineError):
    """Raised during errors in historical replay."""
    pass
