"""Context filtering for the Macro Intelligence Engine.

Ensures that macro specialist departments only receive context relevant
to the macroeconomic domain.
"""

from __future__ import annotations

from core.intelligence.context.models import IntelligenceContext


def extract_macro_context(global_context: IntelligenceContext) -> IntelligenceContext:
    """Filter the global context to only include macro-relevant data.
    
    In future iterations, this will strip out purely technical or sentiment
    data that shouldn't influence deterministic macro scoring.
    """
    # Currently passing through the full context.
    # To be expanded in future sprints when context is richer.
    return global_context
