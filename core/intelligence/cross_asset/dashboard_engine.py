"""Dashboard Engine — builds Mission Control ready executive cross-asset dashboards."""

from __future__ import annotations

from core.intelligence.cross_asset.models import (
    BondState,
    CapitalFlow,
    CommodityState,
    CrossAssetDashboard,
    CrossAssetScore,
    CurrencyState,
    EquityState,
    LiquidityFlow,
    SectorRotation,
    YieldCurveStateReport,
)


class DashboardEngine:
    """Formats executive dashboard snapshots for Mission Control UI integration."""

    def build(
        self,
        score: CrossAssetScore,
        liquidity: LiquidityFlow,
        yield_curve: YieldCurveStateReport,
        capital_flow: CapitalFlow,
        sector_rotation: SectorRotation,
        currency: CurrencyState,
        commodity: CommodityState,
        bond: BondState,
        equity: EquityState,
    ) -> CrossAssetDashboard:

        exec_summary = (
            f"Cross-Asset Health Grade: {score.grade}. "
            f"Liquidity State: {liquidity.state.value}. "
            f"Yield Curve: {yield_curve.state.value}. "
            f"Capital Flow Regime: {capital_flow.state.value}. "
            f"Rotation Theme: {sector_rotation.rotation_theme}."
        )

        top_risks = [
            f"Liquidity Strain: {liquidity.funding_market_stress}",
            f"Yield Curve Inversion: {yield_curve.spread_2y10y_bps} bps spread",
            f"Volatility Stress: {score.risk_score}/100",
        ]

        top_opportunities = [
            f"Relative Value: {equity.summary}",
            f"FX Positioning: Long {currency.safe_haven_currency} / Short Growth FX",
            f"Sector Alpha: Leading in {', '.join(sector_rotation.leading_sectors)}",
        ]

        return CrossAssetDashboard(
            executive_summary=exec_summary,
            top_risks=top_risks,
            top_opportunities=top_opportunities,
            current_liquidity=liquidity.state,
            current_yield_curve=yield_curve.state,
            capital_flow_state=capital_flow.state,
            sector_rotation_summary=sector_rotation.rotation_theme,
            fx_bias=f"USD ({currency.usd_bias}) | EUR ({currency.eur_bias})",
            commodity_bias=f"Gold ({commodity.gold_bias}) | Oil ({commodity.oil_bias})",
            bond_bias=f"2Y ({bond.yield_2y_bias}) | 10Y ({bond.yield_10y_bias})",
            equity_bias=f"S&P 500 ({equity.sp500_bias}) | NASDAQ ({equity.nasdaq_bias})",
            cross_asset_health=score.grade,
        )
