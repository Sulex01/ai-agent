"""Market Outcome Engine — collects and structures the truth dataset."""

from __future__ import annotations

from core.intelligence.validation.models import MarketOutcome
from core.intelligence.analysis.result import SignalDirection


class MarketOutcomeEngine:
    """Ingests real-world data and forms the MarketOutcome truth dataset."""

    def ingest_outcome(
        self,
        target_asset: str,
        actual_direction: SignalDirection,
        actual_magnitude_pct: float,
        time_to_realize_days: float,
        duration_of_move_days: float,
        macro_data: dict[str, float] | None = None
    ) -> MarketOutcome:
        """
        Creates a truth record.
        In a real system, this would subscribe to live market feeds or run nightly batches.
        """
        return MarketOutcome(
            target_asset=target_asset,
            actual_direction=actual_direction,
            actual_magnitude_pct=actual_magnitude_pct,
            time_to_realize_days=time_to_realize_days,
            duration_of_move_days=duration_of_move_days,
            macro_data_releases=macro_data or {}
        )
