"""Chief Intelligence Officer — delegates to the Financial Intelligence Core."""

from __future__ import annotations

from services.ai_orchestrator.intelligence_orchestrator_service import IntelligenceOrchestratorService

_orchestrator = IntelligenceOrchestratorService()


def run_cio(query: str) -> dict:
    """Run the Market Intelligence Council pipeline and return a serializable response."""
    output = _orchestrator.run_council(query)
    payload = output.response.model_dump()
    payload["supporting_departments"] = [report.department for report in output.department_reports]
    payload["council_review"] = {
        "consensus_confidence": output.confidence.department_consensus or output.confidence.score,
        "supporting_departments": payload["supporting_departments"],
    }
    payload["confidence_breakdown"] = output.confidence.breakdown.model_dump()
    payload["evidence_count"] = len(output.evidence_records)
    return payload


def run_market_reasoning(query: str) -> dict:
    """Run the market reasoning pipeline and return a serializable response."""
    response = _orchestrator.run_reasoning(query)
    payload = response.model_dump()
    payload.setdefault("question", query)
    return payload


def run_chat(query: str) -> dict:
    """Run the fundamental chat pipeline and return a serializable response."""
    response = _orchestrator.run_chat(query)
    return response.model_dump()
