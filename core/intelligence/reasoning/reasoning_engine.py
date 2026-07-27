"""Builds causal reasoning chains from department outputs."""

from __future__ import annotations

import json
import re

from core.intelligence.reasoning.models import (
    DepartmentReport,
    IntelligenceResponse,
    ReasoningChain,
    ReasoningStep,
)
from tools.llm_router import ask_llm


class ReasoningEngine:
    """Synthesizes department findings into explainable reasoning chains."""

    def parse_llm_response(self, raw_text: str, question: str) -> IntelligenceResponse:
        """Parse an LLM JSON response into a typed IntelligenceResponse."""
        if not raw_text:
            return IntelligenceResponse(
                executive_summary="Analysis unavailable.",
                explanation="No response generated.",
                confidence_score=0.0,
            )

        cleaned = raw_text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"```(?:json)?", "", cleaned).replace("```", "").strip()

        try:
            payload = json.loads(cleaned)
        except json.JSONDecodeError:
            return IntelligenceResponse(
                executive_summary=raw_text[:500],
                explanation=raw_text,
                confidence_score=50.0,
            )

        return IntelligenceResponse(
            executive_summary=str(payload.get("executive_summary", raw_text[:500])),
            explanation=str(payload.get("explanation", "")),
            evidence=[str(item) for item in payload.get("evidence", [])],
            risks=[str(item) for item in payload.get("risks", [])],
            alternative_scenarios=[str(item) for item in payload.get("alternative_scenarios", [])],
            confidence_score=float(payload.get("confidence_score", 50.0)),
            causal_chain=[str(item) for item in payload.get("causal_chain", [])],
            suggested_next_steps=[str(item) for item in payload.get("suggested_next_steps", [])],
        )

    def build_chain_from_steps(self, question: str, steps: list[str]) -> ReasoningChain:
        """Build a reasoning chain from plain-text causal steps."""
        reasoning_steps = [
            ReasoningStep(step_number=index + 1, cause="prior state", effect=step, confidence=65.0)
            for index, step in enumerate(steps)
        ]
        return ReasoningChain(
            question=question,
            steps=reasoning_steps,
            executive_summary=steps[0] if steps else "Insufficient reasoning chain.",
        )

    def synthesize_with_llm(self, prompt: str, question: str) -> IntelligenceResponse:
        """Generate a final typed response using the LLM router."""
        raw = ask_llm(prompt) or ""
        return self.parse_llm_response(raw, question)
