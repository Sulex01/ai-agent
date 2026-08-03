"""Data Revision Intelligence — CTO Upgrade 3."""

from __future__ import annotations

from core.data.models import CanonicalMarketData, RevisionState
import logging

logger = logging.getLogger(__name__)


class RevisionEngine:
    """Tracks initial releases vs. subsequent revisions."""

    def __init__(self) -> None:
        # Maps (indicator, period) to a list of versions
        self._history: dict[str, list[CanonicalMarketData]] = {}

    def process_release(self, data: CanonicalMarketData, period_id: str) -> RevisionState:
        """Determines if this is an initial release or a revision."""
        key = f"{data.indicator}_{period_id}"
        
        if key not in self._history:
            self._history[key] = [data]
            return RevisionState.INITIAL
            
        self._history[key].append(data)
        count = len(self._history[key])
        
        if count == 2:
            return RevisionState.FIRST_REVISION
        elif count == 3:
            return RevisionState.SECOND_REVISION
        else:
            return RevisionState.FINAL_REVISION
            
    def get_revision_history(self, indicator: str, period_id: str) -> list[CanonicalMarketData]:
        return self._history.get(f"{indicator}_{period_id}", [])
