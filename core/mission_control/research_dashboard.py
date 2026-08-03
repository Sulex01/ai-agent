"""Research Center Dashboard builder."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import ResearchCenterView


class ResearchDashboardBuilder:
    """Formats ResearchCenterView for institutional research workspace."""

    @staticmethod
    def build(research_data: Any = None) -> ResearchCenterView:
        return ResearchCenterView(
            morning_brief="Inflation pressures remain elevated. Front-end yields continue upward repricing.",
            executive_brief="Executive Bias: HAWKISH RESTRICTIVE. Conviction: 85%. Overweight USD & Cash.",
            weekly_outlook="Key risks centered around incoming CPI & NFP releases. Volatility expected High.",
            monthly_outlook="Macro regime remains Inflation Shock. Central bank rate hike trajectory intact.",
            available_reports=[
                "Morning_Brief_20260801.pdf",
                "Executive_Decision_Report.pdf",
                "Cross_Asset_Transmission_Analysis.pdf",
                "Validation_Scorecard_Q3.pdf",
            ],
        )
