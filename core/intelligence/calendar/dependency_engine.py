"""Event Dependency Engine — maps releases to downstream FIOS consumers."""

from __future__ import annotations

from core.intelligence.calendar.models import EventDependency


# Maps each indicator to the ordered propagation chain within FIOS
_DEPENDENCY_MAP: dict[str, dict] = {
    "CPI": {
        "departments": ["macro_inflation"],
        "engines": ["expectations", "regime", "decision", "validation"],
        "assets": ["USD", "US2Y", "Gold", "Nasdaq", "Bonds"],
        "chain": ["macro_inflation", "expectations", "regime", "decision", "validation", "mission_control"],
    },
    "NFP": {
        "departments": ["macro_employment"],
        "engines": ["expectations", "regime", "decision", "validation"],
        "assets": ["USD", "US2Y", "S&P500", "Gold"],
        "chain": ["macro_employment", "expectations", "regime", "decision", "validation", "mission_control"],
    },
    "GDP": {
        "departments": ["macro_gdp"],
        "engines": ["regime", "decision", "validation"],
        "assets": ["USD", "Equities", "Bonds"],
        "chain": ["macro_gdp", "regime", "decision", "validation", "mission_control"],
    },
    "PCE": {
        "departments": ["macro_inflation"],
        "engines": ["expectations", "regime", "decision"],
        "assets": ["USD", "US10Y", "Gold"],
        "chain": ["macro_inflation", "expectations", "regime", "decision", "mission_control"],
    },
    "Retail_Sales": {
        "departments": ["macro_retail_sales"],
        "engines": ["expectations", "regime", "decision"],
        "assets": ["USD", "Equities", "Consumer ETFs"],
        "chain": ["macro_retail_sales", "expectations", "regime", "decision", "mission_control"],
    },
    "FOMC": {
        "departments": ["macro_central_bank"],
        "engines": ["expectations", "regime", "decision", "validation"],
        "assets": ["USD", "US2Y", "US10Y", "Gold", "Equities", "USDJPY"],
        "chain": ["macro_central_bank", "expectations", "regime", "decision", "validation", "mission_control"],
    },
    "PMI": {
        "departments": ["macro_pmi"],
        "engines": ["regime", "decision"],
        "assets": ["USD", "Equities"],
        "chain": ["macro_pmi", "regime", "decision", "mission_control"],
    },
    "Housing_Starts": {
        "departments": ["macro_housing"],
        "engines": ["regime", "decision"],
        "assets": ["Homebuilders", "USD"],
        "chain": ["macro_housing", "regime", "decision", "mission_control"],
    },
}

_DEFAULT_DEPENDENCY = {
    "departments": ["macro_general"],
    "engines": ["decision"],
    "assets": ["USD"],
    "chain": ["decision", "mission_control"],
}


class EventDependencyEngine:
    """Maps every economic release to its downstream FIOS consumers."""

    @staticmethod
    def get_dependency(indicator: str) -> EventDependency:
        entry = _DEPENDENCY_MAP.get(indicator, _DEFAULT_DEPENDENCY)
        return EventDependency(
            indicator=indicator,
            affected_departments=entry["departments"],
            affected_engines=entry["engines"],
            affected_assets=entry["assets"],
            propagation_chain=entry["chain"],
        )
