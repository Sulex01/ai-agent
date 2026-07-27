"""Market Correlation Department agent."""

from ai.prompts.registry import render_prompt
from tools.llm_router import ask_llm


def run_correlation_department(query: str, context: str) -> dict:
    prompt = render_prompt("correlation_v1", query=query, context=context)
    report = ask_llm(prompt) or "INSUFFICIENT DATA for correlation analysis."
    return {
        "department": "Market Correlation",
        "agent_id": "corr_v1",
        "report": report,
        "confidence": 65,
    }
