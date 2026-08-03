"""Smart Dependency Graph — CTO Upgrade 5."""

from __future__ import annotations


class DependencyGraph:
    """Tracks which departments and engines depend on which indicators."""

    def __init__(self) -> None:
        # Pre-configured map for Sprint 18
        self._graph = {
            "CPI": ["macro_inflation", "expectations", "regime", "decision"],
            "NFP": ["macro_employment", "expectations", "regime", "decision"],
            "GDP": ["macro_gdp", "regime", "decision"],
            "Retail_Sales": ["macro_retail_sales", "regime"],
            "Housing_Starts": ["macro_housing", "regime"],
        }

    def get_dependents(self, indicator: str) -> list[str]:
        """Returns the list of system components that must be notified when this data updates."""
        return self._graph.get(indicator, ["decision"])
