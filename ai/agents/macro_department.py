"""Macroeconomic Research Department agent."""

from ai.prompts.registry import render_prompt
from tools.llm_router import ask_llm


def run_macro_department(query: str, context: str) -> dict:
    prompt = render_prompt("macro_analysis_v1", query=query, context=context)
    report = ask_llm(prompt) or "INSUFFICIENT DATA for macro analysis."
    return {
        "department": "Macroeconomic Research",
        "agent_id": "macro_v1",
        "report": report,
        "confidence": 70,
    }
