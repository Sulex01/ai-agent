"""Unit tests for evidence extraction and scoring."""

from core.intelligence.evidence.enums import EvidenceStatus, EvidenceType
from core.intelligence.evidence.evidence_extractor import EvidenceExtractor
from core.intelligence.evidence.source_reliability_calculator import SourceReliabilityCalculator


def test_source_reliability_for_federal_reserve() -> None:
    calculator = SourceReliabilityCalculator()
    score = calculator.calculate_reliability_score("Federal Reserve", "https://www.federalreserve.gov")
    assert score >= 0.95


def test_evidence_extractor_creates_typed_records() -> None:
    extractor = EvidenceExtractor()
    text = (
        "US CPI exceeded expectations, supporting a stronger US dollar against major currencies.\n"
        "Treasury yields moved higher after the release, increasing USD demand globally."
    )
    records = extractor.extract_from_text(
        text,
        source_name="Reuters",
        source_url="https://www.reuters.com/article",
        evidence_type=EvidenceType.ECONOMIC_RELEASE,
    )
    assert len(records) >= 1
    assert records[0].type == EvidenceType.ECONOMIC_RELEASE
    assert records[0].status == EvidenceStatus.NEW
    assert 0 <= records[0].confidence <= 100
