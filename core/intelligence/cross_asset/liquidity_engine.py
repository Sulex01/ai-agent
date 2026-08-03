"""Liquidity Engine — analyzes institutional dollar liquidity and funding market dynamics."""

from __future__ import annotations

from core.intelligence.cross_asset.models import LiquidityFlow, LiquidityState


class LiquidityEngine:
    """Evaluates central bank balance sheets, repo markets, and global dollar liquidity."""

    def evaluate(self, regime: str, executive_bias: str) -> LiquidityFlow:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "shock" in regime_lower or "crisis" in regime_lower:
            state = LiquidityState.CRISIS
            score = 25.0
            trend = "Active Shrinkage / Squeeze"
            stress = "Elevated Stress"
            repo_bps = 45.0
            reserves = "Critical Minimum"
            explanation = "Severe dollar liquidity crunch driven by flight to cash and funding market friction."
        elif "restrictive" in regime_lower or "hawkish" in bias_lower:
            state = LiquidityState.TIGHT
            score = 45.0
            trend = "Quantitative Tightening (QT) Active"
            stress = "Moderate Strain"
            repo_bps = 18.0
            reserves = "Adequate but Declining"
            explanation = "Federal Reserve QT and Treasury RRP drain are tightening system liquidity."
        elif "expansion" in regime_lower or "dovish" in bias_lower:
            state = LiquidityState.ABUNDANT
            score = 85.0
            trend = "Balance Sheet Expansion / Re-investment"
            stress = "Low Stress"
            repo_bps = 3.0
            reserves = "Ample"
            explanation = "Central bank liquidity injections and RRP drawdown supporting risk assets."
        else:
            state = LiquidityState.NEUTRAL
            score = 60.0
            trend = "Stable / Steady State"
            stress = "Normal"
            repo_bps = 8.0
            reserves = "Comfortable"
            explanation = "Dollar liquidity conditions remain stable across repo and money markets."

        return LiquidityFlow(
            state=state,
            dollar_liquidity_score=score,
            fed_balance_sheet_trend=trend,
            funding_market_stress=stress,
            repo_rate_spread_bps=repo_bps,
            reserves_level=reserves,
            explanation=explanation,
        )
