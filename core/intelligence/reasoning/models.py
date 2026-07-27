"""Domain models for the Reasoning Engine."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ReasoningStep(BaseModel):
    """A single step in a causal reasoning chain."""

    step_number: int = Field(..., ge=1)
    cause: str
    effect: str
    confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    supporting_evidence: list[str] = Field(default_factory=list)


class ReasoningChain(BaseModel):
    """Ordered causal chain explaining a market movement."""

    question: str
    steps: list[ReasoningStep] = Field(default_factory=list)
    executive_summary: str = ""
    risks: list[str] = Field(default_factory=list)
    alternative_scenarios: list[str] = Field(default_factory=list)


class DepartmentReport(BaseModel):
    """Structured output from a single AI department."""

    department: str
    agent_id: str
    report: str
    confidence: float = Field(ge=0.0, le=100.0)


class IntelligenceResponse(BaseModel):
    """Final explainable response from the Chief Intelligence Officer."""

    executive_summary: str
    explanation: str = ""
    evidence: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    alternative_scenarios: list[str] = Field(default_factory=list)
    confidence_score: float = Field(default=0.0, ge=0.0, le=100.0)
    causal_chain: list[str] = Field(default_factory=list)
    supporting_departments: list[str] = Field(default_factory=list)
    suggested_next_steps: list[str] = Field(default_factory=list)
