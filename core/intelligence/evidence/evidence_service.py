"""Application service for evidence ingestion, verification, and retrieval."""

from __future__ import annotations

import logging

from core.intelligence.evidence.enums import EvidenceStatus, EvidenceType
from core.intelligence.evidence.evidence_extractor import EvidenceExtractor
from core.intelligence.evidence.models import Evidence
from core.intelligence.evidence.schemas import EvidenceSearchFilter, EvidenceSearchResult
from tools.verification_agent import verify_evidence

logger = logging.getLogger(__name__)


class EvidenceService:
    """Orchestrates evidence extraction and verification within the intelligence core."""

    def __init__(self, extractor: EvidenceExtractor | None = None) -> None:
        self._extractor = extractor or EvidenceExtractor()

    def extract_from_text(
        self,
        text: str,
        *,
        source_name: str = "Research Agent",
        source_url: str | None = None,
        evidence_type: EvidenceType = EvidenceType.NEWS,
    ) -> list[Evidence]:
        """Extract canonical evidence records from unstructured text."""
        return self._extractor.extract_from_text(
            text,
            source_name=source_name,
            source_url=source_url,
            evidence_type=evidence_type,
        )

    def verify_records(self, records: list[Evidence]) -> list[Evidence]:
        """Verify evidence records using the LLM verification layer."""
        if not records:
            return []

        legacy_payload = [
            {"claim": record.summary, "source": record.metadata.source_name, "confidence": record.score.overall}
            for record in records
        ]
        verified_payload = verify_evidence(legacy_payload) or []
        verified_claims = {item["claim"] for item in verified_payload if isinstance(item, dict) and item.get("claim")}

        verified_records: list[Evidence] = []
        for record in records:
            if record.summary in verified_claims:
                updated = record.model_copy(
                    update={"status": EvidenceStatus.VALIDATED, "confidence": min(record.confidence + 5, 100.0)}
                )
                verified_records.append(updated)
        return verified_records

    def search(self, records: list[Evidence], filter_criteria: EvidenceSearchFilter) -> EvidenceSearchResult:
        """Filter in-memory evidence records using typed search criteria."""
        filtered = records
        if filter_criteria.types:
            allowed = set(filter_criteria.types)
            filtered = [record for record in filtered if record.type in allowed]
        if filter_criteria.statuses:
            allowed = set(filter_criteria.statuses)
            filtered = [record for record in filtered if record.status in allowed]
        if filter_criteria.min_confidence is not None:
            filtered = [record for record in filtered if record.confidence >= filter_criteria.min_confidence]
        if filter_criteria.query:
            query = filter_criteria.query.lower()
            filtered = [
                record for record in filtered
                if query in record.title.lower() or query in record.summary.lower()
            ]

        page = 1
        page_size = 20
        start = (page - 1) * page_size
        end = start + page_size
        page_items = filtered[start:end]

        return EvidenceSearchResult(
            items=page_items,
            total=len(filtered),
            page=page,
            page_size=page_size,
            has_next=end < len(filtered),
        )
