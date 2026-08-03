"""Market Validation Framework (Sprint 17).

This package represents the institutional memory and performance evaluation
layer of FIOS, validating how accurate decisions are against real market outcomes.
"""

from core.intelligence.validation.engine import MarketValidationEngine
from core.intelligence.validation.registry import get_validation_engine
from core.intelligence.validation.models import (
    PredictionRecord,
    MarketOutcome,
    ValidationReport,
    DirectionalAccuracy,
    ConfidenceCalibration,
    PerformanceMetrics,
    BiasMetrics,
    InstitutionalScorecard,
    PredictionVersionHistory,
    DecisionAttribution,
    DepartmentPerformance,
    RegimePerformance,
    RecommendationPerformance,
    DriftMetrics,
)

__all__ = [
    "MarketValidationEngine",
    "get_validation_engine",
    "PredictionRecord",
    "MarketOutcome",
    "ValidationReport",
    "DirectionalAccuracy",
    "ConfidenceCalibration",
    "PerformanceMetrics",
    "BiasMetrics",
    "InstitutionalScorecard",
    "PredictionVersionHistory",
    "DecisionAttribution",
    "DepartmentPerformance",
    "RegimePerformance",
    "RecommendationPerformance",
    "DriftMetrics",
]
