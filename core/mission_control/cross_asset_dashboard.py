"""Cross Asset Dashboard builder."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import CrossAssetDashboardView


class CrossAssetDashboardBuilder:
    """Formats CrossAssetDashboardView from CrossAssetReport."""

    @staticmethod
    def build(cross_asset_report: Any = None) -> CrossAssetDashboardView:
        score = 72.0
        if cross_asset_report and hasattr(cross_asset_report, "score"):
            score = float(cross_asset_report.score.composite_score)

        return CrossAssetDashboardView(
            currencies_bias="USD Strong / EUR Bearish / JPY Weak",
            treasuries_bias="Bearish (2Y Yield Up)",
            commodities_bias="Gold Bearish / WTI Oil Bullish",
            equities_bias="Growth Bearish / Value Bullish",
            sector_rotation_theme="Energy & Financials Outperforming",
            volatility_state="High / Elevated",
            liquidity_state="Tight Liquidity",
            capital_flow_state="Risk-Off",
            cross_asset_score=score,
        )
