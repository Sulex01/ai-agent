"""Dashboard Engine — aggregates all dashboard views into MissionControlSnapshot."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import MissionControlSnapshot, MarketReplayState
from core.mission_control.executive_dashboard import ExecutiveDashboardBuilder
from core.mission_control.macro_dashboard import MacroDashboardBuilder
from core.mission_control.expectation_dashboard import ExpectationDashboardBuilder
from core.mission_control.regime_dashboard import RegimeDashboardBuilder
from core.mission_control.cross_asset_dashboard import CrossAssetDashboardBuilder
from core.mission_control.decision_dashboard import DecisionDashboardBuilder
from core.mission_control.calendar_dashboard import CalendarDashboardBuilder
from core.mission_control.validation_dashboard import ValidationDashboardBuilder
from core.mission_control.portfolio_dashboard import PortfolioDashboardBuilder
from core.mission_control.research_dashboard import ResearchDashboardBuilder
from core.mission_control.alert_center import AlertCenter
from core.mission_control.notification_engine import NotificationEngine


class DashboardEngine:
    """Aggregates outputs from every intelligence engine into a unified snapshot."""

    @staticmethod
    def build_snapshot(
        decision: Any = None,
        regime_report: Any = None,
        expectation_report: Any = None,
        cross_asset_report: Any = None,
        calendar_report: Any = None,
        validation_report: Any = None,
        alert_center: AlertCenter | None = None,
        notification_engine: NotificationEngine | None = None,
        replay_state: MarketReplayState | None = None,
    ) -> MissionControlSnapshot:

        exec_view = ExecutiveDashboardBuilder.build(decision, regime_report, cross_asset_report)
        macro_view = MacroDashboardBuilder.build()
        exp_view = ExpectationDashboardBuilder.build(expectation_report)
        regime_view = RegimeDashboardBuilder.build(regime_report)
        cross_asset_view = CrossAssetDashboardBuilder.build(cross_asset_report)
        decision_view = DecisionDashboardBuilder.build(decision)
        calendar_view = CalendarDashboardBuilder.build(calendar_report)
        validation_view = ValidationDashboardBuilder.build(validation_report)
        portfolio_view = PortfolioDashboardBuilder.build()
        research_view = ResearchDashboardBuilder.build()

        alerts = alert_center.get_all_alerts() if alert_center else []
        notifications = notification_engine.get_feed() if notification_engine else []
        rep_state = replay_state or MarketReplayState()

        return MissionControlSnapshot(
            executive=exec_view,
            macro=macro_view,
            expectations=exp_view,
            regime=regime_view,
            cross_asset=cross_asset_view,
            decision=decision_view,
            calendar=calendar_view,
            validation=validation_view,
            portfolio=portfolio_view,
            research=research_view,
            alerts=alerts,
            notifications=notifications,
            replay_state=rep_state,
        )
