"""Exceptions for the Historical Intelligence Domain."""

from core.intelligence.exceptions import FIOSIntelligenceError


class HistoricalIntelligenceError(FIOSIntelligenceError):
    """Base exception for all historical intelligence errors."""


class AnalogNotFoundError(HistoricalIntelligenceError):
    """Raised when no suitable historical analog can be found."""
    def __init__(self, message: str = "No suitable historical analog found for the current environment."):
        super().__init__(message)


class DataStoreError(HistoricalIntelligenceError):
    """Raised when the HistoricalKnowledgeStore fails to retrieve data."""
