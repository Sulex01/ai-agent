"""Exceptions for the Market Expectations Intelligence Engine."""

from __future__ import annotations


class ExpectationEngineError(Exception):
    """Base exception for all expectation engine errors."""
    pass


class ConsensusError(ExpectationEngineError):
    """Exception raised during consensus calculations."""
    pass


class PricingError(ExpectationEngineError):
    """Exception raised during market pricing evaluation."""
    pass


class DivergenceError(ExpectationEngineError):
    """Exception raised during divergence analysis."""
    pass
