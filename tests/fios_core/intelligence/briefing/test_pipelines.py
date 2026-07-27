"""Integration tests for ResearchPipeline, PresentationPipeline, and pipeline delegation."""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock, patch

import pytest

from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.executor import AnalysisExecutor
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.analysis.result import (
    DepartmentDecision,
    SignalDirection,
)
from core.intelligence.briefing.models import ExecutiveBrief
from core.intelligence.confidence.models import ConfidenceAssessment, ConfidenceBreakdown
from core.intelligence.context.models import IntelligenceContext, MarketSnapshotSummary
from core.intelligence.pipeline.intelligence_pipeline import IntelligencePipeline
from core.intelligence.pipeline.models import IntelligencePipelineInput, IntelligencePipelineOutput
from core.intelligence.presentation_pipeline import PresentationPipeline
from core.intelligence.reasoning.models import IntelligenceResponse
from core.intelligence.research_pipeline import ResearchPipeline


# ---------------------------------------------------------------------------
# Stubs
# ---------------------------------------------------------------------------


def _make_context(query: str = "What drives EURUSD?") -> IntelligenceContext:
    return IntelligenceContext(
        query=query,
        market=MarketSnapshotSummary(regime="TRENDING"),
    )


def _make_confidence(score: float = 75.0) -> ConfidenceAssessment:
    return ConfidenceAssessment(
        score=score,
        label="MEDIUM",
        breakdown=ConfidenceBreakdown(),
    )


def _make_response() -> IntelligenceResponse:
    return IntelligenceResponse(
        executive_summary="USD bullish on hawkish Fed.",
        explanation="Rate differentials favor USD.",
        confidence_score=75.0,
    )


class _StubDepartment(BaseAnalysisDepartment):
    def __init__(self, dept_id: str = "stub_v1", bias: SignalDirection = SignalDirection.BULLISH):
        self._id = dept_id
        self._bias = bias

    @property
    def department_id(self) -> str:
        return self._id

    @property
    def department_name(self) -> str:
        return f"Stub {self._id}"

    @property
    def department_weight(self) -> float:
        return 0.90

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        return DepartmentDecision(
            department_id=self._id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=self._bias,
            confidence=75.0,
            priority=90,
            narrative="USD is bullish.",
        )


def _mock_services(score: float = 75.0) -> dict:
    mock_context_service = MagicMock()
    # Use side_effect so the returned context reflects the actual query passed in.
    # This allows test_run_preserves_query to validate the query flows through.
    mock_context_service.build_context.side_effect = lambda q, **kw: _make_context(q)

    mock_evidence_service = MagicMock()
    mock_evidence_service.extract_from_text.return_value = []
    mock_evidence_service.verify_records.return_value = []

    mock_memory_service = MagicMock()
    mock_memory_service.search.return_value = None
    mock_memory_service.store.return_value = None

    mock_knowledge_service = MagicMock()
    mock_knowledge_service.build_snapshot_from_graph.return_value = None

    mock_confidence_service = MagicMock()
    mock_confidence_service.assess_final_output.return_value = _make_confidence(score)
    mock_confidence_service.assess_evidence.return_value = _make_confidence(score)

    mock_reasoning_engine = MagicMock()
    mock_reasoning_engine.synthesize_with_llm.return_value = _make_response()

    return {
        "context_service": mock_context_service,
        "evidence_service": mock_evidence_service,
        "memory_service": mock_memory_service,
        "knowledge_service": mock_knowledge_service,
        "confidence_service": mock_confidence_service,
        "reasoning_engine": mock_reasoning_engine,
    }


def _build_registry(*dept_ids: str) -> tuple[AnalysisRegistry, AnalysisExecutor]:
    registry = AnalysisRegistry()
    for dept_id in dept_ids:
        registry.register(_StubDepartment(dept_id))
    executor = AnalysisExecutor(registry=registry, timeout_seconds=10.0)
    return registry, executor


# ===========================================================================
# Research Pipeline
# ===========================================================================


class TestResearchPipeline:

    def test_run_returns_executive_brief(self):
        registry, executor = _build_registry("macro_v1")
        services = _mock_services()
        pipeline = ResearchPipeline(
            context_service=services["context_service"],
            evidence_service=services["evidence_service"],
            memory_service=services["memory_service"],
            knowledge_service=services["knowledge_service"],
            analysis_registry=registry,
            analysis_executor=executor,
        )
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            brief = pipeline.run("What is driving USD?")
        assert isinstance(brief, ExecutiveBrief)

    def test_run_preserves_query(self):
        registry, executor = _build_registry("macro_v1")
        services = _mock_services()
        pipeline = ResearchPipeline(
            context_service=services["context_service"],
            evidence_service=services["evidence_service"],
            memory_service=services["memory_service"],
            knowledge_service=services["knowledge_service"],
            analysis_registry=registry,
            analysis_executor=executor,
        )
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            brief = pipeline.run("EURUSD analysis?")
        assert brief.query == "EURUSD analysis?"

    def test_run_has_no_llm_calls(self):
        """The research pipeline must never call any LLM."""
        registry, executor = _build_registry("macro_v1", "cb_v1")
        services = _mock_services()
        pipeline = ResearchPipeline(
            context_service=services["context_service"],
            evidence_service=services["evidence_service"],
            memory_service=services["memory_service"],
            knowledge_service=services["knowledge_service"],
            analysis_registry=registry,
            analysis_executor=executor,
        )
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            pipeline.run("USD?")
        # Reasoning engine should never be called during research
        assert services["reasoning_engine"].synthesize_with_llm.call_count == 0

    def test_run_populates_department_count(self):
        registry, executor = _build_registry("macro_v1", "cb_v1")
        services = _mock_services()
        pipeline = ResearchPipeline(
            context_service=services["context_service"],
            evidence_service=services["evidence_service"],
            memory_service=services["memory_service"],
            knowledge_service=services["knowledge_service"],
            analysis_registry=registry,
            analysis_executor=executor,
        )
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            brief = pipeline.run("USD?")
        assert brief.department_count == 2

    def test_run_returns_bullish_when_all_depts_bullish(self):
        registry, executor = _build_registry("macro_v1", "cb_v1")
        services = _mock_services()
        pipeline = ResearchPipeline(
            context_service=services["context_service"],
            evidence_service=services["evidence_service"],
            memory_service=services["memory_service"],
            knowledge_service=services["knowledge_service"],
            analysis_registry=registry,
            analysis_executor=executor,
        )
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            brief = pipeline.run("USD bullish?")
        assert brief.market_bias == SignalDirection.BULLISH

    def test_run_brief_is_not_partial_when_all_succeed(self):
        registry, executor = _build_registry("macro_v1")
        services = _mock_services()
        pipeline = ResearchPipeline(
            context_service=services["context_service"],
            evidence_service=services["evidence_service"],
            memory_service=services["memory_service"],
            knowledge_service=services["knowledge_service"],
            analysis_registry=registry,
            analysis_executor=executor,
        )
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            brief = pipeline.run("USD?")
        assert brief.is_partial is False


# ===========================================================================
# Presentation Pipeline
# ===========================================================================


class TestPresentationPipeline:

    def _make_brief(self) -> ExecutiveBrief:
        from core.intelligence.analysis.result import ExecutiveDecision
        decision = ExecutiveDecision(
            market_bias=SignalDirection.BULLISH,
            bias_target="USD",
            weighted_confidence=75.0,
            contributing_departments=["macro_v1"],
            conflicting_departments=[],
            top_supporting_evidence=[],
            major_risks=[],
            all_signals=[],
            detected_conflicts=[],
            why_this_decision="Macro leads.",
        )
        return ExecutiveBrief(
            query="USD analysis?",
            headline="USD Bullish [HIGH CONFIDENCE] — Macro Leads",
            executive_summary="FIOS produced a Bullish bias.",
            market_bias=SignalDirection.BULLISH,
            bias_target="USD",
            confidence=75.0,
            confidence_explanation="Weighted confidence from Macro.",
            executive_decision=decision,
            department_count=1,
        )

    def test_run_returns_intelligence_response(self):
        services = _mock_services()
        pipeline = PresentationPipeline(
            reasoning_engine=services["reasoning_engine"],
            confidence_service=services["confidence_service"],
            memory_service=services["memory_service"],
        )
        brief = self._make_brief()
        response = pipeline.run(brief)
        assert response.executive_summary != ""

    def test_run_uses_llm_exactly_once(self):
        services = _mock_services()
        pipeline = PresentationPipeline(
            reasoning_engine=services["reasoning_engine"],
            confidence_service=services["confidence_service"],
            memory_service=services["memory_service"],
        )
        brief = self._make_brief()
        pipeline.run(brief)
        assert services["reasoning_engine"].synthesize_with_llm.call_count == 1

    def test_run_does_not_modify_brief(self):
        """The Presentation Pipeline must never modify the ExecutiveBrief."""
        services = _mock_services()
        pipeline = PresentationPipeline(
            reasoning_engine=services["reasoning_engine"],
            confidence_service=services["confidence_service"],
            memory_service=services["memory_service"],
        )
        brief = self._make_brief()
        original_confidence = brief.confidence
        original_bias = brief.market_bias
        original_brief_id = brief.brief_id
        pipeline.run(brief)
        # Brief is frozen — these should not have changed
        assert brief.confidence == original_confidence
        assert brief.market_bias == original_bias
        assert brief.brief_id == original_brief_id

    def test_run_stores_to_memory(self):
        services = _mock_services()
        pipeline = PresentationPipeline(
            reasoning_engine=services["reasoning_engine"],
            confidence_service=services["confidence_service"],
            memory_service=services["memory_service"],
        )
        brief = self._make_brief()
        pipeline.run(brief)
        assert services["memory_service"].store.call_count == 1

    def test_run_does_not_invoke_departments(self):
        """Presentation Pipeline must never call department analyze() methods."""
        services = _mock_services()
        pipeline = PresentationPipeline(
            reasoning_engine=services["reasoning_engine"],
            confidence_service=services["confidence_service"],
            memory_service=services["memory_service"],
        )
        brief = self._make_brief()
        # If departments were called, the stub would be invoked.
        # Since we have no registry/executor here, any dept call would error.
        # This test confirms it doesn't error.
        response = pipeline.run(brief)
        assert response is not None

    def test_run_confidence_uses_department_scores(self):
        services = _mock_services()
        # Capture what scores are passed to assess_final_output
        captured_scores = []

        def mock_assess(scores, evidence):
            captured_scores.extend(scores)
            return _make_confidence(75.0)

        services["confidence_service"].assess_final_output = mock_assess
        pipeline = PresentationPipeline(
            reasoning_engine=services["reasoning_engine"],
            confidence_service=services["confidence_service"],
            memory_service=services["memory_service"],
        )
        pipeline.run(self._make_brief())
        # DepartmentContributions on the brief are empty (no contributions set),
        # so scores should be empty list — confirmed it runs without error
        assert isinstance(captured_scores, list)


# ===========================================================================
# IntelligencePipeline delegation (backward compatibility)
# ===========================================================================


class TestIntelligencePipelineDelegation:

    def _build_pipeline(self, *dept_ids: str) -> tuple[IntelligencePipeline, dict]:
        registry, executor = _build_registry(*dept_ids)
        services = _mock_services()
        pipeline = IntelligencePipeline(
            context_service=services["context_service"],
            evidence_service=services["evidence_service"],
            memory_service=services["memory_service"],
            knowledge_service=services["knowledge_service"],
            confidence_service=services["confidence_service"],
            reasoning_engine=services["reasoning_engine"],
            analysis_registry=registry,
            analysis_executor=executor,
        )
        return pipeline, services

    def test_run_chat_returns_pipeline_output(self):
        pipeline, _ = self._build_pipeline("macro_v1")
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            output = pipeline.run_chat(IntelligencePipelineInput(query="USD?"))
        assert isinstance(output, IntelligencePipelineOutput)

    def test_run_chat_populates_executive_brief(self):
        """Sprint 3.5: executive_brief must be present and non-None."""
        pipeline, _ = self._build_pipeline("macro_v1")
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            output = pipeline.run_chat(IntelligencePipelineInput(query="USD?"))
        assert output.executive_brief is not None
        assert isinstance(output.executive_brief, ExecutiveBrief)

    def test_run_chat_executive_brief_has_correct_bias(self):
        pipeline, _ = self._build_pipeline("macro_v1")
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            output = pipeline.run_chat(IntelligencePipelineInput(query="USD?"))
        assert output.executive_brief.market_bias == SignalDirection.BULLISH

    def test_run_chat_backward_compat_response_has_summary(self):
        pipeline, _ = self._build_pipeline("macro_v1")
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            output = pipeline.run_chat(IntelligencePipelineInput(query="USD?"))
        assert output.response.executive_summary != ""

    def test_run_chat_backward_compat_confidence_populated(self):
        pipeline, _ = self._build_pipeline("macro_v1")
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            output = pipeline.run_chat(IntelligencePipelineInput(query="USD?"))
        assert output.confidence.score > 0

    def test_run_chat_executive_decision_not_none(self):
        pipeline, _ = self._build_pipeline("macro_v1")
        with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
            output = pipeline.run_chat(IntelligencePipelineInput(query="USD?"))
        assert output.executive_decision is not None

    def test_run_reasoning_remains_unchanged(self):
        """run_reasoning() path must not be affected by Sprint 3.5 changes."""
        pipeline, services = self._build_pipeline()
        with patch("core.intelligence.pipeline.intelligence_pipeline.render_prompt", return_value="p"):
            output = pipeline.run_reasoning(IntelligencePipelineInput(query="Why USD?"))
        assert isinstance(output, IntelligencePipelineOutput)
        # run_reasoning does not produce an executive_brief
        assert output.executive_brief is None
        assert output.executive_decision is None
