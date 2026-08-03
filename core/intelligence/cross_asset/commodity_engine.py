"""Commodity Engine — institutional commodity market intelligence."""

from __future__ import annotations

from core.intelligence.cross_asset.models import CommodityState


class CommodityEngine:
    """Evaluates precious metals, energy, industrial metals, and agricultural macro drivers."""

    def evaluate(self, executive_bias: str, regime: str) -> CommodityState:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "inflation" in regime_lower or "hawkish" in bias_lower:
            gold_bias = "Neutral to Bearish (Real Yield Pressure)"
            silver_bias = "Bearish"
            oil_bias = "Bullish (Supply Bottlenecks & Inflation Driver)"
            natgas_bias = "Bullish"
            copper_bias = "Neutral"
            agri_bias = "Bullish"
            inf_sens = 90.0
            growth_sens = 65.0
            usd_sens = 85.0
            safe_haven = 70.0
        elif "expansion" in regime_lower or "bullish" in bias_lower:
            gold_bias = "Bullish (Liquidity Expansion)"
            silver_bias = "Bullish (Industrial Demand)"
            oil_bias = "Bullish (Global Demand Growth)"
            natgas_bias = "Neutral"
            copper_bias = "Bullish (Dr Copper Economic Indicator)"
            agri_bias = "Neutral"
            inf_sens = 70.0
            growth_sens = 90.0
            usd_sens = 75.0
            safe_haven = 60.0
        else:
            gold_bias = "Bullish (Flight to Safety)"
            silver_bias = "Neutral"
            oil_bias = "Bearish (Demand Destruction)"
            natgas_bias = "Bearish"
            copper_bias = "Bearish (Recession Fears)"
            agri_bias = "Neutral"
            inf_sens = 60.0
            growth_sens = 40.0
            usd_sens = 70.0
            safe_haven = 95.0

        return CommodityState(
            gold_bias=gold_bias,
            silver_bias=silver_bias,
            oil_bias=oil_bias,
            natgas_bias=natgas_bias,
            copper_bias=copper_bias,
            agriculture_bias=agri_bias,
            inflation_sensitivity=inf_sens,
            growth_sensitivity=growth_sens,
            dollar_sensitivity=usd_sens,
            safe_haven_score=safe_haven,
        )
