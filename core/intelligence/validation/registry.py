"""Registry for the Market Validation Framework."""

from __future__ import annotations

from core.intelligence.validation.engine import MarketValidationEngine

_validation_engine_instance: MarketValidationEngine | None = None

def get_validation_engine() -> MarketValidationEngine:
    """Gets the global singleton instance of the Validation Engine."""
    global _validation_engine_instance
    if _validation_engine_instance is None:
        _validation_engine_instance = MarketValidationEngine()
    return _validation_engine_instance
