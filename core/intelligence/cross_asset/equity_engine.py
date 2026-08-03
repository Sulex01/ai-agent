"""Equity Engine — institutional equity index and factor style intelligence."""

from __future__ import annotations

from core.intelligence.cross_asset.models import EquityState


class EquityEngine:
    """Evaluates equity indices (S&P500, NASDAQ, Dow, Russell) and factor styles."""

    def evaluate(self, executive_bias: str, regime: str) -> EquityState:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "hawkish" in bias_lower or "restrictive" in regime_lower:
            sp500 = "Bearish / Neutral"
            nasdaq = "Bearish (Rate sensitive)"
            dow = "Outperforming"
            russell = "Underperforming (Debt refinancing risk)"
            growth = "Bearish"
            value = "Bullish Outperformance"
            quality = "Bullish"
            momentum = "Neutral"
            defensive = "Strong Bullish"
            cyclicals = "Bearish"
            summary = "Rate-driven valuation compression; preference for high FCF Quality, Value, and Defensives."
        elif "expansion" in regime_lower or "bullish" in bias_lower:
            sp500 = "Bullish"
            nasdaq = "Strong Bullish"
            dow = "Bullish"
            russell = "Strong Bullish (Broadening rally)"
            growth = "Strong Bullish"
            value = "Neutral"
            quality = "Bullish"
            momentum = "Bullish"
            defensive = "Lagging"
            cyclicals = "Strong Bullish"
            summary = "Broad-based risk expansion; Growth, Cyclicals, and Small-Caps lead."
        else:
            sp500 = "Bearish"
            nasdaq = "Bearish"
            dow = "Defensive Hold"
            russell = "Severe Underperformance"
            growth = "Bearish"
            value = "Neutral"
            quality = "Strong Bullish (Balance sheet strength)"
            momentum = "Weakening"
            defensive = "Strong Bullish"
            cyclicals = "Bearish"
            summary = "Growth slowing; capital concentration in Mega-Cap Quality and Defensives."

        return EquityState(
            sp500_bias=sp500,
            nasdaq_bias=nasdaq,
            dow_bias=dow,
            russell2000_bias=russell,
            factor_growth_bias=growth,
            factor_value_bias=value,
            factor_quality_bias=quality,
            factor_momentum_bias=momentum,
            factor_defensive_bias=defensive,
            factor_cyclical_bias=cyclicals,
            summary=summary,
        )
