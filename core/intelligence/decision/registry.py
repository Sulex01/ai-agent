"""Registry for the Institutional Decision Engine."""

from __future__ import annotations

from core.intelligence.decision.engine import InstitutionalDecisionEngine

_ide_instance: InstitutionalDecisionEngine | None = None

def get_decision_engine() -> InstitutionalDecisionEngine:
    """Gets the global singleton instance of the IDE."""
    global _ide_instance
    if _ide_instance is None:
        _ide_instance = InstitutionalDecisionEngine()
    return _ide_instance
