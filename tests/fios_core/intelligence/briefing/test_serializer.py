"""Tests for briefing serializers — JSON, dict, Markdown, API response."""

from __future__ import annotations

import json

import pytest

from core.intelligence.analysis.result import (
    ExecutiveDecision,
    SignalDirection,
)
from core.intelligence.briefing import serializer
from core.intelligence.briefing.exceptions import BriefingSerializationError
from core.intelligence.briefing.models import ExecutiveBrief, TradeImplication


# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------


def _make_decision() -> ExecutiveDecision:
    return ExecutiveDecision(
        market_bias=SignalDirection.BULLISH,
        bias_target="USD",
        weighted_confidence=78.5,
        contributing_departments=["macro_v1"],
        conflicting_departments=[],
        top_supporting_evidence=[],
        major_risks=[],
        all_signals=[],
        detected_conflicts=[],
        why_this_decision="Macro leads with USD bullish view.",
    )


def _make_brief(
    query: str = "What drives USD?",
    confidence: float = 78.5,
    bias: SignalDirection = SignalDirection.BULLISH,
) -> ExecutiveBrief:
    return ExecutiveBrief(
        query=query,
        headline="USD Bullish [HIGH CONFIDENCE] — Macro Leads Across 1 Department",
        executive_summary="FIOS produced a Bullish bias on USD.",
        market_bias=bias,
        bias_target="USD",
        confidence=confidence,
        confidence_explanation="Weighted confidence from Macro (0.95).",
        executive_decision=_make_decision(),
        department_count=1,
    )


# ---------------------------------------------------------------------------
# to_json / from_json round-trip
# ---------------------------------------------------------------------------


def test_to_json_returns_string():
    brief = _make_brief()
    result = serializer.to_json(brief)
    assert isinstance(result, str)


def test_to_json_is_valid_json():
    brief = _make_brief()
    raw = serializer.to_json(brief)
    parsed = json.loads(raw)
    assert isinstance(parsed, dict)


def test_to_json_contains_headline():
    brief = _make_brief()
    raw = serializer.to_json(brief)
    assert "USD Bullish" in raw


def test_to_json_compact_mode():
    brief = _make_brief()
    compact = serializer.to_json(brief, indent=None)
    assert "\n" not in compact


def test_from_json_round_trip():
    brief = _make_brief()
    raw = serializer.to_json(brief)
    restored = serializer.from_json(raw)
    assert restored.brief_id == brief.brief_id
    assert restored.confidence == brief.confidence
    assert restored.market_bias == brief.market_bias


def test_from_json_invalid_raises():
    with pytest.raises(BriefingSerializationError):
        serializer.from_json("{invalid json[[")


# ---------------------------------------------------------------------------
# to_dict
# ---------------------------------------------------------------------------


def test_to_dict_returns_dict():
    brief = _make_brief()
    result = serializer.to_dict(brief)
    assert isinstance(result, dict)


def test_to_dict_contains_key_fields():
    brief = _make_brief()
    d = serializer.to_dict(brief)
    assert "headline" in d
    assert "executive_summary" in d
    assert "market_bias" in d
    assert "confidence" in d


def test_to_dict_confidence_value():
    brief = _make_brief(confidence=82.0)
    d = serializer.to_dict(brief)
    assert d["confidence"] == pytest.approx(82.0)


# ---------------------------------------------------------------------------
# to_markdown
# ---------------------------------------------------------------------------


def test_to_markdown_returns_string():
    brief = _make_brief()
    md = serializer.to_markdown(brief)
    assert isinstance(md, str)


def test_to_markdown_contains_h1_headline():
    brief = _make_brief()
    md = serializer.to_markdown(brief)
    assert "# USD Bullish" in md


def test_to_markdown_contains_executive_summary_section():
    brief = _make_brief()
    md = serializer.to_markdown(brief)
    assert "## Executive Summary" in md


def test_to_markdown_contains_institutional_decision_table():
    brief = _make_brief()
    md = serializer.to_markdown(brief)
    assert "## Institutional Decision" in md
    assert "Market Bias" in md
    assert "BULLISH" in md


def test_to_markdown_contains_trade_implications_table():
    decision = _make_decision()
    impl = TradeImplication(
        asset_or_pair="EURUSD",
        direction=SignalDirection.BEARISH,
        rationale="Fed vs ECB divergence.",
        conviction=82.0,
        time_horizon="SHORT_TERM",
    )
    brief = ExecutiveBrief(
        query="EURUSD drivers?",
        headline="H",
        executive_summary="S",
        market_bias=SignalDirection.BEARISH,
        confidence=82.0,
        confidence_explanation="CE",
        trade_implications=[impl],
        executive_decision=decision,
    )
    md = serializer.to_markdown(brief)
    assert "## Trade Implications" in md
    assert "EURUSD" in md
    assert "SHORT_TERM" in md


def test_to_markdown_contains_brief_id():
    brief = _make_brief()
    md = serializer.to_markdown(brief)
    assert str(brief.brief_id) in md


# ---------------------------------------------------------------------------
# to_api_response
# ---------------------------------------------------------------------------


def test_to_api_response_returns_dict():
    brief = _make_brief()
    result = serializer.to_api_response(brief)
    assert isinstance(result, dict)


def test_to_api_response_contains_all_required_keys():
    brief = _make_brief()
    result = serializer.to_api_response(brief)
    required_keys = [
        "brief_id", "version", "generated_at", "query", "headline",
        "executive_summary", "market_bias", "confidence", "is_partial",
        "department_count", "conflict_count",
    ]
    for key in required_keys:
        assert key in result, f"Missing key: {key}"


def test_to_api_response_brief_id_is_string():
    brief = _make_brief()
    result = serializer.to_api_response(brief)
    assert isinstance(result["brief_id"], str)


def test_to_api_response_market_bias_is_string_not_enum():
    brief = _make_brief(bias=SignalDirection.BULLISH)
    result = serializer.to_api_response(brief)
    assert result["market_bias"] == "BULLISH"
    assert isinstance(result["market_bias"], str)


def test_to_api_response_confidence_matches():
    brief = _make_brief(confidence=77.5)
    result = serializer.to_api_response(brief)
    assert result["confidence"] == pytest.approx(77.5)


def test_to_api_response_supporting_evidence_is_list():
    brief = _make_brief()
    result = serializer.to_api_response(brief)
    assert isinstance(result["supporting_evidence"], list)


# ---------------------------------------------------------------------------
# PDF stub
# ---------------------------------------------------------------------------


def test_to_pdf_raises_not_implemented():
    brief = _make_brief()
    with pytest.raises(NotImplementedError):
        serializer.to_pdf(brief)
