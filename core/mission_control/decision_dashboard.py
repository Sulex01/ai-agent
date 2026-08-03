"""Decision Dashboard builder."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import DecisionDashboardView


class DecisionDashboardBuilder:
    """Formats DecisionDashboardView from InstitutionalDecision."""

    @staticmethod
    def build(decision: Any = None) -> DecisionDashboardView:
        bias_str = getattr(decision, "executive_bias", "Hawkish Restrictive")
        if hasattr(bias_str, "value"):
            bias_str = bias_str.value
        else:
            bias_str = str(bias_str)

        conf = float(getattr(decision, "confidence", 82.0))

        return DecisionDashboardView(
            institutional_bias=bias_str,
            conviction_pct=85.0,
            confidence_pct=conf,
            execution_signal="EXECUTE_DEFENSIVE_POSITIONING",
            capital_allocation={
                "Aggressive": 0.0,
                "Moderate": 40.0,
                "Defensive": 60.0,
            },
            portfolio_tilt="Overweight USD / Short Duration / Defensive Equities",
            recommended_trades=[
                "Long USD vs EUR",
                "Short 2Y Treasury Futures",
                "Long XLE (Energy ETF)",
            ],
            invalidation_conditions=[
                "CPI YoY prints below 2.5%",
                "Federal Reserve announces emergency rate cut",
            ],
            reasoning_chain="Hawkish Trigger → Rates Up → USD Up → Risk-Off",
        )
