"""Unit tests for confidence calculator."""

from core.intelligence.confidence.confidence_calculator import ConfidenceCalculator
from core.intelligence.evidence.enums import EvidenceStatus, EvidenceType, ImportanceLevel
from core.intelligence.evidence.models import Evidence, EvidenceMetadata, EvidenceScore


def _record(confidence: float, overall: float) -> Evidence:
    return Evidence(
        title="Sample evidence",
        summary="Sample evidence summary for confidence testing.",
        type=EvidenceType.NEWS,
        importance=ImportanceLevel.MEDIUM,
        status=EvidenceStatus.VALIDATED,
        confidence=confidence,
        metadata=EvidenceMetadata(source_name="Reuters", provider="test"),
        score=EvidenceScore(
            reliability=overall,
            freshness=overall,
            importance=overall,
            completeness=overall,
            overall=overall,
        ),
    )


def test_confidence_from_evidence_empty() -> None:
    calculator = ConfidenceCalculator()
    result = calculator.calculate_from_evidence([])
    assert result.score == 0.0
    assert result.label == "LOW"


def test_confidence_from_evidence_with_records() -> None:
    calculator = ConfidenceCalculator()
    result = calculator.calculate_from_evidence([
        _record(80.0, 0.8),
        _record(75.0, 0.75),
    ])
    assert result.score > 0
    assert result.label in {"HIGH", "MEDIUM", "LOW"}


def test_confidence_department_blend() -> None:
    calculator = ConfidenceCalculator()
    evidence = calculator.calculate_from_evidence([_record(70.0, 0.7)])
    result = calculator.calculate_from_department_scores([80.0, 85.0], evidence)
    assert result.department_consensus == 82.5
    assert result.score > 0
