"""Sector Rotation Engine — models equity sector leadership and market-cap dynamics."""

from __future__ import annotations

from core.intelligence.cross_asset.models import SectorRotation, SectorState


class SectorRotationEngine:
    """Evaluates 11 GICS sectors and market cap factor rotation themes."""

    def evaluate(self, executive_bias: str, regime: str) -> SectorRotation:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        sectors: dict[str, SectorState] = {}
        market_caps: dict[str, str] = {}

        if "inflation" in regime_lower or "hawkish" in bias_lower:
            sectors = {
                "Technology": SectorState.WEAKENING,
                "Healthcare": SectorState.IMPROVING,
                "Industrials": SectorState.NEUTRAL,
                "Energy": SectorState.LEADING,
                "Materials": SectorState.NEUTRAL,
                "Utilities": SectorState.LAGGING,
                "Real Estate": SectorState.LAGGING,
                "Financials": SectorState.LEADING,
                "Communication Services": SectorState.WEAKENING,
                "Consumer Staples": SectorState.IMPROVING,
                "Consumer Discretionary": SectorState.WEAKENING,
            }
            market_caps = {
                "Mega Cap": "Leading",
                "Large Cap": "Improving",
                "Mid Cap": "Weakening",
                "Small Cap": "Lagging",
            }
            leading = ["Energy", "Financials"]
            lagging = ["Utilities", "Real Estate", "Consumer Discretionary"]
            theme = "Defensive Value & Commodity Sensitivity"

        elif "expansion" in regime_lower or "bullish" in bias_lower:
            sectors = {
                "Technology": SectorState.LEADING,
                "Healthcare": SectorState.NEUTRAL,
                "Industrials": SectorState.LEADING,
                "Energy": SectorState.NEUTRAL,
                "Materials": SectorState.IMPROVING,
                "Utilities": SectorState.LAGGING,
                "Real Estate": SectorState.IMPROVING,
                "Financials": SectorState.IMPROVING,
                "Communication Services": SectorState.LEADING,
                "Consumer Staples": SectorState.LAGGING,
                "Consumer Discretionary": SectorState.LEADING,
            }
            market_caps = {
                "Mega Cap": "Leading",
                "Large Cap": "Leading",
                "Mid Cap": "Improving",
                "Small Cap": "Improving",
            }
            leading = ["Technology", "Industrials", "Consumer Discretionary"]
            lagging = ["Utilities", "Consumer Staples"]
            theme = "Early-to-Mid Cycle Risk-On Expansion"

        else:
            sectors = {
                "Technology": SectorState.NEUTRAL,
                "Healthcare": SectorState.LEADING,
                "Industrials": SectorState.NEUTRAL,
                "Energy": SectorState.NEUTRAL,
                "Materials": SectorState.NEUTRAL,
                "Utilities": SectorState.LEADING,
                "Real Estate": SectorState.WEAKENING,
                "Financials": SectorState.NEUTRAL,
                "Communication Services": SectorState.NEUTRAL,
                "Consumer Staples": SectorState.LEADING,
                "Consumer Discretionary": SectorState.WEAKENING,
            }
            market_caps = {
                "Mega Cap": "Leading",
                "Large Cap": "Improving",
                "Mid Cap": "Neutral",
                "Small Cap": "Weakening",
            }
            leading = ["Healthcare", "Utilities", "Consumer Staples"]
            lagging = ["Consumer Discretionary", "Real Estate"]
            theme = "Late Cycle Defensive Quality Positioning"

        return SectorRotation(
            sector_states=sectors,
            market_cap_leadership=market_caps,
            leading_sectors=leading,
            lagging_sectors=lagging,
            rotation_theme=theme,
        )
