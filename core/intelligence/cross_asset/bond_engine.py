"""Bond Engine — institutional fixed income and credit spread intelligence."""

from __future__ import annotations

from core.intelligence.cross_asset.models import BondState


class BondEngine:
    """Evaluates Treasury yield curve points, credit spreads (IG/HY), and duration risk."""

    def evaluate(self, executive_bias: str, regime: str) -> BondState:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "hawkish" in bias_lower or "restrictive" in regime_lower:
            y2 = "Yield Up (Strong Bearish Price)"
            y5 = "Yield Up"
            y10 = "Yield Up"
            y30 = "Yield Neutral / Mildly Up"
            ig_spread = "Widening (+15 bps)"
            hy_spread = "Widening (+60 bps)"
            duration = "Underweight Duration (Short End Preferred)"
            summary = "Monetary tightening pressures short-end rates; credit spreads widening."
        elif "expansion" in regime_lower or "bullish" in bias_lower:
            y2 = "Yield Neutral"
            y5 = "Yield Down"
            y10 = "Yield Down (Bullish Price)"
            y30 = "Yield Down"
            ig_spread = "Tightening (-10 bps)"
            hy_spread = "Tightening (-35 bps)"
            duration = "Overweight Long Duration"
            summary = "Stable policy and robust growth tighten credit spreads and support bond prices."
        else:
            y2 = "Yield Down (Aggressive Easing)"
            y5 = "Yield Down"
            y10 = "Yield Down"
            y30 = "Yield Neutral"
            ig_spread = "Widening (+30 bps)"
            hy_spread = "Severe Widening (+150 bps)"
            duration = "Overweight High-Quality Duration (Treasuries Only)"
            summary = "Flight to quality in Treasuries; credit spreads blow out due to default risk."

        return BondState(
            yield_2y_bias=y2,
            yield_5y_bias=y5,
            yield_10y_bias=y10,
            yield_30y_bias=y30,
            credit_ig_spread_bias=ig_spread,
            credit_hy_spread_bias=hy_spread,
            duration_risk=duration,
            summary=summary,
        )
