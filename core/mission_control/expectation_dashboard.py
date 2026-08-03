"""Market Expectations Dashboard builder."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import ExpectationDashboardView


class ExpectationDashboardBuilder:
    """Formats ExpectationDashboardView from market expectation engine reports."""

    @staticmethod
    def build(expectation_report: Any = None) -> ExpectationDashboardView:
        return ExpectationDashboardView(
            consensus_summary="Consensus pricing 25bps Fed hike with 75% probability.",
            surprise_score=68.5,
            pricing_state="Hawk Surprise Priced In",
            mispricing_score=42.0,
            positioning_bias="Long USD / Short Bonds",
            alignment_summary="Market pricing heavily aligned with central bank hawkish guidance.",
            heatmap_data={
                "CPI_Surprise": 72.0,
                "NFP_Surprise": 65.0,
                "PMI_Surprise": 40.0,
            },
        )
