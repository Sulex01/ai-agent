"""Pydantic v2 models for the Executive Briefing layer.

The :class:`ExecutiveBrief` is the canonical output of the Research Pipeline.
It is a fully structured, LLM-free intelligence document that:

- Captures the weighted institutional decision from the
  :class:`~core.intelligence.analysis.institutional_decision_engine.InstitutionalDecisionEngine`
- Enriches it with context-aware fields (events to watch, trade implications)
- Is the single contract consumed by the Presentation Pipeline

Design principles
-----------------
- No ``dict`` fields — everything is strongly typed
- No ``Any`` — every field has an explicit type
- Immutable by convention (``model_config = ConfigDict(frozen=True)``)
- Self-describing — every field has a description for API documentation

Downstream consumers
--------------------
- :class:`~core.intelligence.presentation_pipeline.PresentationPipeline`
  — formats the brief via the CIO + LLM Formatter
- Dashboard — renders the brief in structured widgets
- Reports — renders the brief as a formatted document
- AI Journal — stores the brief as a research note
- Mobile App — surfaces headline + confidence in push notifications
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from core.intelligence.analysis.result import (
    AnalysisRisk,
    AnalysisSignal,
    DepartmentDecision,
    ExecutiveDecision,
    SignalDirection,
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Supporting models
# ---------------------------------------------------------------------------


class EvidenceItem(BaseModel):
    """A single piece of supporting or conflicting evidence within a brief."""

    model_config = ConfigDict(frozen=True)

    source_department: str = Field(..., description="Department that produced this evidence.")
    headline: str = Field(..., min_length=1, max_length=500)
    detail: str = Field(default="", max_length=5000)
    weight: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Institutional weight of the source department (0.0–1.0).",
    )
    supports_consensus: bool = Field(
        ...,
        description="True if this evidence supports the consensus bias; False if it conflicts.",
    )


class TradeImplication(BaseModel):
    """A specific trade-relevant implication derived from the institutional decision."""

    model_config = ConfigDict(frozen=True)

    asset_or_pair: str = Field(..., max_length=64)
    direction: SignalDirection
    rationale: str = Field(..., max_length=1000)
    conviction: float = Field(..., ge=0.0, le=100.0)
    time_horizon: str = Field(
        default="SHORT_TERM",
        description="Expected time horizon: INTRADAY | SHORT_TERM | MEDIUM_TERM | LONG_TERM",
    )


class DepartmentContribution(BaseModel):
    """Summary of a single department's contribution to the Executive Brief."""

    model_config = ConfigDict(frozen=True)

    department_id: str
    department_name: str
    department_weight: float
    market_bias: SignalDirection
    confidence: float
    weighted_score: float = Field(
        ...,
        description="department_weight × (confidence / 100) — contribution to the consensus.",
    )
    narrative_excerpt: str = Field(
        default="",
        max_length=500,
        description="First 500 characters of the department narrative.",
    )


# ---------------------------------------------------------------------------
# Executive Brief — canonical Research Pipeline output
# ---------------------------------------------------------------------------


class ExecutiveBrief(BaseModel):
    """Canonical output of the Research Pipeline.

    This is a fully structured, LLM-free intelligence document produced by the
    :class:`~core.intelligence.briefing.builder.ExecutiveBriefBuilder`.

    It is the single input consumed by the Presentation Pipeline.
    The Presentation Pipeline must NEVER modify this model — it only reads it.

    Versioning
    ----------
    The ``version`` field enables the dashboard and API to detect when a brief
    was produced by an older version of the builder and handle accordingly.
    Currently ``"1.0"``.
    """

    model_config = ConfigDict(frozen=True)

    # Identity
    brief_id: UUID = Field(default_factory=uuid4)
    version: str = Field(default="1.0", description="Builder schema version.")
    generated_at: datetime = Field(default_factory=_utc_now)

    # Query
    query: str = Field(..., min_length=1, description="The original user query.")

    # Headline output
    headline: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description=(
            "A single-sentence institutional headline summarising the decision "
            "(e.g. 'USD Bullish — Fed Hawkish Stance Confirmed Across 3 Departments')."
        ),
    )
    executive_summary: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Concise professional summary of the institutional position.",
    )

    # Decision core
    market_bias: SignalDirection = Field(
        ...,
        description="Weighted aggregate market bias from the InstitutionalDecisionEngine.",
    )
    bias_target: str = Field(
        default="",
        max_length=128,
        description="Primary asset/pair/sector the bias targets.",
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Weighted confidence score (0–100) from the Decision Engine.",
    )
    confidence_explanation: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description=(
            "Plain-language explanation of how confidence was computed — "
            "references department weights and evidence quality."
        ),
    )

    # Evidence
    supporting_evidence: list[EvidenceItem] = Field(
        default_factory=list,
        description="Evidence items that support the consensus bias (sorted by weight desc).",
    )
    conflicting_evidence: list[EvidenceItem] = Field(
        default_factory=list,
        description="Evidence items that contradict the consensus bias.",
    )

    # Risks
    major_risks: list[AnalysisRisk] = Field(
        default_factory=list,
        description="CRITICAL and HIGH risks escalated by the Decision Engine.",
    )

    # Signals
    all_signals: list[AnalysisSignal] = Field(
        default_factory=list,
        description="All directional signals from contributing departments.",
    )

    # Actionable intelligence
    trade_implications: list[TradeImplication] = Field(
        default_factory=list,
        description="Asset-level trade implications derived from signals and bias.",
    )
    alternative_scenarios: list[str] = Field(
        default_factory=list,
        description="Competing scenario narratives from conflicting departments.",
    )
    key_events_to_watch: list[str] = Field(
        default_factory=list,
        description="Economic events, data releases, or central bank actions to monitor.",
    )
    recommended_focus: str = Field(
        default="",
        max_length=500,
        description="Single recommended area of focus for the trader / analyst.",
    )

    # Department audit trail
    department_contributions: list[DepartmentContribution] = Field(
        default_factory=list,
        description="Per-department contribution breakdown (sorted by weighted_score desc).",
    )

    # Source objects (carried for Presentation Pipeline)
    executive_decision: ExecutiveDecision = Field(
        ...,
        description="The full typed ExecutiveDecision that produced this brief.",
    )

    # Metadata
    department_count: int = Field(
        default=0,
        ge=0,
        description="Number of departments that contributed to this brief.",
    )
    failed_department_count: int = Field(
        default=0,
        ge=0,
        description="Number of departments that failed during execution.",
    )
    conflict_count: int = Field(
        default=0,
        ge=0,
        description="Number of cross-department conflicts detected.",
    )
    is_partial: bool = Field(
        default=False,
        description="True if one or more departments failed during execution.",
    )

    def to_presentation_context(self) -> str:
        """Render a structured text block for the CIO / LLM Formatter prompt.

        This is the ONLY interface between the Research Pipeline and the
        Presentation Pipeline.  The LLM receives this block and formats it
        into natural language — it does NOT perform any analysis.
        """
        lines: list[str] = [
            f"QUERY: {self.query}",
            f"HEADLINE: {self.headline}",
            f"INSTITUTIONAL BIAS: {self.market_bias.value}",
            f"BIAS TARGET: {self.bias_target or 'General Market'}",
            f"WEIGHTED CONFIDENCE: {self.confidence:.1f}/100",
            f"CONFIDENCE BASIS: {self.confidence_explanation}",
            "",
            f"EXECUTIVE SUMMARY: {self.executive_summary}",
            "",
        ]
        if self.supporting_evidence:
            lines.append("SUPPORTING EVIDENCE:")
            for item in self.supporting_evidence[:5]:
                lines.append(f"  [{item.source_department}] {item.headline}")
        if self.conflicting_evidence:
            lines.append("")
            lines.append("CONFLICTING EVIDENCE:")
            for item in self.conflicting_evidence[:3]:
                lines.append(f"  [{item.source_department}] {item.headline}")
        if self.major_risks:
            lines.append("")
            lines.append("MAJOR RISKS:")
            for risk in self.major_risks[:5]:
                lines.append(f"  [{risk.severity.value}] {risk.description}")
        if self.trade_implications:
            lines.append("")
            lines.append("TRADE IMPLICATIONS:")
            for impl in self.trade_implications[:5]:
                lines.append(
                    f"  {impl.asset_or_pair}: {impl.direction.value} "
                    f"(conviction={impl.conviction:.0f}%) — {impl.rationale}"
                )
        if self.alternative_scenarios:
            lines.append("")
            lines.append("ALTERNATIVE SCENARIOS:")
            for scenario in self.alternative_scenarios[:3]:
                lines.append(f"  - {scenario}")
        if self.key_events_to_watch:
            lines.append("")
            lines.append("KEY EVENTS TO WATCH:")
            for event in self.key_events_to_watch[:5]:
                lines.append(f"  - {event}")
        if self.recommended_focus:
            lines.append("")
            lines.append(f"RECOMMENDED FOCUS: {self.recommended_focus}")
        if self.is_partial:
            lines.append("")
            lines.append(
                f"NOTE: {self.failed_department_count} department(s) failed. "
                "Analysis is based on partial information."
            )
        return "\n".join(lines)
