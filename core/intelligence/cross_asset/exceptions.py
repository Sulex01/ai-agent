"""Exceptions for the Cross-Asset Intelligence Engine (Sprint 20)."""

from __future__ import annotations


class CrossAssetError(Exception):
    """Base exception for all cross-asset intelligence engine errors."""
    pass


class TransmissionError(CrossAssetError):
    """Raised when an error occurs during asset transmission calculation."""
    pass


class CorrelationError(CrossAssetError):
    """Raised when correlation matrix evaluation fails."""
    pass


class CapitalFlowError(CrossAssetError):
    """Raised during capital flow dynamics evaluation."""
    pass


class LiquidityError(CrossAssetError):
    """Raised during liquidity flow calculation."""
    pass


class YieldCurveError(CrossAssetError):
    """Raised during yield curve regime analysis."""
    pass


class DashboardError(CrossAssetError):
    """Raised when dashboard generation fails."""
    pass


class GraphBuildingError(CrossAssetError):
    """Raised when constructing the transmission reasoning graph."""
    pass
