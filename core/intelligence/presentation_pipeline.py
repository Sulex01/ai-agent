"""Presentation Pipeline — intelligence communication.

This pipeline is responsible for translating an :class:`ExecutiveBrief` into
a user-facing response via the Reasoning Engine, Confidence Engine, and LLM
Formatter (CIO).

Flow::

    ExecutiveBrief             ← canonical Research Pipeline output
      ↓
    ReasoningEngine.synthesize_with_llm()   ← LLM formats the brief
      ↓
    ConfidenceEngine.assess_final_output()  ← validates confidence
      ↓
    IntelligenceResponse                    ← user-facing response

Strict Contracts
----------------
1. **Never modify ExecutiveBrief** — the Presentation Pipeline is read-only
   with respect to the brief.
2. **Never regenerate intelligence** — all reasoning has been done by the
   Research Pipeline.  The LLM receives a structured context block derived
   from the brief and formats it — it does not analyse.
3. **No department invocations** — departments belong to the Research Pipeline.
4. **No direct market API calls** — all data was already captured in the brief.

Usage::

    research = ResearchPipeline()
    brief = research.run("What is driving EURUSD lower?")

    presentation = PresentationPipeline()
    response = presentation.run(brief)
"""

from __future__ import annotations

import logging

from core.intelligence.briefing.models import ExecutiveBrief
from core.intelligence.confidence.confidence_service import ConfidenceService
from core.intelligence.memory.memory_service import MemoryService
from core.intelligence.reasoning.models import IntelligenceResponse
from core.intelligence.reasoning.reasoning_engine import ReasoningEngine

logger = logging.getLogger(__name__)


class PresentationPipeline:
    """LLM-backed presentation pipeline that formats an ExecutiveBrief.

    Parameters
    ----------
    reasoning_engine:
        Optional :class:`~core.intelligence.reasoning.reasoning_engine.ReasoningEngine`.
    confidence_service:
        Optional :class:`~core.intelligence.confidence.confidence_service.ConfidenceService`.
    memory_service:
        Optional :class:`~core.intelligence.memory.memory_service.MemoryService`.
        Used to persist the final output for future retrieval.
    """

    def __init__(
        self,
        reasoning_engine: ReasoningEngine | None = None,
        confidence_service: ConfidenceService | None = None,
        memory_service: MemoryService | None = None,
    ) -> None:
        self._reasoning_engine = reasoning_engine or ReasoningEngine()
        self._confidence_service = confidence_service or ConfidenceService()
        self._memory_service = memory_service or MemoryService()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run(
        self,
        brief: ExecutiveBrief,
        evidence_records: list | None = None,
    ) -> IntelligenceResponse:
        """Format an ExecutiveBrief into a user-facing IntelligenceResponse.

        Parameters
        ----------
        brief:
            The fully populated ExecutiveBrief from the Research Pipeline.
            This object is never modified.
        evidence_records:
            Optional verified evidence records from the Research Pipeline.
            Passed to the Confidence Engine for assessment.

        Returns
        -------
        IntelligenceResponse
            User-facing structured response from the CIO.
        """
        logger.info(
            "PresentationPipeline: presenting brief_id=%s for query=%r",
            brief.brief_id,
            brief.query[:80],
        )

        # ── Phase 1: Build CIO prompt from Executive Brief ─────────────────
        # The brief's to_presentation_context() is the ONLY bridge between
        # the Research and Presentation pipelines.  The LLM receives this
        # structured block and formats it — it does NOT perform analysis.
        presentation_context = brief.to_presentation_context()
        prompt = self._build_cio_prompt(brief.query, presentation_context, brief)
        response = self._reasoning_engine.synthesize_with_llm(prompt, brief.query)

        if not response.executive_summary:
            logger.warning(
                "PresentationPipeline: LLM returned empty summary — using brief headline."
            )
            response = IntelligenceResponse(
                executive_summary=brief.headline,
                explanation=brief.executive_summary,
                confidence_score=brief.confidence,
            )

        # ── Phase 2: Confidence Assessment ────────────────────────────────
        department_scores = [
            c.confidence for c in brief.department_contributions
        ]
        confidence = self._confidence_service.assess_final_output(
            department_scores,
            evidence_records or [],
        )

        response = response.model_copy(
            update={
                "confidence_score": confidence.score,
                "supporting_departments": [
                    c.department_name for c in brief.department_contributions
                ],
            }
        )

        # ── Phase 3: Persist to Memory ────────────────────────────────────
        market_regime = brief.executive_decision.market_bias.value
        self._memory_service.store(
            brief.query,
            response.executive_summary,
            confidence=confidence.score,
            regime=market_regime,
        )

        logger.info(
            "PresentationPipeline: response produced — confidence=%.1f.",
            confidence.score,
        )
        return response

    # ------------------------------------------------------------------
    # Internal: CIO prompt builder
    # ------------------------------------------------------------------

    @staticmethod
    def _build_cio_prompt(
        query: str,
        presentation_context: str,
        brief: ExecutiveBrief,
    ) -> str:
        """Build the CIO synthesis prompt from the structured brief context.

        The LLM receives pre-structured intelligence produced by the Research
        Pipeline.  Its role is to translate this structure into professional
        natural language.

        Critical rules embedded in the prompt
        --------------------------------------
        - Never invent data not present in the structured context
        - Use the exact confidence score from the brief
        - Preserve the bias direction and target as stated
        - Do not introduce additional analysis or opinions
        """
        partial_note = ""
        if brief.is_partial:
            partial_note = (
                f"\nIMPORTANT: {brief.failed_department_count} department(s) failed. "
                "Do not speculate about their findings. "
                "Acknowledge partial intelligence in your response.\n"
            )

        conflict_note = ""
        if brief.conflict_count > 0:
            conflict_note = (
                f"\nNOTE: {brief.conflict_count} cross-department conflict(s) detected. "
                "Ensure alternative scenarios are accurately represented.\n"
            )

        return f"""You are the Chief Intelligence Officer of FIOS.

Your role is to format the following pre-computed institutional intelligence into a clear,
professional response for the user.

CRITICAL RULES:
1. You are NOT performing analysis — the analysis is complete.
2. You are ONLY translating structured intelligence into professional natural language.
3. Never invent, assume, or embellish data not explicitly present in the context below.
4. Use the exact confidence score: {brief.confidence:.1f}/100
5. Preserve the bias direction: {brief.market_bias.value} on {brief.bias_target or 'general market'}.
{partial_note}{conflict_note}
USER QUESTION: {query}

INSTITUTIONAL INTELLIGENCE:
{presentation_context}

Return JSON with the following keys:
- executive_summary        (1–3 sentence professional summary of the decision)
- explanation              (detailed narrative expanding on the evidence and reasoning)
- evidence                 (array — exact supporting evidence points from the intelligence above)
- risks                    (array — escalated risks from the intelligence, word-for-word)
- alternative_scenarios    (array — competing views from conflicting departments)
- confidence_score         (number — use {brief.confidence:.1f} exactly)
- causal_chain             (array — ordered cause-effect steps explaining the {brief.market_bias.value} bias)
- suggested_next_steps     (array — what the trader/analyst should monitor next)"""
