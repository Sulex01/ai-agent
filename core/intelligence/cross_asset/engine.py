"""Cross-Asset Intelligence Engine — main orchestrator (Sprint 20)."""

from __future__ import annotations

import logging
from typing import Any

from core.intelligence.cross_asset.bond_engine import BondEngine
from core.intelligence.cross_asset.capital_flow_engine import CapitalFlowEngine
from core.intelligence.cross_asset.commodity_engine import CommodityEngine
from core.intelligence.cross_asset.correlation_engine import CorrelationEngine
from core.intelligence.cross_asset.cross_asset_score_engine import CrossAssetScoreEngine
from core.intelligence.cross_asset.currency_engine import CurrencyEngine
from core.intelligence.cross_asset.dashboard_engine import DashboardEngine
from core.intelligence.cross_asset.equity_engine import EquityEngine
from core.intelligence.cross_asset.liquidity_engine import LiquidityEngine
from core.intelligence.cross_asset.models import CrossAssetDashboard, CrossAssetReport
from core.intelligence.cross_asset.reasoning_engine import ReasoningEngine
from core.intelligence.cross_asset.relative_value_engine import RelativeValueEngine
from core.intelligence.cross_asset.sector_rotation_engine import SectorRotationEngine
from core.intelligence.cross_asset.transmission_engine import TransmissionEngine
from core.intelligence.cross_asset.volatility_engine import VolatilityEngine
from core.intelligence.cross_asset.yield_curve_engine import YieldCurveEngine

logger = logging.getLogger(__name__)


class CrossAssetIntelligenceEngine:
    """
    The Global Market Transmission Desk inside FIOS.

    Orchestrates 15 sub-engines to model how macroeconomic signals propagate
    across FX, Rates, Bonds, Equities, Commodities, Credit, Volatility, Liquidity,
    and Sector Rotations.
    """

    def __init__(self) -> None:
        self.transmission_engine = TransmissionEngine()
        self.correlation_engine = CorrelationEngine()
        self.capital_flow_engine = CapitalFlowEngine()
        self.liquidity_engine = LiquidityEngine()
        self.yield_curve_engine = YieldCurveEngine()
        self.sector_rotation_engine = SectorRotationEngine()
        self.commodity_engine = CommodityEngine()
        self.currency_engine = CurrencyEngine()
        self.equity_engine = EquityEngine()
        self.bond_engine = BondEngine()
        self.volatility_engine = VolatilityEngine()
        self.relative_value_engine = RelativeValueEngine()
        self.score_engine = CrossAssetScoreEngine()
        self.reasoning_engine = ReasoningEngine()
        self.dashboard_engine = DashboardEngine()

    def analyze(
        self,
        decision: Any = None,
        regime_report: Any = None,
        expectation_report: Any = None,
        executive_bias: str = "Hawkish Restrictive",
        primary_driver: str = "Inflation Shock / Central Bank Tightening",
        regime_name: str = "Inflation Shock",
    ) -> CrossAssetReport:
        """
        Executes the full cross-asset intelligence pipeline.

        Accepts either an InstitutionalDecision object or direct parameters.
        """

        # Extract values if domain objects are provided
        if decision is not None:
            if hasattr(decision, "executive_bias"):
                executive_bias = (
                    decision.executive_bias.value
                    if hasattr(decision.executive_bias, "value")
                    else str(decision.executive_bias)
                )
            if hasattr(decision, "executive") and hasattr(decision.executive, "primary_driver"):
                primary_driver = decision.executive.primary_driver

        if regime_report is not None and hasattr(regime_report, "primary_regime"):
            regime_name = (
                regime_report.primary_regime.value
                if hasattr(regime_report.primary_regime, "value")
                else str(regime_report.primary_regime)
            )

        logger.info(
            f"Running Cross-Asset Analysis | Bias: {executive_bias} | Driver: {primary_driver} | Regime: {regime_name}"
        )

        # Step 1: Transmissions & Reasoning Graph
        transmissions, trans_graph = self.transmission_engine.evaluate(
            executive_bias, primary_driver, regime_name
        )
        reasoning_graph = self.reasoning_engine.build(executive_bias, primary_driver)

        # Step 2: Volatility & Liquidity
        volatility = self.volatility_engine.evaluate(executive_bias, regime_name)
        liquidity = self.liquidity_engine.evaluate(regime_name, executive_bias)

        # Step 3: Correlation & Capital Flow
        correlation = self.correlation_engine.evaluate(
            regime_name, volatility.overall_volatility_regime.value
        )
        capital_flow = self.capital_flow_engine.evaluate(executive_bias, regime_name)

        # Step 4: Yield Curve & Sector Rotation
        yield_curve = self.yield_curve_engine.evaluate(executive_bias, regime_name)
        sector_rotation = self.sector_rotation_engine.evaluate(executive_bias, regime_name)

        # Step 5: Asset-Specific Engines
        commodity = self.commodity_engine.evaluate(executive_bias, regime_name)
        currency = self.currency_engine.evaluate(executive_bias, regime_name)
        equity = self.equity_engine.evaluate(executive_bias, regime_name)
        bond = self.bond_engine.evaluate(executive_bias, regime_name)

        # Step 6: Relative Value & Scoring
        relative_value = self.relative_value_engine.evaluate(executive_bias, regime_name)
        score = self.score_engine.evaluate(
            liquidity.dollar_liquidity_score,
            capital_flow.strength,
            volatility.stress_level_pct,
            correlation.regime_shift_detected,
        )

        # Step 7: Dashboard Generation
        dashboard = self.dashboard_engine.build(
            score,
            liquidity,
            yield_curve,
            capital_flow,
            sector_rotation,
            currency,
            commodity,
            bond,
            equity,
        )

        report = CrossAssetReport(
            transmissions=transmissions,
            transmission_graph=trans_graph,
            reasoning_graph=reasoning_graph,
            correlation_matrix=correlation,
            capital_flow=capital_flow,
            liquidity=liquidity,
            yield_curve=yield_curve,
            sector_rotation=sector_rotation,
            commodity_state=commodity,
            currency_state=currency,
            equity_state=equity,
            bond_state=bond,
            volatility=volatility,
            relative_value=relative_value,
            score=score,
            dashboard=dashboard,
        )

        logger.info(f"Cross-Asset Analysis complete. Score Grade: {score.grade}")
        return report
