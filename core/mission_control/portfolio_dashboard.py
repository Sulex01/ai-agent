"""Portfolio Dashboard builder."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import PortfolioDashboardView


class PortfolioDashboardBuilder:
    """Formats PortfolioDashboardView."""

    @staticmethod
    def build(portfolio_data: Any = None) -> PortfolioDashboardView:
        return PortfolioDashboardView(
            allocations={
                "USD_Cash": 15.0,
                "US_Treasuries": 25.0,
                "Equities": 45.0,
                "Commodities": 15.0,
            },
            risk_budget_pct=22.0,
            sector_exposures={
                "Energy": 12.0,
                "Financials": 15.0,
                "Technology": 8.0,
                "Healthcare": 10.0,
            },
            currency_exposures={
                "USD": 75.0,
                "EUR": 10.0,
                "JPY": 5.0,
                "CHF": 10.0,
            },
            duration_years=2.8,
            expected_return_pct=11.4,
        )
