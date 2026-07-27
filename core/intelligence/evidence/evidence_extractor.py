"""Extracts structured evidence records from unstructured text."""

from __future__ import annotations

import re
import threading
from uuid import uuid4

from core.intelligence.evidence.enums import EvidenceStatus, EvidenceType, ImportanceLevel
from core.intelligence.evidence.models import Evidence, EvidenceMetadata, EvidenceScore
from core.intelligence.evidence.source_reliability_calculator import SourceReliabilityCalculator


class EvidenceExtractor:
    """Thread-safe extractor that converts raw text into canonical Evidence records."""

    def __init__(self) -> None:
        self._thread_state = threading.local()
        self._reliability_calculator = SourceReliabilityCalculator()
        self._junk_pattern = re.compile(
            "|".join([
                r"terms of service",
                r"privacy policy",
                r"cookie settings",
                r"all rights reserved",
                r"click here",
                r"subscribe to",
                r"login",
                r"create an account",
            ]),
            re.IGNORECASE,
        )

    @property
    def _records(self) -> list[Evidence]:
        if not hasattr(self._thread_state, "records"):
            self._thread_state.records = []
        return self._thread_state.records

    def clear(self) -> None:
        """Reset the thread-local evidence buffer."""
        self._records.clear()

    def extract_from_text(
        self,
        text: str,
        *,
        source_name: str = "Research Agent",
        source_url: str | None = None,
        evidence_type: EvidenceType = EvidenceType.NEWS,
        provider: str = "fios-evidence-extractor",
    ) -> list[Evidence]:
        """Extract evidence records from unstructured text content."""
        self.clear()
        if not text or not text.strip():
            return []

        reliability = self._reliability_calculator.calculate_reliability_score(source_name, source_url)
        for line in text.split("\n"):
            claim = line.strip()
            if len(claim) < 20 or len(claim) > 500:
                continue
            if self._junk_pattern.search(claim):
                continue
            if not re.search(r"[a-zA-Z]", claim):
                continue

            score = EvidenceScore(
                reliability=reliability,
                freshness=0.7,
                importance=0.5,
                completeness=0.6,
                overall=round((reliability + 0.7 + 0.5 + 0.6) / 4, 4),
            )
            record = Evidence(
                id=uuid4(),
                title=claim[:120],
                summary=claim,
                type=evidence_type,
                importance=ImportanceLevel.MEDIUM,
                status=EvidenceStatus.NEW,
                confidence=round(score.overall * 100, 2),
                metadata=EvidenceMetadata(
                    source_name=source_name,
                    source_url=source_url,
                    provider=provider,
                ),
                score=score,
            )
            self._records.append(record)

        return list(self._records)
