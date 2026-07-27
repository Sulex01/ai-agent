from ai.registries.agent_registry import list_agents, get_agent
from ai.prompts.registry import get_prompt, PROMPTS
from ai.agents.market_intelligence_council import run_council


def test_agent_registry_has_departments():
    agents = list_agents()
    names = [a["name"] for a in agents]
    assert "Chief Intelligence Officer" in names
    assert "Macro Analyst" in names
    assert "Central Bank Analyst" in names
    assert "Correlation Analyst" in names


def test_prompt_registry():
    prompt = get_prompt("cio_synthesis_v1")
    assert prompt["owner"] == "chief-intelligence-officer"
    assert len(PROMPTS) >= 5


def test_council_review():
    reports = [
        {"department": "Macro", "report": "bullish USD", "confidence": 75},
        {"department": "CB", "report": "hawkish Fed", "confidence": 80},
    ]
    result = run_council(reports)
    assert result["council_verdict"] in ("APPROVED", "LOW_CONFIDENCE")
    assert result["consensus_confidence"] > 0
