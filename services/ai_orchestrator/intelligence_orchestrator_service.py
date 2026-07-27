"""Application service exposing the intelligence pipeline to the API layer."""

from __future__ import annotations

from core.intelligence.pipeline.intelligence_pipeline import IntelligencePipeline
from core.intelligence.pipeline.models import IntelligencePipelineInput, IntelligencePipelineOutput
from core.intelligence.reasoning.models import IntelligenceResponse


class IntelligenceOrchestratorService:
    """Service layer between API routes and the Financial Intelligence Core."""

    def __init__(self, pipeline: IntelligencePipeline | None = None) -> None:
        self._pipeline = pipeline or IntelligencePipeline()

    def run_chat(self, query: str) -> IntelligenceResponse:
        """Run the canonical chat intelligence pipeline."""
        output = self._pipeline.run_chat(IntelligencePipelineInput(query=query))
        return output.response

    def run_reasoning(self, query: str) -> IntelligenceResponse:
        """Run the canonical market reasoning pipeline."""
        output = self._pipeline.run_reasoning(IntelligencePipelineInput(query=query))
        return output.response

    def run_council(self, query: str) -> IntelligencePipelineOutput:
        """Run the full council pipeline and return the complete typed output."""
        return self._pipeline.run_chat(IntelligencePipelineInput(query=query))
