"""Central Bank Intelligence Department agent."""

from ai.prompts.registry import render_prompt
from tools.llm_router import ask_llm


def run_central_bank_department(query: str, context: str) -> dict:
    prompt = render_prompt("central_bank_v1", query=query, context=context)
    report = ask_llm(prompt) or "INSUFFICIENT DATA for central bank analysis."
    return {
        "department": "Central Bank Intelligence",
        "agent_id": "cb_v1",
        "report": report,
        "confidence": 68,
    }
