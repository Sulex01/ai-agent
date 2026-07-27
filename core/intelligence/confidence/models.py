"""Domain models for the Confidence Engine."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ConfidenceBreakdown(BaseModel):
    """Explains how the final confidence score was calculated."""

    source_reliability_weight: float = Field(default=0.20)
    consensus_weight: float = Field(default=0.25)
    freshness_weight: float = Field(default=0.15)
    completeness_weight: float = Field(default=0.15)
    model_confidence_weight: float = Field(default=0.15)
    market_stability_weight: float = Field(default=0.10)
    notes: list[str] = Field(default_factory=list)


class ConfidenceAssessment(BaseModel):
    """Canonical confidence output attached to every AI response."""

    score: float = Field(..., ge=0.0, le=100.0)
    label: str = Field(..., description="HIGH, MEDIUM, or LOW")
    breakdown: ConfidenceBreakdown = Field(default_factory=ConfidenceBreakdown)
    supporting_evidence_count: int = Field(default=0)
    department_consensus: float | None = Field(default=None, ge=0.0, le=100.0)
