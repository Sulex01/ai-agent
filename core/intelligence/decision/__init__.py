"""Institutional Decision Engine (Sprint 16).

This package represents the central institutional brain of FIOS, synthesizing
all upstream intelligence into a final, actionable decision complete with
scenarios, risks, capital allocation, and a reasoning graph.
"""

from core.intelligence.decision.engine import InstitutionalDecisionEngine
from core.intelligence.decision.registry import get_decision_engine
from core.intelligence.decision.models import (
    InstitutionalDecision,
    DecisionScenario,
    DecisionRisk,
    DecisionRecommendation,
    ExecutionSignal,
    ConflictResolution,
    ConvictionProfile,
    PortfolioConstruction,
    CapitalAllocation,
    DecisionGrade,
    DecisionScorecard,
    ExecutiveIntelligence,
)

__all__ = [
    "InstitutionalDecisionEngine",
    "get_decision_engine",
    "InstitutionalDecision",
    "DecisionScenario",
    "DecisionRisk",
    "DecisionRecommendation",
    "ExecutionSignal",
    "ConflictResolution",
    "ConvictionProfile",
    "PortfolioConstruction",
    "CapitalAllocation",
    "DecisionGrade",
    "DecisionScorecard",
    "ExecutiveIntelligence",
]
