"""Market Replay Engine — replays historical events through the EventBus."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from core.mission_control.models import MarketReplayState
from core.mission_control.event_bridge import EventBridge
from core.data.models import ReleaseEvent, ReleasePriority, ReleaseState, CanonicalMarketData, DataMetadata

logger = logging.getLogger(__name__)

PRESETS = {
    "2008_CRISIS": [
        ("Lehman_Bankruptcy", "USD", 0.0, 1.0),
        ("Fed_Emergency_Cut", "Fed_Funds", 1.0, 2.0),
    ],
    "COVID_CRASH": [
        ("Global_Lockdown", "VIX", 82.0, 15.0),
        ("Fed_Zero_Bound", "Fed_Funds", 0.25, 1.75),
    ],
    "2022_INFLATION": [
        ("CPI_YoY_Peak", "CPI", 9.1, 8.8),
        ("Fed_75bps_Hike", "Fed_Funds", 3.25, 2.50),
    ],
    "2018_POWELL_PIVOT": [
        ("Auto_Pilot_QT", "US10Y", 3.25, 3.00),
    ],
    "1994_TIGHTENING": [
        ("Surprise_Bond_Selloff", "US10Y", 7.50, 6.00),
    ],
}


class MarketReplayEngine:
    """Replays historical macro events to simulate real-time dashboard updates."""

    def __init__(self, event_bridge: EventBridge | None = None) -> None:
        self.event_bridge = event_bridge or EventBridge()
        self._state = MarketReplayState()

    def get_state(self) -> MarketReplayState:
        return self._state

    def start_replay(self, preset_name: str) -> MarketReplayState:
        if preset_name not in PRESETS:
            raise ValueError(f"Unknown preset: {preset_name}. Valid presets: {list(PRESETS.keys())}")

        events = PRESETS[preset_name]
        logger.info(f"Starting Market Replay for preset: {preset_name} ({len(events)} events)")

        for indicator, asset, actual, prev in events:
            metadata = DataMetadata(
                provider="HistoricalReplay",
                version=1,
                received_time=datetime.now(timezone.utc),
                release_time=datetime.now(timezone.utc),
                confidence=100.0,
                latency_ms=0.0,
                checksum="replay_hash",
                quality_score=100.0,
            )
            data = CanonicalMarketData(
                indicator=indicator,
                asset=asset,
                source="ReplayEngine",
                actual=actual,
                previous=prev,
                release_time=datetime.now(timezone.utc),
                quality_score=100.0,
                confidence=100.0,
                metadata=metadata,
            )
            release_event = ReleaseEvent(
                indicator=indicator,
                priority=ReleasePriority.CRITICAL,
                state=ReleaseState.RELEASED,
                data=data,
                message=f"Historical Replay event: {indicator}",
            )
            self.event_bridge.dispatch(indicator, release_event)

        self._state = MarketReplayState(
            is_replaying=True,
            active_preset=preset_name,
            current_replay_time=datetime.now(timezone.utc),
            events_replayed_count=len(events),
        )
        return self._state

    def stop_replay(self) -> MarketReplayState:
        self._state = MarketReplayState(is_replaying=False, active_preset=None)
        logger.info("Market Replay stopped.")
        return self._state
