"""Pipeline integration tests — verifies full Sprint 3/3.5 data flow.

These tests exercise IntelligencePipeline end-to-end with all external
dependencies mocked: LLM, APIs, database. They confirm:

1. The new analysis framework integrates correctly into the pipeline.
2. run_reasoning() remains fully backward-compatible (unmodified path).
3. The pipeline output contains the Sprint 3.5 executive_brief field.
4. Department failures in the executor do not crash the pipeline.
5. The executive_decision is correctly populated in the output.

Note (Sprint 3.5): IntelligenceGraph is now imported in research_pipeline,
not in intelligence_pipeline. Patches are updated accordingly.
"""

from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import MagicMock, patch, AsyncMock
from uuid import uuid4

import pytest

from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.executor import AnalysisExecutor
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.analysis.result import (
    DepartmentDecision,
    ExecutionReport,
    SignalDirection,
)
from core.intelligence.briefing.models import ExecutiveBrief
from core.intelligence.confidence.models import ConfidenceAssessment, ConfidenceBreakdown
from core.intelligence.context.models import IntelligenceContext, MarketSnapshotSummary
from core.intelligence.pipeline.intelligence_pipeline import IntelligencePipeline
from core.intelligence.pipeline.models import IntelligencePipelineInput, IntelligencePipelineOutput
from core.intelligence.reasoning.models import IntelligenceResponse


# ---------------------------------------------------------------------------
# Shared stubs & fixtures
# ---------------------------------------------------------------------------


def _make_context(query: str = "What is driving EURUSD lower?") -> IntelligenceContext:
    return IntelligenceContext(
        query=query,
        market=MarketSnapshotSummary(regime="TRENDING"),
    )


def _make_confidence() -> ConfidenceAssessment:
    return ConfidenceAssessment(
        score=72.5,
        label="MEDIUM",
        breakdown=ConfidenceBreakdown(),
    )


def _make_intelligence_response() -> IntelligenceResponse:
    return IntelligenceResponse(
        executive_summary="USD strengthened due to hawkish Fed expectations.",
        explanation="Rate differentials favor USD across G10.",
        confidence_score=72.5,
    )


def _make_decision(dept_id: str, bias: SignalDirection = SignalDirection.BULLISH) -> DepartmentDecision:
    return DepartmentDecision(
        department_id=dept_id,
        department_name=f"Dept {dept_id}",
        department_weight=0.90,
        market_bias=bias,
        confidence=75.0,
        priority=90,
    )


class _StubDepartment(BaseAnalysisDepartment):
    def __init__(self, dept_id: str, bias: SignalDirection = SignalDirection.BULLISH):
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
        return _make_decision(self._id, self._bias)


class _FailingStubDepartment(BaseAnalysisDepartment):
    @property
    def department_id(self) -> str:
        return "failing_stub_v1"

    @property
    def department_name(self) -> str:
        return "Failing Stub"

    @property
    def department_weight(self) -> float:
        return 0.50

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        raise RuntimeError("Simulated department failure in integration test.")


def _build_stub_registry(*dept_ids: str) -> AnalysisRegistry:
    registry = AnalysisRegistry()
    for dept_id in dept_ids:
        registry.register(_StubDepartment(dept_id))
    return registry


def _build_pipeline_with_stubs(*dept_ids: str) -> IntelligencePipeline:
    """Build a pipeline with stub services and stub departments."""
    registry = _build_stub_registry(*dept_ids)
    executor = AnalysisExecutor(registry=registry, timeout_seconds=10.0)

    mock_context_service = MagicMock()
    mock_context_service.build_context.return_value = _make_context()

    mock_evidence_service = MagicMock()
    mock_evidence_service.extract_from_text.return_value = []
    mock_evidence_service.verify_records.return_value = []

    mock_memory_service = MagicMock()
    mock_memory_service.search.return_value = None
    mock_memory_service.store.return_value = None

    mock_knowledge_service = MagicMock()
    mock_knowledge_service.build_snapshot_from_graph.return_value = None

    mock_confidence_service = MagicMock()
    mock_confidence_service.assess_final_output.return_value = _make_confidence()
    mock_confidence_service.assess_evidence.return_value = _make_confidence()

    mock_reasoning_engine = MagicMock()
    mock_reasoning_engine.synthesize_with_llm.return_value = _make_intelligence_response()

    return IntelligencePipeline(
        context_service=mock_context_service,
        evidence_service=mock_evidence_service,
        memory_service=mock_memory_service,
        knowledge_service=mock_knowledge_service,
        confidence_service=mock_confidence_service,
        reasoning_engine=mock_reasoning_engine,
        analysis_registry=registry,
        analysis_executor=executor,
    )


# ---------------------------------------------------------------------------
# Integration tests
# ---------------------------------------------------------------------------


def test_run_chat_returns_intelligence_pipeline_output():
    pipeline = _build_pipeline_with_stubs("macro_v1", "central_bank_v1")
    with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
        output = pipeline.run_chat(IntelligencePipelineInput(query="What is driving EURUSD?"))
    assert isinstance(output, IntelligencePipelineOutput)
    assert output.query == "What is driving EURUSD?"


def test_run_chat_response_has_executive_summary():
    pipeline = _build_pipeline_with_stubs("macro_v1")
    with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
        output = pipeline.run_chat(IntelligencePipelineInput(query="EURUSD analysis?"))
    assert output.response.executive_summary != ""


def test_run_chat_populates_execution_report():
    """Sprint 3.5: executive_brief supersedes raw execution_report in the delegating pipeline."""
    pipeline = _build_pipeline_with_stubs("macro_v1", "central_bank_v1")
    with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
        output = pipeline.run_chat(IntelligencePipelineInput(query="USD?"))
    # The delegating pipeline carries full structured intelligence via executive_brief
    assert output.executive_brief is not None
    assert output.executive_brief.department_count == 2


def test_run_chat_populates_executive_decision():
    """Sprint 3/3.5: executive_decision must be present and non-None."""
    pipeline = _build_pipeline_with_stubs("macro_v1", "central_bank_v1")
    with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
        output = pipeline.run_chat(IntelligencePipelineInput(query="USD?"))
    assert output.executive_decision is not None
    # Bias comes from all-bullish stub departments
    assert output.executive_decision.market_bias == SignalDirection.BULLISH


def test_run_chat_department_reports_backward_compat():
    """department_reports list must still be populated (backward compat)."""
    pipeline = _build_pipeline_with_stubs("macro_v1", "correlation_v1")
    with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
        output = pipeline.run_chat(IntelligencePipelineInput(query="Correlations?"))
    assert len(output.department_reports) == 2
    dept_ids = {r.agent_id for r in output.department_reports}
    assert "macro_v1" in dept_ids
    assert "correlation_v1" in dept_ids


def test_run_chat_failing_department_does_not_crash_pipeline():
    """A failing department must not propagate an exception through the pipeline."""
    registry = AnalysisRegistry()
    registry.register(_StubDepartment("macro_v1"))
    registry.register(_FailingStubDepartment())

    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)

    mock_context_service = MagicMock()
    mock_context_service.build_context.return_value = _make_context()
    mock_evidence_service = MagicMock()
    mock_evidence_service.extract_from_text.return_value = []
    mock_evidence_service.verify_records.return_value = []
    mock_memory_service = MagicMock()
    mock_memory_service.search.return_value = None
    mock_memory_service.store.return_value = None
    mock_knowledge_service = MagicMock()
    mock_knowledge_service.build_snapshot_from_graph.return_value = None
    mock_confidence_service = MagicMock()
    mock_confidence_service.assess_final_output.return_value = _make_confidence()
    mock_reasoning_engine = MagicMock()
    mock_reasoning_engine.synthesize_with_llm.return_value = _make_intelligence_response()

    pipeline = IntelligencePipeline(
        context_service=mock_context_service,
        evidence_service=mock_evidence_service,
        memory_service=mock_memory_service,
        knowledge_service=mock_knowledge_service,
        confidence_service=mock_confidence_service,
        reasoning_engine=mock_reasoning_engine,
        analysis_registry=registry,
        analysis_executor=executor,
    )

    with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
        output = pipeline.run_chat(IntelligencePipelineInput(query="Failure isolation test."))

    # Pipeline must not raise — failure isolation confirmed via executive_brief
    assert output.executive_brief is not None
    assert output.executive_brief.is_partial is True          # 1 failure detected
    assert output.executive_brief.failed_department_count == 1
    assert output.executive_brief.department_count == 1       # 1 succeeded
    assert output.response is not None


def test_run_reasoning_backward_compatible():
    """run_reasoning() path must remain unchanged — no new fields required."""
    mock_context_service = MagicMock()
    mock_context_service.build_context.return_value = _make_context()

    mock_reasoning_engine = MagicMock()
    mock_reasoning_engine.synthesize_with_llm.return_value = _make_intelligence_response()

    mock_confidence_service = MagicMock()
    mock_confidence_service.assess_evidence.return_value = _make_confidence()

    pipeline = IntelligencePipeline(
        context_service=mock_context_service,
        reasoning_engine=mock_reasoning_engine,
        confidence_service=mock_confidence_service,
    )

    with patch("core.intelligence.pipeline.intelligence_pipeline.render_prompt", return_value="prompt"):
        output = pipeline.run_reasoning(IntelligencePipelineInput(query="Why did USD rally?"))

    assert isinstance(output, IntelligencePipelineOutput)
    assert output.response.executive_summary == "USD strengthened due to hawkish Fed expectations."
    # Sprint 3/3.5 fields are None on the reasoning path (backward compat)
    assert output.execution_report is None
    assert output.executive_decision is None
    assert output.executive_brief is None


def test_pipeline_output_confidence_comes_from_confidence_service():
    """The pipeline confidence score must come from ConfidenceService, not from department raw scores."""
    mock_context_service = MagicMock()
    mock_context_service.build_context.return_value = _make_context()
    mock_evidence_service = MagicMock()
    mock_evidence_service.extract_from_text.return_value = []
    mock_evidence_service.verify_records.return_value = []
    mock_memory_service = MagicMock()
    mock_memory_service.search.return_value = None
    mock_memory_service.store.return_value = None
    mock_knowledge_service = MagicMock()
    mock_knowledge_service.build_snapshot_from_graph.return_value = None

    expected_score = 88.0
    mock_confidence_service = MagicMock()
    mock_confidence_service.assess_final_output.return_value = ConfidenceAssessment(
        score=expected_score,
        label="HIGH",
        breakdown=ConfidenceBreakdown(),
    )

    mock_reasoning_engine = MagicMock()
    mock_reasoning_engine.synthesize_with_llm.return_value = _make_intelligence_response()

    registry = _build_stub_registry("macro_v1")
    executor = AnalysisExecutor(registry=registry, timeout_seconds=5.0)

    pipeline = IntelligencePipeline(
        context_service=mock_context_service,
        evidence_service=mock_evidence_service,
        memory_service=mock_memory_service,
        knowledge_service=mock_knowledge_service,
        confidence_service=mock_confidence_service,
        reasoning_engine=mock_reasoning_engine,
        analysis_registry=registry,
        analysis_executor=executor,
    )

    with patch("core.intelligence.research_pipeline.IntelligenceGraph"):
        output = pipeline.run_chat(IntelligencePipelineInput(query="Confidence test."))

    assert output.confidence.score == expected_score
    assert output.response.confidence_score == expected_score
