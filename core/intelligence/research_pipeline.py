"""Research Pipeline — pure institutional intelligence generation.

This pipeline is responsible for producing an :class:`ExecutiveBrief` from
a user query.  It contains ZERO LLM calls.

Flow::

    query
      ↓
    EvidenceService.extract_from_text()
      ↓
    EvidenceService.verify_records()
      ↓
    ContextService.build_context()
      ↓
    KnowledgeService.build_snapshot_from_graph()
      ↓
    MemoryService.search()
      ↓
    AnalysisExecutor.execute()           ← asyncio.gather(), parallel
      ↓
    InstitutionalDecisionEngine.decide() ← deterministic, weighted
      ↓
    ExecutiveBriefBuilder.build()        ← deterministic, no LLM
      ↓
    ExecutiveBrief                       ← canonical output

Architecture
------------
The Research Pipeline is a standalone orchestration module.  It does not
depend on the Presentation Pipeline and can be invoked independently.

This separation enables:

- **Offline intelligence generation** — run the pipeline without LLM access
- **Research caching** — store and replay ExecutiveBrief objects
- **Unit testing without LLM mocks** — the entire research path is deterministic
- **Clean horizontal scaling** — research workers and presentation workers
  can scale independently

Usage::

    pipeline = ResearchPipeline()
    brief = pipeline.run(query="What is driving EURUSD lower?")
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import logging

from core.intelligence.analysis.executor import AnalysisExecutor
from core.intelligence.analysis.institutional_decision_engine import InstitutionalDecisionEngine
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.briefing.builder import ExecutiveBriefBuilder
from core.intelligence.briefing.models import ExecutiveBrief
from core.intelligence.confidence.confidence_service import ConfidenceService
from core.intelligence.context.context_service import ContextService
from core.intelligence.evidence.evidence_service import EvidenceService
from core.intelligence.knowledge.knowledge_service import KnowledgeService
from core.intelligence.memory.memory_service import MemoryService
from tools.intelligence_graph import IntelligenceGraph

logger = logging.getLogger(__name__)


def _build_default_registry() -> AnalysisRegistry:
    """Build and populate the canonical department registry."""
    from core.intelligence.analysis.departments import (
        CentralBankAnalysisDepartment,
        CorrelationAnalysisDepartment,
        MacroAnalysisDepartment,
    )
    registry = AnalysisRegistry()
    registry.register(MacroAnalysisDepartment())
    registry.register(CentralBankAnalysisDepartment())
    registry.register(CorrelationAnalysisDepartment())
    return registry


class ResearchPipeline:
    """Pure intelligence generation pipeline — no LLM dependency.

    Parameters
    ----------
    context_service:
        Optional :class:`~core.intelligence.context.context_service.ContextService`.
    evidence_service:
        Optional :class:`~core.intelligence.evidence.evidence_service.EvidenceService`.
    memory_service:
        Optional :class:`~core.intelligence.memory.memory_service.MemoryService`.
    knowledge_service:
        Optional :class:`~core.intelligence.knowledge.knowledge_service.KnowledgeService`.
    analysis_registry:
        Optional pre-populated :class:`~core.intelligence.analysis.registry.AnalysisRegistry`.
        Defaults to the standard three-department registry.
    analysis_executor:
        Optional :class:`~core.intelligence.analysis.executor.AnalysisExecutor`.
    decision_engine:
        Optional :class:`~core.intelligence.analysis.institutional_decision_engine.InstitutionalDecisionEngine`.
    brief_builder:
        Optional :class:`~core.intelligence.briefing.builder.ExecutiveBriefBuilder`.
    executor_timeout_seconds:
        Per-department async timeout.  Default: ``30.0``.
    """

    def __init__(
        self,
        context_service: ContextService | None = None,
        evidence_service: EvidenceService | None = None,
        memory_service: MemoryService | None = None,
        knowledge_service: KnowledgeService | None = None,
        analysis_registry: AnalysisRegistry | None = None,
        analysis_executor: AnalysisExecutor | None = None,
        decision_engine: InstitutionalDecisionEngine | None = None,
        brief_builder: ExecutiveBriefBuilder | None = None,
        executor_timeout_seconds: float = 30.0,
    ) -> None:
        self._context_service = context_service or ContextService()
        self._evidence_service = evidence_service or EvidenceService()
        self._memory_service = memory_service or MemoryService()
        self._knowledge_service = knowledge_service or KnowledgeService()
        self._decision_engine = decision_engine or InstitutionalDecisionEngine()
        self._brief_builder = brief_builder or ExecutiveBriefBuilder()

        registry = analysis_registry or _build_default_registry()
        self._analysis_executor = analysis_executor or AnalysisExecutor(
            registry=registry,
            timeout_seconds=executor_timeout_seconds,
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run(self, query: str) -> ExecutiveBrief:
        """Execute the full research pipeline and return an ExecutiveBrief.

        This method is synchronous to preserve compatibility with the existing
        IntelligencePipeline interface.  The async executor is bridged via
        :meth:`_run_executor_async`.

        Parameters
        ----------
        query:
            The user's research query.

        Returns
        -------
        ExecutiveBrief
            Fully populated, LLM-free intelligence brief.
        """
        query = query.strip()
        logger.info("ResearchPipeline: starting for query=%r", query[:80])

        # ── Phase 1: Evidence ────────────────────────────────────────────────
        context = self._context_service.build_context(query)
        evidence_records = self._evidence_service.extract_from_text(
            context.to_prompt_block(),
            source_name="FIOS Context Engine",
            provider="fios-context-engine",
        )
        verified_records = self._evidence_service.verify_records(evidence_records)
        context = self._context_service.build_context(
            query, evidence_records=verified_records
        )

        # ── Phase 2: Knowledge & Memory ──────────────────────────────────────
        self._knowledge_service.build_snapshot_from_graph(IntelligenceGraph())
        self._memory_service.search(query)  # warm memory; result used by Presentation

        # ── Phase 3: Parallel Analysis ───────────────────────────────────────
        execution_report = self._run_executor_async(context)
        logger.info(
            "ResearchPipeline: executor complete — %d succeeded, %d failed.",
            execution_report.success_count,
            execution_report.failure_count,
        )

        # ── Phase 4: Institutional Decision ──────────────────────────────────
        executive_decision = self._decision_engine.decide(execution_report.decisions)
        logger.info(
            "ResearchPipeline: decision — bias=%s, confidence=%.1f.",
            executive_decision.market_bias.value,
            executive_decision.weighted_confidence,
        )

        # ── Phase 5: Executive Brief ──────────────────────────────────────────
        brief = self._brief_builder.build(
            executive_decision=executive_decision,
            execution_report=execution_report,
            context=context,
        )
        logger.info(
            "ResearchPipeline: brief produced — id=%s.", brief.brief_id
        )
        return brief

    # ------------------------------------------------------------------
    # Async bridge (identical pattern to IntelligencePipeline)
    # ------------------------------------------------------------------

    def _run_executor_async(
        self,
        context: "core.intelligence.context.models.IntelligenceContext",  # type: ignore[name-defined]
    ) -> "core.intelligence.analysis.result.ExecutionReport":  # type: ignore[name-defined]
        """Bridge the async executor into the synchronous pipeline."""
        try:
            running_loop = asyncio.get_running_loop()
        except RuntimeError:
            running_loop = None

        try:
            if running_loop is not None:
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                    future = pool.submit(
                        asyncio.run,
                        self._analysis_executor.execute(context),
                    )
                    return future.result()
            else:
                return asyncio.run(self._analysis_executor.execute(context))
        except Exception as exc:
            logger.error(
                "ResearchPipeline: executor failed — %s", exc, exc_info=True
            )
            from core.intelligence.analysis.result import ExecutionReport
            return ExecutionReport(query=context.query)
