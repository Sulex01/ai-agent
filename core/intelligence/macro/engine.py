"""Macro Intelligence Engine.

Orchestrates the macro specialist departments and synthesizes their output.
"""

from __future__ import annotations

import logging

from core.intelligence.domain_engine.base import BaseDomainEngine

from .models import MacroDecision
from .registry import register_macro_departments
from .synthesis_engine import MacroSynthesisEngine

logger = logging.getLogger(__name__)


class MacroIntelligenceEngine(BaseDomainEngine[MacroDecision]):
    """Native institutional Macro Intelligence Engine.

    Acts as a single department to the outside world, internally orchestrating
    9 specialist macro departments (Inflation, GDP, Employment, etc.).
    """

    def __init__(self) -> None:
        """Initialize the Macro Engine and its internal specialists."""
        super().__init__(synthesis_engine=MacroSynthesisEngine())
        self._internal_registry = register_macro_departments()

    @property
    def department_id(self) -> str:
        return "macro_intelligence_engine"

    @property
    def department_name(self) -> str:
        return "Macro Intelligence Engine"

    @property
    def department_weight(self) -> float:
        return 0.95
