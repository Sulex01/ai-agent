"""Calculates source reliability scores for evidence provenance."""

from __future__ import annotations

from core.intelligence.evidence.enums import SourceReliability

TRUSTED_SOURCE_SCORES: dict[str, float] = {
    "federalreserve.gov": 1.0,
    "ecb.europa.eu": 1.0,
    "bankofengland.co.uk": 1.0,
    "boj.or.jp": 1.0,
    "bls.gov": 0.95,
    "bea.gov": 0.95,
    "reuters.com": 0.90,
    "bloomberg.com": 0.90,
    "ft.com": 0.85,
    "investing.com": 0.75,
    "tradingeconomics.com": 0.85,
    "forexfactory.com": 0.80,
}


class SourceReliabilityCalculator:
    """Maps publisher identifiers to reliability tiers and numeric scores."""

    def calculate_reliability_score(self, source_name: str, source_url: str | None = None) -> float:
        """Return a reliability score between 0.0 and 1.0 for a given source."""
        candidate = (source_url or source_name or "").lower()
        for domain, score in TRUSTED_SOURCE_SCORES.items():
            if domain in candidate:
                return score
        if source_name and source_name.lower() not in ("research agent", "web", "unknown"):
            return 0.55
        return 0.35

    def calculate_reliability_tier(self, source_name: str, source_url: str | None = None) -> SourceReliability:
        """Return the canonical reliability tier for a source."""
        score = self.calculate_reliability_score(source_name, source_url)
        if score >= 0.95:
            return SourceReliability.VERIFIED
        if score >= 0.80:
            return SourceReliability.HIGH
        if score >= 0.60:
            return SourceReliability.MEDIUM
        if score >= 0.40:
            return SourceReliability.LOW
        return SourceReliability.UNKNOWN
