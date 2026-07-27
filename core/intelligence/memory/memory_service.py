"""Application service for institutional memory retrieval and storage."""

from __future__ import annotations

import logging

from core.intelligence.memory.models import MemoryRecord, MemorySearchResult
from tools.memory import save_memory, search_memory

logger = logging.getLogger(__name__)


class MemoryService:
    """Wraps vector memory with typed domain models."""

    def search(self, query: str, limit: int = 5) -> MemorySearchResult:
        """Search prior intelligence interactions semantically."""
        raw_results = search_memory(query) or []
        records = [
            MemoryRecord(
                query=query,
                summary=str(item)[:2000],
                confidence=60.0,
            )
            for item in raw_results[:limit]
        ]
        return MemorySearchResult(records=records, query=query)

    def store(
        self,
        query: str,
        summary: str,
        *,
        confidence: float,
        regime: str = "UNKNOWN",
    ) -> None:
        """Persist a validated intelligence interaction to long-term memory."""
        if confidence < 60:
            logger.info("Skipping memory store due to low confidence: %s", confidence)
            return
        save_memory(
            text=f"Question:\n{query}\n\nSummary:\n{summary}",
            metadata={"confidence": confidence, "regime": regime},
        )
