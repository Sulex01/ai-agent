"""Release State Machine — CTO Upgrade 4."""

from __future__ import annotations

import logging
from core.data.models import ReleaseState

logger = logging.getLogger(__name__)


class ReleaseStateMachine:
    """Manages the deterministic lifecycle of a data release."""

    # Valid transitions
    _transitions = {
        ReleaseState.SCHEDULED: [ReleaseState.PREPARING],
        ReleaseState.PREPARING: [ReleaseState.AWAITING_RELEASE],
        ReleaseState.AWAITING_RELEASE: [ReleaseState.RELEASED],
        ReleaseState.RELEASED: [ReleaseState.VALIDATED],
        ReleaseState.VALIDATED: [ReleaseState.NORMALIZED],
        ReleaseState.NORMALIZED: [ReleaseState.DISTRIBUTED],
        ReleaseState.DISTRIBUTED: [ReleaseState.ARCHIVED],
        ReleaseState.ARCHIVED: []
    }

    def __init__(self) -> None:
        self._states: dict[str, ReleaseState] = {}

    def initialize_release(self, release_id: str) -> None:
        self._states[release_id] = ReleaseState.SCHEDULED
        logger.info(f"Release {release_id} initialized in SCHEDULED state.")

    def transition(self, release_id: str, new_state: ReleaseState) -> None:
        if release_id not in self._states:
            raise ValueError(f"Unknown release {release_id}")
            
        current = self._states[release_id]
        if new_state not in self._transitions[current]:
            raise ValueError(f"Invalid transition from {current} to {new_state}")
            
        self._states[release_id] = new_state
        logger.info(f"Release {release_id} transitioned to {new_state}.")

    def get_state(self, release_id: str) -> ReleaseState:
        return self._states.get(release_id, ReleaseState.SCHEDULED)
