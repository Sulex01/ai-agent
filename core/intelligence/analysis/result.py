"""Strongly-typed Pydantic v2 models for the Institutional Analysis Framework.

Model hierarchy
---------------
AnalysisFinding         — single research finding from a department
AnalysisSignal          — directional market signal (bullish/bearish/neutral)
AnalysisRisk            — identified risk with severity tier
AnalysisRecommendation  — actionable recommendation with urgency
AnalysisMetrics         — per-department execution telemetry

DepartmentDecision      — what every department returns after analysis
                          (bias, confidence, priority, evidence, risks, recommendations)

AnalysisResult          — raw execution wrapper around DepartmentDecision
ExecutionReport         — full executor telemetry (timings, failures, successes)

ExecutiveDecision       — output of the InstitutionalDecisionEngine
                          (weighted bias, confidence, conflicts, why_this_decision)
UnifiedAnalysis         — carries ExecutiveDecision forward to the ReasoningEngine
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Annotated, Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class SignalDirection(str, Enum):
    """Canonical directional signal values."""

    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"
    MIXED = "MIXED"


class RiskSeverity(str, Enum):
    """Risk severity tiers — CRITICAL escalates to top of ExecutiveDecision."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class RecommendationUrgency(str, Enum):
    """Urgency tier for actionable recommendations."""

    IMMEDIATE = "IMMEDIATE"
    SHORT_TERM = "SHORT_TERM"
    MEDIUM_TERM = "MEDIUM_TERM"
    WATCH = "WATCH"


class ConflictType(str, Enum):
    """Categorises cross-department disagreements."""

    DIRECTIONAL = "DIRECTIONAL"        # bullish vs bearish
    POLICY = "POLICY"                  # hawkish vs dovish
    RISK_APPETITE = "RISK_APPETITE"    # risk-on vs risk-off
    MAGNITUDE = "MAGNITUDE"            # agree on direction, disagree on size
    TIMING = "TIMING"                  # agree on outcome, disagree on when


# ---------------------------------------------------------------------------
# Atomic Building Blocks
# ---------------------------------------------------------------------------


class AnalysisFinding(BaseModel):
    """A single research finding produced by one analysis department."""

    model_config = ConfigDict(frozen=True)

    finding_id: UUID = Field(default_factory=uuid4)
    department_id: str = Field(..., min_length=1)
    headline: str = Field(..., min_length=1, max_length=500)
    detail: str = Field(default="", max_length=5000)
    importance: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Normalised importance score for this finding (0.0–1.0).",
    )
    source_references: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class AnalysisSignal(BaseModel):
    """A directional market signal from one analysis department."""

    model_config = ConfigDict(frozen=True)

    signal_id: UUID = Field(default_factory=uuid4)
    department_id: str = Field(..., min_length=1)
    direction: SignalDirection
    asset_or_pair: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Target instrument (e.g. 'EURUSD', 'US10Y', 'Gold').",
    )
    strength: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Signal strength — 1.0 is highest conviction.",
    )
    conviction: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Department's conviction percentage (0–100).",
    )
    rationale: str = Field(default="", max_length=2000)


class AnalysisRisk(BaseModel):
    """An identified risk — CRITICAL risks are always escalated to the ExecutiveDecision."""

    model_config = ConfigDict(frozen=True)

    risk_id: UUID = Field(default_factory=uuid4)
    department_id: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1, max_length=1000)
    severity: RiskSeverity = Field(default=RiskSeverity.MEDIUM)
    probability: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Estimated probability of risk materialising (0.0–1.0).",
    )
    impact_description: str = Field(default="", max_length=1000)


class AnalysisRecommendation(BaseModel):
    """An actionable recommendation produced by a department."""

    model_config = ConfigDict(frozen=True)

    recommendation_id: UUID = Field(default_factory=uuid4)
    department_id: str = Field(..., min_length=1)
    action: str = Field(..., min_length=1, max_length=500)
    rationale: str = Field(default="", max_length=2000)
    urgency: RecommendationUrgency = Field(default=RecommendationUrgency.WATCH)
    confidence: float = Field(default=50.0, ge=0.0, le=100.0)


class AnalysisMetrics(BaseModel):
    """Per-department execution telemetry attached to every result."""

    model_config = ConfigDict(frozen=True)

    department_id: str
    execution_start: datetime = Field(default_factory=_utc_now)
    execution_end: datetime = Field(default_factory=_utc_now)
    duration_ms: float = Field(default=0.0, ge=0.0)
    attempt_number: int = Field(default=1, ge=1)
    timed_out: bool = False
    error_message: str | None = None


# ---------------------------------------------------------------------------
# Department-Level Output
# ---------------------------------------------------------------------------


class TimeHorizons(BaseModel):
    """Time-horizon specific impacts for a department's decision."""

    model_config = ConfigDict(frozen=True)

    immediate: str = Field(default="")
    short_term: str = Field(default="")
    medium_term: str = Field(default="")
    long_term: str = Field(default="")


class ReasoningTrace(BaseModel):
    """Deterministic trace of how a department arrived at its decision (for audit/explainability)."""

    model_config = ConfigDict(frozen=True)

    evidence_used: list[str] = Field(default_factory=list)
    rules_applied: list[str] = Field(default_factory=list)
    ontology_relationships: list[str] = Field(default_factory=list)
    department_findings: list[str] = Field(default_factory=list)
    decision_step: str = Field(default="")
    confidence_calculation: str = Field(default="")


class DepartmentDecision(BaseModel):
    """The canonical output of every analysis department.

    Every department returns a *decision*, not just findings.
    A decision includes a market bias, a confidence score, a weight-aware
    priority tier, supporting evidence, identified risks, and recommendations.
    """

    model_config = ConfigDict(frozen=True)

    decision_id: UUID = Field(default_factory=uuid4)
    department_id: str = Field(..., min_length=1)
    department_name: str = Field(..., min_length=1)
    department_weight: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description=(
            "Institutional weight assigned to this department "
            "(e.g. Central Bank=1.0, Macro=0.95, Sentiment=0.40)."
        ),
    )

    # Core decision fields
    market_bias: SignalDirection = Field(
        ...,
        description="The department's primary directional view.",
    )
    bias_target: str = Field(
        default="",
        max_length=128,
        description="The asset, pair, or category the bias targets (e.g. 'USD', 'Rates').",
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Department's raw confidence in its own decision (0–100).",
    )
    priority: int = Field(
        default=50,
        ge=1,
        le=100,
        description="Institutional priority of this department's output (1–100, higher = more important).",
    )

    # Supporting content
    findings: list[AnalysisFinding] = Field(default_factory=list)
    signals: list[AnalysisSignal] = Field(default_factory=list)
    risks: list[AnalysisRisk] = Field(default_factory=list)
    recommendations: list[AnalysisRecommendation] = Field(default_factory=list)

    # Sprint 5 additions
    reasoning_chain: list[str] = Field(
        default_factory=list,
        description="Logical chain of causality (e.g. CPI > Target -> Hawkish -> USD Up).",
    )
    affected_assets: list[str] = Field(
        default_factory=list,
        description="Assets directly impacted by this decision based on ontology.",
    )
    time_horizons: TimeHorizons | None = Field(default=None)
    reasoning_trace: ReasoningTrace | None = Field(default=None)

    # Raw narrative (preserved from legacy LLM report)
    narrative: str = Field(
        default="",
        max_length=10_000,
        description="Full department narrative — the raw LLM output pre-structured.",
    )

    # Provenance
    produced_at: datetime = Field(default_factory=_utc_now)
    metrics: AnalysisMetrics | None = None
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Domain-specific extensions (e.g. Scenarios) to avoid bloating the base contract.",
    )


# ---------------------------------------------------------------------------
# Executor Output
# ---------------------------------------------------------------------------


class FailedDepartmentRecord(BaseModel):
    """Records a department that failed during parallel execution."""

    model_config = ConfigDict(frozen=True)

    department_id: str
    department_name: str
    error_type: str
    error_message: str
    duration_ms: float = 0.0


class ExecutionReport(BaseModel):
    """Full telemetry report from the AnalysisExecutor.

    Separates successful decisions from failed departments so downstream
    consumers (InstitutionalDecisionEngine, monitoring, audit) can act
    on partial results without guessing.
    """

    model_config = ConfigDict(frozen=True)

    execution_id: UUID = Field(default_factory=uuid4)
    query: str
    started_at: datetime = Field(default_factory=_utc_now)
    completed_at: datetime = Field(default_factory=_utc_now)
    total_duration_ms: float = Field(default=0.0, ge=0.0)

    decisions: list[DepartmentDecision] = Field(default_factory=list)
    failures: list[FailedDepartmentRecord] = Field(default_factory=list)

    @property
    def success_count(self) -> int:
        return len(self.decisions)

    @property
    def failure_count(self) -> int:
        return len(self.failures)

    @property
    def partial_execution(self) -> bool:
        """True if at least one department failed but at least one succeeded."""
        return self.failure_count > 0 and self.success_count > 0


# ---------------------------------------------------------------------------
# Institutional Decision Engine Output
# ---------------------------------------------------------------------------


class DepartmentConflict(BaseModel):
    """Describes a detected conflict between two departments."""

    model_config = ConfigDict(frozen=True)

    conflict_id: UUID = Field(default_factory=uuid4)
    conflict_type: ConflictType
    department_a: str
    department_b: str
    description: str
    severity: RiskSeverity = Field(default=RiskSeverity.MEDIUM)


class ExecutiveDecision(BaseModel):
    """The final typed output of the InstitutionalDecisionEngine.

    This is the bridge between departmental analysis and the Reasoning Engine.
    It carries:
    - A single weighted market bias (not a committee vote)
    - A weighted confidence score (not a simple average)
    - All detected cross-department conflicts
    - Escalated CRITICAL and HIGH risks
    - Top supporting evidence across departments
    - An explainability narrative: ``why_this_decision``

    This object is consumed by the ReasoningEngine, the CIO, and (in future)
    the Dashboard, Reports, Journal, and Mobile App.
    """

    model_config = ConfigDict(frozen=True)

    decision_id: UUID = Field(default_factory=uuid4)
    produced_at: datetime = Field(default_factory=_utc_now)

    # Core decision outputs
    market_bias: SignalDirection = Field(
        ...,
        description="Weighted aggregate market bias across all active departments.",
    )
    bias_target: str = Field(
        default="",
        description="Primary asset/pair/sector the bias targets.",
    )
    weighted_confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Σ(dept_confidence × dept_weight) / Σ(dept_weights) across active departments.",
    )

    # Department participation
    contributing_departments: list[str] = Field(
        default_factory=list,
        description="Department IDs that contributed to this decision.",
    )
    conflicting_departments: list[str] = Field(
        default_factory=list,
        description="Department IDs with views that conflict with the consensus bias.",
    )

    # Evidence and risk
    top_supporting_evidence: list[str] = Field(
        default_factory=list,
        description="Top supporting evidence narratives ranked by department weight.",
    )
    major_risks: list[AnalysisRisk] = Field(
        default_factory=list,
        description="CRITICAL and HIGH risks escalated from all departments.",
    )
    all_signals: list[AnalysisSignal] = Field(
        default_factory=list,
        description="All signals from contributing departments, sorted by conviction.",
    )
    detected_conflicts: list[DepartmentConflict] = Field(
        default_factory=list,
        description="Cross-department disagreements identified by the Decision Engine.",
    )

    # Explainability
    why_this_decision: str = Field(
        ...,
        min_length=1,
        description=(
            "Human-readable explanation of how the Decision Engine arrived at "
            "this bias and confidence — suitable for the Dashboard and Reports."
        ),
    )
    priority_ranking: list[str] = Field(
        default_factory=list,
        description="Department IDs ranked by weighted contribution, highest first.",
    )


class UnifiedAnalysis(BaseModel):
    """Carries the ExecutiveDecision and full execution context to the ReasoningEngine.

    The ReasoningEngine receives a ``UnifiedAnalysis`` instead of raw department
    reports, ensuring the LLM formats *structured intelligence* rather than
    performing its own synthesis.
    """

    model_config = ConfigDict(frozen=True)

    unified_id: UUID = Field(default_factory=uuid4)
    query: str
    executive_decision: ExecutiveDecision
    execution_report: ExecutionReport
    assembled_at: datetime = Field(default_factory=_utc_now)

    def to_reasoning_context(self) -> str:
        """Render a structured text block for the ReasoningEngine prompt."""
        dec = self.executive_decision
        rep = self.execution_report
        lines: list[str] = [
            f"QUERY: {self.query}",
            f"INSTITUTIONAL BIAS: {dec.market_bias.value}",
            f"BIAS TARGET: {dec.bias_target or 'General Market'}",
            f"WEIGHTED CONFIDENCE: {dec.weighted_confidence:.1f}/100",
            f"CONTRIBUTING DEPARTMENTS: {', '.join(dec.contributing_departments)}",
            "",
            f"WHY THIS DECISION: {dec.why_this_decision}",
            "",
            "TOP SUPPORTING EVIDENCE:",
        ]
        for i, evidence in enumerate(dec.top_supporting_evidence[:5], 1):
            lines.append(f"  {i}. {evidence}")
        if dec.conflicting_departments:
            lines.append("")
            lines.append(f"CONFLICTS DETECTED: {', '.join(dec.conflicting_departments)}")
            for conflict in dec.detected_conflicts:
                lines.append(
                    f"  - [{conflict.conflict_type.value}] "
                    f"{conflict.department_a} vs {conflict.department_b}: {conflict.description}"
                )
        if dec.major_risks:
            lines.append("")
            lines.append("MAJOR RISKS (CRITICAL/HIGH):")
            for risk in dec.major_risks[:5]:
                lines.append(
                    f"  - [{risk.severity.value}] {risk.description} "
                    f"(p={risk.probability:.0%})"
                )
        if rep.failure_count > 0:
            lines.append("")
            lines.append(
                f"NOTE: {rep.failure_count} department(s) failed during execution "
                f"and were excluded from this decision."
            )
        return "\n".join(lines)
