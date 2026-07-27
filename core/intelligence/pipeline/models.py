"""Pipeline models for the Financial Intelligence Core.

Sprint 3 adds two optional fields to ``IntelligencePipelineOutput``:
- ``execution_report``    — full executor telemetry
- ``executive_decision``  — typed output from InstitutionalDecisionEngine

Sprint 3.5 adds one additional optional field:
- ``executive_brief``     — canonical Research Pipeline output

All new fields default to ``None`` for full backward compatibility.
All existing consumers of this model continue to work without modification.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from core.intelligence.analysis.result import ExecutionReport, ExecutiveDecision
from core.intelligence.briefing.models import ExecutiveBrief
from core.intelligence.confidence.models import ConfidenceAssessment
from core.intelligence.context.models import IntelligenceContext
from core.intelligence.evidence.models import Evidence
from core.intelligence.knowledge.models import KnowledgeGraphSnapshot
from core.intelligence.memory.models import MemorySearchResult
from core.intelligence.reasoning.models import DepartmentReport, IntelligenceResponse


class IntelligencePipelineInput(BaseModel):
    """Input to the canonical intelligence processing pipeline."""

    query: str = Field(..., min_length=1, max_length=2000)


class IntelligencePipelineOutput(BaseModel):
    """Output from the canonical intelligence processing pipeline.

    Sprint 3 additions (backward-compatible, all ``default=None``):

    ``execution_report``
        Full telemetry from the ``AnalysisExecutor`` — per-department timings,
        successes, and failures.

    ``executive_decision``
        Typed output from the ``InstitutionalDecisionEngine`` — weighted bias,
        confidence, detected conflicts, escalated risks, and the
        ``why_this_decision`` explainability narrative.

    Sprint 3.5 additions (backward-compatible, ``default=None``):

    ``executive_brief``
        The canonical :class:`~core.intelligence.briefing.models.ExecutiveBrief`
        produced by the Research Pipeline.  Contains the full structured
        intelligence document before LLM formatting.
    """

    query: str
    context: IntelligenceContext
    evidence_records: list[Evidence] = Field(default_factory=list)
    memory: MemorySearchResult | None = None
    knowledge_snapshot: KnowledgeGraphSnapshot | None = None
    department_reports: list[DepartmentReport] = Field(default_factory=list)
    confidence: ConfidenceAssessment
    response: IntelligenceResponse

    # ── Sprint 3: new fields ─────────────────────────────────────────────────
    execution_report: ExecutionReport | None = Field(
        default=None,
        description="Full executor telemetry from the AnalysisExecutor (Sprint 3+).",
    )
    executive_decision: ExecutiveDecision | None = Field(
        default=None,
        description="Typed decision from the InstitutionalDecisionEngine (Sprint 3+).",
    )

    # ── Sprint 3.5: new field ────────────────────────────────────────────────
    executive_brief: ExecutiveBrief | None = Field(
        default=None,
        description="Canonical Executive Brief from the Research Pipeline (Sprint 3.5+).",
    )
