"""Yield Curve Engine — models term structure shifts and downstream asset impacts."""

from __future__ import annotations

from core.intelligence.cross_asset.models import YieldCurveState, YieldCurveStateReport


class YieldCurveEngine:
    """Classifies yield curve regimes and projects sector and asset impacts."""

    def evaluate(self, executive_bias: str, regime: str) -> YieldCurveStateReport:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "inflation" in regime_lower or "hawkish" in bias_lower:
            state = YieldCurveState.BEAR_FLATTENING
            spread_2y10y = -35.0
            spread_3m10y = -50.0
            bank_margin = "Compressing (Net Interest Margin Pressure)"
            utility = "Underpressure from higher discount rates"
            growth = "Heavy headwinds (Discount rate repricing)"
            housing = "Severe slowdown due to high mortgage rates"
            dollar = "Strong support"
            gold = "Headwind from real yield increase"
            summary = "Bear Flattening: Front end rising faster than long end due to aggressive Fed rate hikes."
        elif "recession" in regime_lower or "dovish" in bias_lower:
            state = YieldCurveState.BULL_STEEPENING
            spread_2y10y = 45.0
            spread_3m10y = 20.0
            bank_margin = "Improving as front end falls rapidly"
            utility = "Bullish as yields fall"
            growth = "Strong tailwind from lower discount rates"
            housing = "Recovery anticipated as mortgage rates ease"
            dollar = "Weakening"
            gold = "Strong tailwind from lower real yields"
            summary = "Bull Steepening: Front end yields collapsing on central bank easing expectations."
        elif "expansion" in regime_lower:
            state = YieldCurveState.BEAR_STEEPENING
            spread_2y10y = 65.0
            spread_3m10y = 80.0
            bank_margin = "Expanding (Healthy NIM)"
            utility = "Neutral"
            growth = "Moderate support from economic demand"
            housing = "Stable"
            dollar = "Neutral to Mildly Bearish"
            gold = "Neutral"
            summary = "Bear Steepening: Long end yields rising due to fiscal issuance and growth optimism."
        else:
            state = YieldCurveState.NORMAL
            spread_2y10y = 90.0
            spread_3m10y = 110.0
            bank_margin = "Optimal"
            utility = "Stable"
            growth = "Supportive"
            housing = "Active"
            dollar = "Balanced"
            gold = "Range-bound"
            summary = "Normal upward-sloping yield curve reflecting standard term premium."

        return YieldCurveStateReport(
            state=state,
            spread_2y10y_bps=spread_2y10y,
            spread_3m10y_bps=spread_3m10y,
            bank_margin_impact=bank_margin,
            utility_impact=utility,
            growth_equity_impact=growth,
            housing_impact=housing,
            dollar_impact=dollar,
            gold_impact=gold,
            summary=summary,
        )
