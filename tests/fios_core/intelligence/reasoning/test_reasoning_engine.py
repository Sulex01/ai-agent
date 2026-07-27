"""Unit tests for reasoning engine parsing."""

from core.intelligence.reasoning.reasoning_engine import ReasoningEngine


def test_parse_json_response() -> None:
    engine = ReasoningEngine()
    raw = """
    {
      "executive_summary": "USD is strong",
      "explanation": "Higher yields support USD",
      "evidence": ["CPI beat forecast"],
      "risks": ["Upcoming NFP"],
      "alternative_scenarios": ["USD weakens if data misses"],
      "confidence_score": 78,
      "causal_chain": ["CPI beat", "Yields up", "USD up"]
    }
    """
    response = engine.parse_llm_response(raw, "Why is USD strong?")
    assert response.executive_summary == "USD is strong"
    assert response.confidence_score == 78.0
    assert len(response.causal_chain) == 3


def test_parse_plain_text_fallback() -> None:
    engine = ReasoningEngine()
    response = engine.parse_llm_response("Plain text analysis.", "Why is EURUSD falling?")
    assert "Plain text" in response.executive_summary
