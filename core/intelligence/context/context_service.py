"""Application service for intelligence context assembly."""

from __future__ import annotations

from core.intelligence.context.context_builder import ContextBuilder
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.evidence.models import Evidence


class ContextService:
    """Service layer for building typed intelligence context."""

    def __init__(self, builder: ContextBuilder | None = None) -> None:
        self._builder = builder or ContextBuilder()

    def build_context(
        self,
        query: str,
        *,
        evidence_records: list[Evidence] | None = None,
    ) -> IntelligenceContext:
        """Return a canonical context package for AI department consumption."""
        return self._builder.build_context(query, evidence_records=evidence_records)
