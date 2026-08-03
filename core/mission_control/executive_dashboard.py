"""Executive Dashboard builder — formats executive command center snapshot."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import ExecutiveDashboardView


class ExecutiveDashboardBuilder:
    """Consumes intelligence outputs and formats ExecutiveDashboardView."""

    @staticmethod
    def build(decision: Any = None, regime: Any = None, cross_asset: Any = None) -> ExecutiveDashboardView:
        regime_str = getattr(regime, "primary_regime", "Inflation Shock")
        if hasattr(regime_str, "value"):
            regime_str = regime_str.value
        else:
            regime_str = str(regime_str)

        bias_str = getattr(decision, "executive_bias", "Hawkish Restrictive")
        if hasattr(bias_str, "value"):
            bias_str = bias_str.value
        else:
            bias_str = str(bias_str)

        conf = float(getattr(decision, "confidence", 82.0))
        conv_obj = getattr(decision, "conviction", None)
        conv = float(getattr(conv_obj, "conviction_score", 85.0)) if conv_obj else 85.0

        health = 78.5
        if cross_asset and hasattr(cross_asset, "score"):
            health = float(cross_asset.score.composite_score)

        return ExecutiveDashboardView(
            current_regime=regime_str,
            institutional_bias=bias_str,
            confidence_pct=conf,
            conviction_pct=conv,
            market_health_score=health,
            top_risks=[
                "Inflation Persistence > 4.0%",
                "Yield Curve Inversion Spread",
                "Dollar Liquidity Squeeze",
            ],
            top_opportunities=[
                "Short 2Y Treasuries / Long USD",
                "Overweight High Quality Factor",
                "Long Energy & Defensive Value",
            ],
            recommended_actions=[
                "Reduce high-beta tech exposure",
                "Hedge downside tail risk with Gold options",
                "Maintain 15% liquid cash reserve",
            ],
            portfolio_summary={
                "USD_Cash": 15.0,
                "Equities": 45.0,
                "Bonds": 25.0,
                "Commodities": 15.0,
            },
            macro_scorecard={
                "Inflation": 88.0,
                "Employment": 75.0,
                "GDP": 65.0,
                "PMI": 58.0,
            },
        )
