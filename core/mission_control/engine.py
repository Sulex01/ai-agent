"""Mission Control Engine — main orchestrator (Sprint 21)."""

from __future__ import annotations

import logging
from typing import Any

from core.mission_control.alert_center import AlertCenter
from core.mission_control.api import MissionControlAPI
from core.mission_control.dashboard_engine import DashboardEngine
from core.mission_control.event_bridge import EventBridge
from core.mission_control.market_replay import MarketReplayEngine
from core.mission_control.models import AlertSeverity, MissionControlSnapshot
from core.mission_control.notification_engine import NotificationEngine
from core.mission_control.state_engine import StateEngine

logger = logging.getLogger(__name__)


class MissionControlEngine:
    """
    The Institutional Operating System for FIOS.

    Subscribes to the event bus, manages UI state, aggregates all 10 dashboard modules,
    handles alert escalation, and serves REST/WebSocket clients.
    """

    def __init__(self, event_bridge: EventBridge | None = None) -> None:
        self.event_bridge = event_bridge or EventBridge()
        self.state_engine = StateEngine()
        self.alert_center = AlertCenter()
        self.notification_engine = NotificationEngine()
        self.market_replay_engine = MarketReplayEngine(self.event_bridge)
        self.api = MissionControlAPI(self.get_snapshot)

        # Wire event bridge
        self.event_bridge.register_handler(self._on_event)
        self.event_bridge.subscribe_all()

    def _on_event(self, topic: str, payload: Any) -> None:
        """Handler for incoming events from the EventBridge."""
        logger.info(f"MissionControlEngine received event topic: {topic}")
        self.state_engine.update_cache(topic, payload)

        # Post live notification
        self.notification_engine.notify(
            category="IntelligenceEvent",
            title=f"Update: {topic}",
            body=str(payload)[:200],
        )

        # Escalate to AlertCenter if high priority or alert
        if topic == "AlertEvent" or getattr(payload, "priority", None) == "Critical":
            self.alert_center.add_alert(
                severity=AlertSeverity.CRITICAL,
                source=topic,
                message=f"Critical event received: {topic}",
                recommended_action="Review Mission Control Executive Dashboard.",
            )

        # Re-aggregate snapshot
        self.refresh_snapshot()

    def update_intelligence(
        self,
        decision: Any = None,
        regime_report: Any = None,
        expectation_report: Any = None,
        cross_asset_report: Any = None,
        calendar_report: Any = None,
        validation_report: Any = None,
    ) -> MissionControlSnapshot:
        """Directly ingests intelligence reports from backend engines."""

        snapshot = DashboardEngine.build_snapshot(
            decision=decision,
            regime_report=regime_report,
            expectation_report=expectation_report,
            cross_asset_report=cross_asset_report,
            calendar_report=calendar_report,
            validation_report=validation_report,
            alert_center=self.alert_center,
            notification_engine=self.notification_engine,
            replay_state=self.market_replay_engine.get_state(),
        )

        self.state_engine.set_snapshot(snapshot)
        logger.info("MissionControlEngine snapshot updated.")
        return snapshot

    def refresh_snapshot(self) -> MissionControlSnapshot:
        """Re-aggregates snapshot using cached intelligence data."""
        snapshot = DashboardEngine.build_snapshot(
            decision=self.state_engine.get_cache("InstitutionalDecision"),
            regime_report=self.state_engine.get_cache("MarketRegimeReport"),
            expectation_report=self.state_engine.get_cache("MarketExpectationReport"),
            cross_asset_report=self.state_engine.get_cache("CrossAssetReport"),
            calendar_report=self.state_engine.get_cache("CalendarReport"),
            validation_report=self.state_engine.get_cache("ValidationReport"),
            alert_center=self.alert_center,
            notification_engine=self.notification_engine,
            replay_state=self.market_replay_engine.get_state(),
        )
        self.state_engine.set_snapshot(snapshot)
        return snapshot

    def get_snapshot(self) -> MissionControlSnapshot:
        """Returns the current Mission Control snapshot (building default if empty)."""
        snapshot = self.state_engine.get_snapshot()
        if snapshot is None:
            snapshot = self.refresh_snapshot()
        return snapshot
