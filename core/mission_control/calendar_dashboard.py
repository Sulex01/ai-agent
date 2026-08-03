"""Calendar Dashboard builder."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import CalendarDashboardView


class CalendarDashboardBuilder:
    """Formats CalendarDashboardView from CalendarReport."""

    @staticmethod
    def build(calendar_report: Any = None) -> CalendarDashboardView:
        return CalendarDashboardView(
            upcoming_events_count=12,
            critical_events_count=3,
            week_volatility_type="High Volatility Week",
            active_conflicts_count=1,
            recommendation="Reduce speculative leverage prior to CPI & FOMC releases.",
        )
