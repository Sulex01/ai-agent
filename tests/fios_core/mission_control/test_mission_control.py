"""Test suite for Mission Control Platform (Sprint 21)."""

from __future__ import annotations

import pytest
from core.mission_control import (
    AlertSeverity,
    ExecutiveDashboardView,
    MacroDashboardView,
    MissionControlEngine,
    MissionControlSnapshot,
    ThemeMode,
    WidgetType,
    get_mission_control,
    reset_mission_control,
)
from core.mission_control.alert_center import AlertCenter
from core.mission_control.api import MissionControlAPI
from core.mission_control.dashboard_engine import DashboardEngine
from core.mission_control.event_bridge import EventBridge
from core.mission_control.layout_engine import LayoutEngine
from core.mission_control.market_replay import MarketReplayEngine
from core.mission_control.notification_engine import NotificationEngine
from core.mission_control.state_engine import StateEngine
from core.mission_control.theme_engine import ThemeEngine
from core.mission_control.widget_engine import WidgetEngine


class TestDashboardBuilders:
    def test_executive_dashboard_builder(self):
        snap = DashboardEngine.build_snapshot()
        assert isinstance(snap.executive, ExecutiveDashboardView)
        assert len(snap.executive.top_risks) >= 1

    def test_all_10_dashboards_present(self):
        snap = DashboardEngine.build_snapshot()
        assert snap.executive is not None
        assert snap.macro is not None
        assert snap.expectations is not None
        assert snap.regime is not None
        assert snap.cross_asset is not None
        assert snap.decision is not None
        assert snap.calendar is not None
        assert snap.validation is not None
        assert snap.portfolio is not None
        assert snap.research is not None


class TestAlertAndNotificationEngines:
    def test_alert_center_severity_filtering(self):
        center = AlertCenter()
        center.add_alert(
            severity=AlertSeverity.CRITICAL,
            source="TestSystem",
            message="Critical Inflation Spike",
            recommended_action="Hedge Equities",
        )
        center.add_alert(
            severity=AlertSeverity.INFO,
            source="TestSystem",
            message="Routine Data Updated",
            recommended_action="None",
        )
        assert len(center.get_all_alerts()) == 2
        criticals = center.get_alerts_by_severity(AlertSeverity.CRITICAL)
        assert len(criticals) == 1
        assert criticals[0].message == "Critical Inflation Spike"

    def test_notification_engine_feed(self):
        engine = NotificationEngine()
        engine.notify("Release", "CPI Released", "CPI YoY 3.2% vs 3.1% expected.")
        feed = engine.get_feed()
        assert len(feed) == 1
        assert feed[0].title == "CPI Released"


class TestMarketReplayEngine:
    def test_market_replay_preset_2008(self):
        bridge = EventBridge()
        engine = MarketReplayEngine(bridge)
        state = engine.start_replay("2008_CRISIS")
        assert state.is_replaying is True
        assert state.active_preset == "2008_CRISIS"
        assert state.events_replayed_count >= 2

        stopped = engine.stop_replay()
        assert stopped.is_replaying is False

    def test_invalid_preset_raises_error(self):
        engine = MarketReplayEngine()
        with pytest.raises(ValueError):
            engine.start_replay("INVALID_PRESET_999")


class TestUIWidgetsLayoutsThemes:
    def test_widget_creation(self):
        widget = WidgetEngine.create_widget(
            widget_id="w1",
            title="Macro Health Gauge",
            widget_type=WidgetType.RISK_GAUGE,
            data={"score": 75.0},
        )
        assert widget.widget_id == "w1"
        assert widget.widget_type == WidgetType.RISK_GAUGE

    def test_layout_creation(self):
        widget = WidgetEngine.create_widget(
            widget_id="w1",
            title="Macro Health Gauge",
            widget_type=WidgetType.RISK_GAUGE,
            data={"score": 75.0},
        )
        layout = LayoutEngine.create_layout(
            dashboard_id="executive_grid",
            widgets=[widget],
            theme=ThemeMode.DARK_BLOOMBERG,
        )
        assert layout.columns == 4
        assert len(layout.widgets) == 1

    def test_theme_palettes(self):
        dark = ThemeEngine.get_theme_palette(ThemeMode.DARK_BLOOMBERG)
        light = ThemeEngine.get_theme_palette(ThemeMode.LIGHT_INSTITUTIONAL)
        assert dark["background"] == "#0B0E14"
        assert light["background"] == "#F6F8FA"


class TestMissionControlAPI:
    def test_api_endpoints(self):
        engine = MissionControlEngine()
        api = engine.api
        assert isinstance(api.get_executive(), ExecutiveDashboardView)
        assert isinstance(api.get_macro(), MacroDashboardView)
        assert len(api.get_alerts()) >= 0


class TestMissionControlEngineOrchestrator:
    def test_full_pipeline_refresh(self):
        reset_mission_control()
        mc = get_mission_control()
        snapshot = mc.refresh_snapshot()
        assert isinstance(snapshot, MissionControlSnapshot)
        assert snapshot.executive.current_regime is not None
        reset_mission_control()

    def test_event_dispatch_updates_state(self):
        reset_mission_control()
        mc = get_mission_control()
        mc.event_bridge.dispatch("CPI", {"actual": 3.2, "indicator": "CPI"})
        cached = mc.state_engine.get_cache("CPI")
        assert cached is not None
        reset_mission_control()
