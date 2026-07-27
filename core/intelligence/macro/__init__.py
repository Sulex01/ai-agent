"""Macro Intelligence Engine.

Evaluates macroeconomic indicators deterministically to synthesize a unified
institutional view of economic health, growth, inflation, and policy.
"""

from .engine import MacroIntelligenceEngine
from .models import MacroDecision, MacroConfig
from .registry import register_macro_departments

__all__ = [
    "MacroIntelligenceEngine",
    "MacroDecision",
    "MacroConfig",
    "register_macro_departments",
]
