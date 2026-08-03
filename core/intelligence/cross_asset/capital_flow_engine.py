"""Capital Flow Engine — models global cross-border and cross-asset capital flows."""

from __future__ import annotations

from core.intelligence.cross_asset.models import CapitalFlow, CapitalFlowState


class CapitalFlowEngine:
    """Evaluates cross-border and cross-asset capital flow dynamics."""

    def evaluate(self, executive_bias: str, regime: str) -> CapitalFlow:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "crisis" in regime_lower or "shock" in regime_lower or "defensive" in bias_lower:
            state = CapitalFlowState.FLIGHT_TO_SAFETY
            drivers = ["Geopolitical Stress", "Liquidity Squeeze", "Risk Aversion"]
            destinations = ["US Cash / T-Bills", "Gold", "CHF", "USD"]
            sources = ["Emerging Markets", "High-Beta Equities", "Corporate Credit"]
            strength = 88.0
            confidence = 90.0
        elif "hawkish" in bias_lower or "restrictive" in regime_lower:
            state = CapitalFlowState.RISK_OFF
            drivers = ["Central Bank Rate Hikes", "Yield Curve Inversion", "Growth Slowdown"]
            destinations = ["Short-Duration Treasuries", "USD Money Markets", "Defensive Sectors"]
            sources = ["Cyclical Equities", "Commodities", "High Yield Bonds"]
            strength = 75.0
            confidence = 85.0
        elif "expansion" in regime_lower or "bullish" in bias_lower:
            state = CapitalFlowState.RISK_ON
            drivers = ["Economic Growth Acceleration", "Dovish Central Banks", "Abundant Liquidity"]
            destinations = ["Global Equities", "Emerging Markets", "Commodities", "Corporate Credit"]
            sources = ["Cash / T-Bills", "Gold", "Government Bonds"]
            strength = 82.0
            confidence = 88.0
        else:
            state = CapitalFlowState.CARRY_TRADE
            drivers = ["Low Volatility Regime", "Interest Rate Differentials"]
            destinations = ["High-Yielding Currencies", "Credit", "Emerging Market Debt"]
            sources = ["Funding Currencies (JPY, CHF)"]
            strength = 65.0
            confidence = 78.0

        return CapitalFlow(
            state=state,
            drivers=drivers,
            destinations=destinations,
            source_regions=sources,
            strength=strength,
            confidence=confidence,
        )
