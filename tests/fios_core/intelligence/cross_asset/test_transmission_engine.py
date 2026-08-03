"""Tests for Transmission, Correlation, Capital Flow, and Liquidity Engines."""

from __future__ import annotations

import pytest
from core.intelligence.cross_asset.transmission_engine import TransmissionEngine
from core.intelligence.cross_asset.correlation_engine import CorrelationEngine
from core.intelligence.cross_asset.capital_flow_engine import CapitalFlowEngine
from core.intelligence.cross_asset.liquidity_engine import LiquidityEngine
from core.intelligence.cross_asset.models import (
    TransmissionOrder,
    CorrelationState,
    CapitalFlowState,
    LiquidityState,
)


class TestTransmissionEngine:
    def test_hawkish_transmission_chain(self):
        engine = TransmissionEngine()
        transmissions, graph = engine.evaluate(
            executive_bias="Hawkish Restrictive",
            primary_driver="Inflation Shock",
            regime="Inflation Shock",
        )
        assert len(transmissions) >= 3
        assert len(graph.nodes) >= 4
        assert len(graph.edges) >= 4
        assert any(t.asset == "US2Y" for t in transmissions)
        assert any(t.asset == "USD" for t in transmissions)

    def test_dovish_transmission_chain(self):
        engine = TransmissionEngine()
        transmissions, graph = engine.evaluate(
            executive_bias="Dovish Easing",
            primary_driver="Growth Slowdown",
            regime="Contraction",
        )
        assert len(transmissions) >= 2
        assert any(t.asset == "Gold" for t in transmissions)


class TestCorrelationEngine:
    def test_inflation_regime_shift(self):
        engine = CorrelationEngine()
        matrix = engine.evaluate(regime="Inflation Shock", volatility_regime="High")
        assert matrix.regime_shift_detected is True
        assert "USD_vs_Gold" in matrix.broken_correlations

    def test_normal_correlation_matrix(self):
        engine = CorrelationEngine()
        matrix = engine.evaluate(regime="Expansion", volatility_regime="Low")
        assert matrix.regime_shift_detected is False
        assert len(matrix.pairs) >= 3


class TestCapitalFlowEngine:
    def test_flight_to_safety(self):
        engine = CapitalFlowEngine()
        flow = engine.evaluate(executive_bias="Defensive", regime="Crisis Shock")
        assert flow.state == CapitalFlowState.FLIGHT_TO_SAFETY
        assert "Gold" in flow.destinations

    def test_risk_on_expansion(self):
        engine = CapitalFlowEngine()
        flow = engine.evaluate(executive_bias="Bullish", regime="Expansion")
        assert flow.state == CapitalFlowState.RISK_ON
        assert flow.strength > 70.0


class TestLiquidityEngine:
    def test_tight_liquidity(self):
        engine = LiquidityEngine()
        liq = engine.evaluate(regime="Restrictive Policy", executive_bias="Hawkish")
        assert liq.state == LiquidityState.TIGHT
        assert liq.dollar_liquidity_score < 60.0

    def test_abundant_liquidity(self):
        engine = LiquidityEngine()
        liq = engine.evaluate(regime="Expansion", executive_bias="Dovish")
        assert liq.state == LiquidityState.ABUNDANT
        assert liq.dollar_liquidity_score > 75.0
