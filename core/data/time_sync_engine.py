"""Time Synchronization Engine — CTO Upgrade 9."""

from __future__ import annotations

from datetime import datetime, timezone

class TimeSyncEngine:
    """Provides one institutional clock for the entire system."""

    @staticmethod
    def get_clock() -> datetime:
        return datetime.now(timezone.utc)
        
    @staticmethod
    def calculate_latency_ms(start: datetime, end: datetime) -> float:
        return (end - start).total_seconds() * 1000.0
