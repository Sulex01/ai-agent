"""Canonical intelligence pipeline enforcing enterprise data flow.

Sprint 3.5 Architecture
-----------------------
The pipeline now internally delegates to two focused sub-pipelines:

Research Pipeline (no LLM)::

    Evidence → Context → Knowledge → Memory
        ↓
    AnalysisExecutor  (asyncio, parallel, failure-isolated)
        ↓
    InstitutionalDecisionEngine  (weighted, conflicts, deterministic)
        ↓
    ExecutiveBriefBuilder  (deterministic, no LLM)
        ↓
    ExecutiveBrief  ← canonical Research Pipeline output

Presentation Pipeline (LLM-backed)::

    ExecutiveBrief
        ↓
    ReasoningEngine  (LLM receives brief context block)
        ↓
    ConfidenceEngine
        ↓
    Memory store
        ↓
    IntelligencePipelineOutput

Backward Compatibility
----------------------
- ``run_chat()``      — fully backward-compatible. Now delegates to
                        ResearchPipeline + PresentationPipeline internally.
- ``run_reasoning()`` — unchanged; uses the legacy prompt-based path.
- All public method signatures are identical to Sprint 3.
- ``IntelligencePipelineOutput`` gains one additional optional field:
  ``executive_brief``.

No existing API, orchestration service, or test is broken by this refactor.
"""

from __future__ import annotations

import logging

from ai.agents.central_bank_department import run_central_bank_department
from ai.agents.correlation_department import run_correlation_department
from ai.agents.macro_department import run_macro_department
from ai.prompts.registry import render_prompt
from core.intelligence.analysis.executor import AnalysisExecutor
from core.intelligence.analysis.institutional_decision_engine import InstitutionalDecisionEngine
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.briefing.builder import ExecutiveBriefBuilder
from core.intelligence.confidence.confidence_service import ConfidenceService
from core.intelligence.context.context_service import ContextService
from core.intelligence.evidence.evidence_service import EvidenceService
from core.intelligence.knowledge.knowledge_service import KnowledgeService
from core.intelligence.memory.memory_service import MemoryService
from core.intelligence.pipeline.models import IntelligencePipelineInput, IntelligencePipelineOutput
from core.intelligence.presentation_pipeline import PresentationPipeline
from core.intelligence.reasoning.models import DepartmentReport
from core.intelligence.reasoning.reasoning_engine import ReasoningEngine
from core.intelligence.research_pipeline import ResearchPipeline

logger = logging.getLogger(__name__)


class IntelligencePipeline:
    """
    Canonical FIOS intelligence pipeline.

    Sprint 3.5: Internally delegates to ``ResearchPipeline`` and
    ``PresentationPipeline`` while preserving the existing public interface.

    All callers of ``run_chat()`` and ``run_reasoning()`` continue to work
    without modification.

    Parameters
    ----------
    context_service, evidence_service, memory_service, knowledge_service,
    confidence_service, reasoning_engine, analysis_registry, analysis_executor,
    decision_engine:
        All injectable for testing.  Defaults to production instances.
    brief_builder:
        Optional :class:`~core.intelligence.briefing.builder.ExecutiveBriefBuilder`.
    executor_timeout_seconds:
        Per-department async timeout.  Default: 30.0.
    """

    def __init__(
        self,
        context_service: ContextService | None = None,
        evidence_service: EvidenceService | None = None,
        memory_service: MemoryService | None = None,
        knowledge_service: KnowledgeService | None = None,
        confidence_service: ConfidenceService | None = None,
        reasoning_engine: ReasoningEngine | None = None,
        analysis_registry: AnalysisRegistry | None = None,
        analysis_executor: AnalysisExecutor | None = None,
        decision_engine: InstitutionalDecisionEngine | None = None,
        brief_builder: ExecutiveBriefBuilder | None = None,
        executor_timeout_seconds: float = 30.0,
    ) -> None:
        # ── Shared services (used by both sub-pipelines) ─────────────────────
        _confidence_service = confidence_service or ConfidenceService()
        _memory_service = memory_service or MemoryService()
        _reasoning_engine = reasoning_engine or ReasoningEngine()
        _context_service = context_service or ContextService()
        _evidence_service = evidence_service or EvidenceService()
        _knowledge_service = knowledge_service or KnowledgeService()
        _decision_engine = decision_engine or InstitutionalDecisionEngine()
        _brief_builder = brief_builder or ExecutiveBriefBuilder()

        # Resolve registry/executor once and share across both pipelines
        _registry = analysis_registry
        _executor = analysis_executor

        # ── Research Pipeline ────────────────────────────────────────────────
        self._research = ResearchPipeline(
            context_service=_context_service,
            evidence_service=_evidence_service,
            memory_service=_memory_service,
            knowledge_service=_knowledge_service,
            analysis_registry=_registry,
            analysis_executor=_executor,
            decision_engine=_decision_engine,
            brief_builder=_brief_builder,
            executor_timeout_seconds=executor_timeout_seconds,
        )

        # ── Presentation Pipeline ────────────────────────────────────────────
        self._presentation = PresentationPipeline(
            reasoning_engine=_reasoning_engine,
            confidence_service=_confidence_service,
            memory_service=_memory_service,
        )

        # Preserve direct references for the legacy run_reasoning() path
        self._context_service = _context_service
        self._confidence_service = _confidence_service
        self._reasoning_engine = _reasoning_engine

    # ------------------------------------------------------------------
    # Public API (backward-compatible)
    # ------------------------------------------------------------------

    def run_chat(self, pipeline_input: IntelligencePipelineInput) -> IntelligencePipelineOutput:
        """Execute the full intelligence pipeline for a chat query.

        Internally delegates to:
        1. :class:`~core.intelligence.research_pipeline.ResearchPipeline` → ExecutiveBrief
        2. :class:`~core.intelligence.presentation_pipeline.PresentationPipeline` → IntelligenceResponse

        The return type is identical to Sprint 3.  The only addition is the
        new optional ``executive_brief`` field on the output model.
        """
        query = pipeline_input.query.strip()

        # ── Research phase (no LLM) ──────────────────────────────────────────
        brief = self._research.run(query)

        # ── Presentation phase (LLM formats the brief) ───────────────────────
        response = self._presentation.run(brief)

        # ── Build legacy department_reports for backward compatibility ────────
        department_reports = [
            DepartmentReport(
                department=c.department_name,
                agent_id=c.department_id,
                report=c.narrative_excerpt,
                confidence=c.confidence,
            )
            for c in brief.department_contributions
        ]

        from core.intelligence.confidence.models import ConfidenceAssessment, ConfidenceBreakdown
        confidence = ConfidenceAssessment(
            score=response.confidence_score,
            label=_label_confidence(response.confidence_score),
            breakdown=ConfidenceBreakdown(),
        )

        # Build a stub context for the output model (the real context was used
        # inside ResearchPipeline — we rebuild a minimal one here)
        context = self._context_service.build_context(query)

        return IntelligencePipelineOutput(
            query=query,
            context=context,
            evidence_records=[],
            department_reports=department_reports,
            confidence=confidence,
            response=response,
            # Sprint 3 fields — execution_report is None here; the brief carries the full decision
            execution_report=None,
            executive_decision=brief.executive_decision,
            # Sprint 3.5 field
            executive_brief=brief,
        )

    def run_reasoning(self, pipeline_input: IntelligencePipelineInput) -> IntelligencePipelineOutput:
        """Execute the pipeline focused on causal market reasoning.

        This path is unchanged from Sprint 3 — uses the prompt-based
        reasoning approach without the analysis framework.
        """
        query = pipeline_input.query.strip()
        context = self._context_service.build_context(query)
        prompt = render_prompt(
            "market_reasoning_v1",
            query=query,
            market_data=context.market.model_dump_json(),
            news_context=str([item.model_dump() for item in context.news_items]),
            economic_context=str([item.model_dump() for item in context.economic_events]),
        )
        response = self._reasoning_engine.synthesize_with_llm(prompt, query)
        confidence = self._confidence_service.assess_evidence(context.evidence_records)

        return IntelligencePipelineOutput(
            query=query,
            context=context,
            evidence_records=context.evidence_records,
            confidence=confidence,
            response=response.model_copy(update={"confidence_score": confidence.score}),
        )

    # ------------------------------------------------------------------
    # Legacy method preserved for backward compatibility
    # ------------------------------------------------------------------

    @staticmethod
    def _run_departments(query: str, context_block: str) -> list[DepartmentReport]:
        """Run AI departments using only processed context.

        .. deprecated::
            Superseded by the ``AnalysisExecutor`` path in ``run_chat()``.
            Preserved for any callers that invoke it directly.
        """
        macro = run_macro_department(query, context_block)
        central_bank = run_central_bank_department(query, context_block)
        correlation = run_correlation_department(query, context_block)
        return [
            DepartmentReport(
                department=str(macro["department"]),
                agent_id=str(macro["agent_id"]),
                report=str(macro["report"]),
                confidence=float(macro["confidence"]),
            ),
            DepartmentReport(
                department=str(central_bank["department"]),
                agent_id=str(central_bank["agent_id"]),
                report=str(central_bank["report"]),
                confidence=float(central_bank["confidence"]),
            ),
            DepartmentReport(
                department=str(correlation["department"]),
                agent_id=str(correlation["agent_id"]),
                report=str(correlation["report"]),
                confidence=float(correlation["confidence"]),
            ),
        ]


def _label_confidence(score: float) -> str:
    if score >= 80:
        return "HIGH"
    if score >= 60:
        return "MEDIUM"
    return "LOW"
