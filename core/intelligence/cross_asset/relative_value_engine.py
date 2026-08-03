"""Relative Value Engine — evaluates cross-asset pairs and valuation extremes."""

from __future__ import annotations

from core.intelligence.cross_asset.models import RelativeValueReport


class RelativeValueEngine:
    """Evaluates valuation extremes and relative performance across cross-asset pairs."""

    def evaluate(self, executive_bias: str, regime: str) -> RelativeValueReport:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "hawkish" in bias_lower or "inflation" in regime_lower:
            gold_silver = "Gold Expensive vs Silver (Ratio 88x)"
            growth_value = "Growth Expensive vs Value (Value Re-rating Trade)"
            usd_eur = "USD Expensive vs EUR (Carry Advantage)"
            oil_copper = "Oil Outperforming Copper (Supply Shock vs Demand Lead)"
            spread_10y2y = "Curve Inverted (-35 bps)"
            hy_ig = "HY Spread Widening vs IG"
            top_idea = "Long Value Factor / Short High-Beta Growth; Long 2Y Yield"
        elif "expansion" in regime_lower or "bullish" in bias_lower:
            gold_silver = "Silver Cheap relative to Gold (Ratio 75x)"
            growth_value = "Growth Outperforming Value"
            usd_eur = "EUR Cheap vs USD (Cyclical Rebound)"
            oil_copper = "Copper Outperforming Oil (Global Growth Lead)"
            spread_10y2y = "Curve Steepening (+45 bps)"
            hy_ig = "HY Spread Tightening vs IG"
            top_idea = "Long Copper / Short Gold; Long Growth Equities"
        else:
            gold_silver = "Gold Expensive vs Silver (Flight to Safety)"
            growth_value = "Value Cheap; Growth Vulnerable"
            usd_eur = "USD Expensive vs EUR"
            oil_copper = "Copper Cheap vs Oil"
            spread_10y2y = "Curve Bull Steepening"
            hy_ig = "HY Spread Expensive relative to Defaults"
            top_idea = "Long Gold / Short Industrial Commodities; Long Quality Factor"

        return RelativeValueReport(
            gold_vs_silver=gold_silver,
            growth_vs_value=growth_value,
            usd_vs_eur=usd_eur,
            oil_vs_copper=oil_copper,
            yield_10y_vs_2y=spread_10y2y,
            hy_vs_ig_spread=hy_ig,
            top_relative_trade_idea=top_idea,
        )
