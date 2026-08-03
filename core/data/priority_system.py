"""Event Priority System — CTO Upgrade 6."""

from __future__ import annotations

from core.data.models import ReleasePriority


class PrioritySystem:
    """Assigns institutional importance to data releases."""

    def __init__(self) -> None:
        self._priorities = {
            "FOMC": ReleasePriority.CRITICAL,
            "CPI": ReleasePriority.CRITICAL,
            "NFP": ReleasePriority.CRITICAL,
            
            "GDP": ReleasePriority.HIGH,
            "PCE": ReleasePriority.HIGH,
            "Retail_Sales": ReleasePriority.HIGH,
            
            "Housing_Starts": ReleasePriority.MEDIUM,
            "PMI": ReleasePriority.MEDIUM,
            "ISM": ReleasePriority.MEDIUM,
        }

    def get_priority(self, indicator: str) -> ReleasePriority:
        return self._priorities.get(indicator, ReleasePriority.LOW)
