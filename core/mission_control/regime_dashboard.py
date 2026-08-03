"""Market Regime Dashboard builder."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import RegimeDashboardView


class RegimeDashboardBuilder:
    """Formats RegimeDashboardView from market regime engine reports."""

    @staticmethod
    def build(regime_report: Any = None) -> RegimeDashboardView:
        regime_str = getattr(regime_report, "primary_regime", "Inflation Shock")
        if hasattr(regime_str, "value"):
            regime_str = regime_str.value
        else:
            regime_str = str(regime_str)

        return RegimeDashboardView(
            economic_regime=regime_str,
            inflation_regime="Accelerating Inflation",
            liquidity_state="Quantitative Tightening (QT)",
            monetary_policy="Hawkish Restrictive",
            risk_appetite="Risk-Off / Defensive",
            transition_probability=18.5,
            forecast_summary="Current inflation regime expected to persist through Q3.",
            historical_match="June 2022 Fed Tightening Cycle",
        )
