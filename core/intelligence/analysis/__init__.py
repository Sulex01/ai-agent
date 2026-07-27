"""Institutional Analysis Framework — public API.

This package provides the modular institutional research framework that
powers the Financial Intelligence Operating System (FIOS) analysis layer.

Core Components
---------------
BaseAnalysisDepartment
    Abstract contract all departments must implement.

AnalysisRegistry
    Injectable, validated registry of active departments.

AnalysisExecutor
    Parallel async executor — runs all departments concurrently via
    asyncio.gather() with per-department timeout and failure isolation.

InstitutionalDecisionEngine
    Deterministic, zero-LLM engine that weighs, conflicts-detects,
    and produces a single typed ExecutiveDecision.

Key Models
----------
DepartmentDecision  — output of each analysis department
ExecutiveDecision   — output of the InstitutionalDecisionEngine
UnifiedAnalysis     — carries ExecutiveDecision to the ReasoningEngine
ExecutionReport     — full executor telemetry

Events
------
All event dataclasses live in :mod:`core.intelligence.analysis.events`.

Exceptions
----------
All typed exceptions live in :mod:`core.intelligence.analysis.exceptions`.
"""

from core.intelligence.analysis.base import BaseAnalysisDepartment, DepartmentMetadata
from core.intelligence.analysis.exceptions import (
    AnalysisExecutionError,
    AnalysisFrameworkError,
    AnalysisTimeoutError,
    DepartmentNotFoundError,
    DepartmentValidationError,
    DuplicateDepartmentError,
)
from core.intelligence.analysis.executor import AnalysisExecutor
from core.intelligence.analysis.institutional_decision_engine import InstitutionalDecisionEngine
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.analysis.result import (
    AnalysisFinding,
    AnalysisMetrics,
    AnalysisRecommendation,
    AnalysisRisk,
    AnalysisSignal,
    ConflictType,
    DepartmentConflict,
    DepartmentDecision,
    ExecutionReport,
    ExecutiveDecision,
    FailedDepartmentRecord,
    RecommendationUrgency,
    RiskSeverity,
    SignalDirection,
    UnifiedAnalysis,
)

__all__ = [
    # Base
    "BaseAnalysisDepartment",
    "DepartmentMetadata",
    # Registry
    "AnalysisRegistry",
    # Executor
    "AnalysisExecutor",
    # Decision Engine
    "InstitutionalDecisionEngine",
    # Models
    "AnalysisFinding",
    "AnalysisSignal",
    "AnalysisRisk",
    "AnalysisRecommendation",
    "AnalysisMetrics",
    "DepartmentDecision",
    "DepartmentConflict",
    "FailedDepartmentRecord",
    "ExecutionReport",
    "ExecutiveDecision",
    "UnifiedAnalysis",
    # Enums
    "SignalDirection",
    "RiskSeverity",
    "RecommendationUrgency",
    "ConflictType",
    # Exceptions
    "AnalysisFrameworkError",
    "DuplicateDepartmentError",
    "DepartmentNotFoundError",
    "AnalysisTimeoutError",
    "AnalysisExecutionError",
    "DepartmentValidationError",
]
