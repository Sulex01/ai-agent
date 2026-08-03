"""Decision Memory Engine — stores and tracks historical institutional decisions."""

from __future__ import annotations

import logging
from core.intelligence.decision.models import DecisionMemoryEntry
from core.intelligence.analysis.result import SignalDirection

logger = logging.getLogger(__name__)

class DecisionMemoryEngine:
    """Stores every institutional decision and tracks outcomes."""

    def __init__(self) -> None:
        # In a real system, this would be backed by a database
        self._history: list[DecisionMemoryEntry] = []
        
    def record_decision(
        self,
        bias: SignalDirection,
        confidence: float,
        conviction: float,
        regime: str,
    ) -> DecisionMemoryEntry:
        """Records a new decision into memory."""
        entry = DecisionMemoryEntry(
            decision_number=len(self._history) + 1,
            bias=bias,
            confidence=confidence,
            conviction=conviction,
            regime=regime,
        )
        self._history.append(entry)
        logger.info(f"Recorded Institutional Decision #{entry.decision_number}: {bias.value}")
        return entry
        
    def update_outcome(
        self,
        decision_number: int,
        outcome: str,
        accuracy: float,
        mistakes: list[str],
        lessons: list[str],
    ) -> None:
        """Updates a historical decision with post-mortem data."""
        # Simulated DB update
        pass
