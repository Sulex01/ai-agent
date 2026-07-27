"""Unit tests for the Evidence Engine domain layer (Story 1.1)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from uuid import UUID

import pytest
from pydantic import ValidationError

from core.intelligence.evidence.enums import (
    AssetClass,
    EvidenceStatus,
    EvidenceType,
    ImportanceLevel,
    SourceReliability,
)
from core.intelligence.evidence.exceptions import (
    DuplicateEvidenceError,
    EvidenceValidationError,
    ExpiredEvidenceError,
    InvalidEvidenceTypeError,
)
from core.intelligence.evidence.models import Evidence, EvidenceMetadata, EvidenceScore
from core.intelligence.evidence.schemas import (
    CreateEvidenceRequest,
    EvidenceResponse,
    EvidenceSearchFilter,
    EvidenceSearchResult,
)


def _sample_metadata(**overrides: object) -> EvidenceMetadata:
    """Build a valid EvidenceMetadata instance for tests."""
    data = {
        "source_name": "Federal Reserve",
        "provider": "fios-ingestion",
        "ingested_at": datetime(2026, 7, 18, 12, 0, 0, tzinfo=timezone.utc),
        "published_at": datetime(2026, 7, 18, 11, 0, 0, tzinfo=timezone.utc),
        "raw_hash": "a" * 64,
    }
    data.update(overrides)
    return EvidenceMetadata(**data)


def _sample_score(**overrides: float) -> EvidenceScore:
    """Build a valid EvidenceScore instance for tests."""
    data = {
        "reliability": 0.9,
        "freshness": 0.85,
        "importance": 0.8,
        "completeness": 0.95,
        "overall": 0.88,
    }
    data.update(overrides)
    return EvidenceScore(**data)


def _sample_evidence(**overrides: object) -> Evidence:
    """Build a valid Evidence instance for tests."""
    data = {
        "title": "US CPI exceeds forecast",
        "summary": "Headline CPI came in above consensus, supporting USD strength.",
        "type": EvidenceType.ECONOMIC_RELEASE,
        "category": "CPI",
        "country": "United States",
        "currency": "usd",
        "asset_classes": [AssetClass.FOREX, AssetClass.BONDS],
        "importance": ImportanceLevel.HIGH,
        "status": EvidenceStatus.NEW,
        "confidence": 82.5,
        "metadata": _sample_metadata(),
        "score": _sample_score(),
        "tags": [" inflation ", "usd"],
    }
    data.update(overrides)
    return Evidence(**data)


class TestEvidenceEnums:
    """Validate enum definitions and serialization."""

    def test_evidence_type_values(self) -> None:
        assert EvidenceType.ECONOMIC_RELEASE.value == "ECONOMIC_RELEASE"
        assert EvidenceType.MANUAL.value == "MANUAL"
        assert len(EvidenceType) == 11

    def test_importance_level_values(self) -> None:
        assert ImportanceLevel.CRITICAL.value == "CRITICAL"
        assert len(ImportanceLevel) == 4

    def test_source_reliability_values(self) -> None:
        assert SourceReliability.VERIFIED.value == "VERIFIED"
        assert len(SourceReliability) == 5

    def test_evidence_status_values(self) -> None:
        assert EvidenceStatus.VALIDATED.value == "VALIDATED"
        assert len(EvidenceStatus) == 4

    def test_asset_class_values(self) -> None:
        assert AssetClass.FOREX.value == "FOREX"
        assert len(AssetClass) == 6

    def test_enum_json_serialization(self) -> None:
        payload = {"type": EvidenceType.NEWS}
        assert json.loads(json.dumps(payload, default=str)) == {"type": "NEWS"}


class TestEvidenceMetadata:
    """Validate EvidenceMetadata model behavior."""

    def test_naive_datetime_coerced_to_utc(self) -> None:
        metadata = EvidenceMetadata(
            source_name="Reuters",
            provider="news-ingestion",
            ingested_at=datetime(2026, 1, 1, 0, 0, 0),
            published_at=datetime(2026, 1, 1, 0, 0, 0),
        )
        assert metadata.ingested_at.tzinfo == timezone.utc
        assert metadata.published_at is not None
        assert metadata.published_at.tzinfo == timezone.utc

    def test_serialization_round_trip(self) -> None:
        metadata = _sample_metadata()
        restored = EvidenceMetadata.model_validate_json(metadata.model_dump_json())
        assert restored == metadata


class TestEvidenceScore:
    """Validate EvidenceScore constraints."""

    def test_score_bounds_valid(self) -> None:
        score = _sample_score()
        assert 0.0 <= score.overall <= 1.0

    def test_score_out_of_bounds_rejected(self) -> None:
        with pytest.raises(ValidationError):
            EvidenceScore(
                reliability=1.5,
                freshness=0.5,
                importance=0.5,
                completeness=0.5,
                overall=0.5,
            )


class TestEvidenceModel:
    """Validate Evidence entity behavior."""

    def test_evidence_serializes_to_json(self) -> None:
        evidence = _sample_evidence()
        payload = json.loads(evidence.model_dump_json())
        assert payload["type"] == "ECONOMIC_RELEASE"
        assert payload["currency"] == "USD"
        assert payload["tags"] == ["inflation", "usd"]
        assert UUID(payload["id"])

    def test_evidence_deserializes_from_json(self) -> None:
        evidence = _sample_evidence()
        restored = Evidence.model_validate_json(evidence.model_dump_json())
        assert restored.id == evidence.id
        assert restored.title == evidence.title
        assert restored.type == EvidenceType.ECONOMIC_RELEASE

    def test_created_at_and_updated_at_are_timezone_aware(self) -> None:
        evidence = _sample_evidence(
            created_at=datetime(2026, 7, 18, 10, 0, 0),
            updated_at=datetime(2026, 7, 18, 10, 0, 0),
        )
        assert evidence.created_at.tzinfo == timezone.utc
        assert evidence.updated_at.tzinfo == timezone.utc

    def test_confidence_out_of_range_rejected(self) -> None:
        with pytest.raises(ValidationError):
            _sample_evidence(confidence=150.0)

    def test_empty_title_rejected(self) -> None:
        with pytest.raises(ValidationError):
            _sample_evidence(title="")


class TestEvidenceSchemas:
    """Validate request/response/search schemas."""

    def test_create_evidence_request(self) -> None:
        request = CreateEvidenceRequest(
            title="ECB holds rates",
            summary="ECB kept policy unchanged as expected.",
            type=EvidenceType.CENTRAL_BANK,
            confidence=75.0,
            metadata=_sample_metadata(source_name="ECB"),
            score=_sample_score(),
        )
        assert request.type == EvidenceType.CENTRAL_BANK

    def test_evidence_response_wraps_entity(self) -> None:
        evidence = _sample_evidence()
        response = EvidenceResponse(evidence=evidence)
        assert response.evidence.id == evidence.id

    def test_evidence_search_filter(self) -> None:
        filter_criteria = EvidenceSearchFilter(
            types=[EvidenceType.NEWS, EvidenceType.ECONOMIC_RELEASE],
            statuses=[EvidenceStatus.VALIDATED],
            min_confidence=60.0,
            query="EURUSD",
        )
        assert filter_criteria.types is not None
        assert len(filter_criteria.types) == 2

    def test_evidence_search_result(self) -> None:
        evidence = _sample_evidence()
        result = EvidenceSearchResult(
            items=[evidence],
            total=1,
            page=1,
            page_size=20,
            has_next=False,
        )
        payload = json.loads(result.model_dump_json())
        assert payload["total"] == 1
        assert len(payload["items"]) == 1


class TestEvidenceExceptions:
    """Validate custom exception hierarchy."""

    def test_validation_error(self) -> None:
        error = EvidenceValidationError("Invalid field")
        assert str(error) == "Invalid field"
        assert error.message == "Invalid field"

    def test_duplicate_evidence_error(self) -> None:
        error = DuplicateEvidenceError("Hash collision")
        assert isinstance(error, Exception)

    def test_invalid_evidence_type_error(self) -> None:
        error = InvalidEvidenceTypeError("Unsupported type")
        assert error.message == "Unsupported type"

    def test_expired_evidence_error(self) -> None:
        error = ExpiredEvidenceError("Stale record")
        assert error.message == "Stale record"
