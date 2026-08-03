"""Full test suite for all CAIE sub-engines and orchestrator (Sprint 20)."""

from __future__ import annotations

import pytest
from core.intelligence.cross_asset.bond_engine import BondEngine
from core.intelligence.cross_asset.commodity_engine import CommodityEngine
from core.intelligence.cross_asset.cross_asset_score_engine import CrossAssetScoreEngine
from core.intelligence.cross_asset.currency_engine import CurrencyEngine
from core.intelligence.cross_asset.dashboard_engine import DashboardEngine
from core.intelligence.cross_asset.engine import CrossAssetIntelligenceEngine
from core.intelligence.cross_asset.equity_engine import EquityEngine
from core.intelligence.cross_asset.models import (
    AssetClass,
    CrossAssetDashboard,
    CrossAssetReport,
    EquityState,
    SectorState,
    VolatilityState,
    YieldCurveState,
)
from core.intelligence.cross_asset.reasoning_engine import ReasoningEngine
from core.intelligence.cross_asset.registry import (
    get_cross_asset_engine,
    reset_cross_asset_engine,
)
from core.intelligence.cross_asset.relative_value_engine import RelativeValueEngine
from core.intelligence.cross_asset.sector_rotation_engine import SectorRotationEngine
from core.intelligence.cross_asset.volatility_engine import VolatilityEngine
from core.intelligence.cross_asset.yield_curve_engine import YieldCurveEngine


class TestYieldCurveEngine:
    def test_bear_flattening(self):
        engine = YieldCurveEngine()
        report = engine.evaluate(executive_bias="Hawkish", regime="Inflation Shock")
        assert report.state == YieldCurveState.BEAR_FLATTENING
        assert report.spread_2y10y_bps < 0

    def test_bull_steepening(self):
        engine = YieldCurveEngine()
        report = engine.evaluate(executive_bias="Dovish", regime="Recession")
        assert report.state == YieldCurveState.BULL_STEEPENING
        assert report.spread_2y10y_bps > 0


class TestSectorRotationEngine:
    def test_inflation_sector_rotation(self):
        engine = SectorRotationEngine()
        rotation = engine.evaluate(executive_bias="Hawkish", regime="Inflation Shock")
        assert "Energy" in rotation.leading_sectors
        assert rotation.sector_states["Technology"] == SectorState.WEAKENING

    def test_expansion_sector_rotation(self):
        engine = SectorRotationEngine()
        rotation = engine.evaluate(executive_bias="Bullish", regime="Expansion")
        assert "Technology" in rotation.leading_sectors


class TestCommodityEngine:
    def test_commodity_biases(self):
        engine = CommodityEngine()
        state = engine.evaluate(executive_bias="Hawkish", regime="Inflation Shock")
        assert "Bullish" in state.oil_bias
        assert state.inflation_sensitivity >= 80.0


class TestCurrencyEngine:
    def test_currency_biases(self):
        engine = CurrencyEngine()
        state = engine.evaluate(executive_bias="Hawkish", regime="Inflation Shock")
        assert "Bullish" in state.usd_bias
        assert "USD" in state.safe_haven_currency


class TestEquityEngine:
    def test_factor_style_bias(self):
        engine = EquityEngine()
        state = engine.evaluate(executive_bias="Hawkish", regime="Inflation Shock")
        assert "Bullish" in state.factor_value_bias
        assert "Bearish" in state.factor_growth_bias


class TestBondEngine:
    def test_fixed_income_bias(self):
        engine = BondEngine()
        state = engine.evaluate(executive_bias="Hawkish", regime="Inflation Shock")
        assert "Yield Up" in state.yield_2y_bias
        assert "Widening" in state.credit_hy_spread_bias


class TestVolatilityEngine:
    def test_volatility_regimes(self):
        engine = VolatilityEngine()
        state = engine.evaluate(executive_bias="Hawkish", regime="Inflation Shock")
        assert state.overall_volatility_regime in [VolatilityState.HIGH, VolatilityState.EXTREME]


class TestRelativeValueEngine:
    def test_relative_value_pair(self):
        engine = RelativeValueEngine()
        report = engine.evaluate(executive_bias="Hawkish", regime="Inflation Shock")
        assert "Value" in report.growth_vs_value
        assert len(report.top_relative_trade_idea) > 0


class TestCrossAssetScoreEngine:
    def test_score_calculation(self):
        engine = CrossAssetScoreEngine()
        score = engine.evaluate(
            liquidity_score=75.0,
            capital_flow_strength=80.0,
            volatility_stress=30.0,
            regime_shift_detected=False,
        )
        assert score.composite_score > 70.0
        assert "Grade" in score.grade or "A" in score.grade or "B" in score.grade


class TestReasoningEngine:
    def test_reasoning_graph_building(self):
        engine = ReasoningEngine()
        graph = engine.build(executive_bias="Hawkish", primary_driver="Inflation Shock")
        assert len(graph.nodes) >= 4
        assert "2Y Yield Up" in graph.summary_chain


class TestDashboardEngine:
    def test_dashboard_building(self):
        engine = CrossAssetIntelligenceEngine()
        report = engine.analyze(executive_bias="Hawkish", primary_driver="Inflation Shock")
        dashboard = report.dashboard
        assert isinstance(dashboard, CrossAssetDashboard)
        assert len(dashboard.executive_summary) > 0
        assert len(dashboard.top_risks) >= 3


class TestCrossAssetIntelligenceEngineOrchestrator:
    def test_full_pipeline_execution(self):
        engine = CrossAssetIntelligenceEngine()
        report = engine.analyze(
            executive_bias="Hawkish Restrictive",
            primary_driver="CPI Surprise Inflation Shock",
            regime_name="Inflation Shock",
        )
        assert isinstance(report, CrossAssetReport)
        assert len(report.transmissions) > 0
        assert report.score.composite_score > 0
        assert report.dashboard.current_yield_curve == YieldCurveState.BEAR_FLATTENING

    def test_singleton_registry(self):
        reset_cross_asset_engine()
        engine1 = get_cross_asset_engine()
        engine2 = get_cross_asset_engine()
        assert engine1 is engine2
        reset_cross_asset_engine()
