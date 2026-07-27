"""Agent registry per ACIB standards."""

AGENTS = {
    "chief_intelligence_officer": {
        "agent_id": "cio_v1",
        "name": "Chief Intelligence Officer",
        "department": "AI Executive Office",
        "version": "1.0",
        "capabilities": ["synthesis", "conflict_resolution", "executive_summary"],
        "required_context": ["department_reports", "market_data"],
        "allowed_tools": ["llm"],
        "prompt_id": "cio_synthesis_v1",
    },
    "macro_analyst": {
        "agent_id": "macro_v1",
        "name": "Macro Analyst",
        "department": "Macroeconomic Research",
        "version": "1.0",
        "capabilities": ["inflation_analysis", "gdp_analysis", "employment_analysis", "currency_forecast"],
        "required_context": ["economic_calendar", "market_data"],
        "allowed_tools": ["llm", "economic_calendar"],
        "prompt_id": "macro_analysis_v1",
    },
    "central_bank_analyst": {
        "agent_id": "cb_v1",
        "name": "Central Bank Analyst",
        "department": "Central Bank Intelligence",
        "version": "1.0",
        "capabilities": ["policy_analysis", "hawkish_dovish_scoring", "forward_guidance"],
        "required_context": ["news", "economic_calendar"],
        "allowed_tools": ["llm", "news_feed"],
        "prompt_id": "central_bank_v1",
    },
    "correlation_analyst": {
        "agent_id": "corr_v1",
        "name": "Correlation Analyst",
        "department": "Market Correlation",
        "version": "1.0",
        "capabilities": ["correlation_matrix", "divergence_detection", "cross_asset_analysis"],
        "required_context": ["market_data"],
        "allowed_tools": ["llm", "market_data"],
        "prompt_id": "correlation_v1",
    },
}


def get_agent(agent_id: str) -> dict:
    if agent_id not in AGENTS:
        raise KeyError(f"Agent not found: {agent_id}")
    return AGENTS[agent_id]


def list_agents() -> list:
    return list(AGENTS.values())
