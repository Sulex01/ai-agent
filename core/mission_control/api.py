"""Backend API router — exposes REST and WebSocket endpoints for Mission Control."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import (
    CalendarDashboardView,
    CrossAssetDashboardView,
    DecisionDashboardView,
    ExecutiveDashboardView,
    ExpectationDashboardView,
    MacroDashboardView,
    MissionControlSnapshot,
    PortfolioDashboardView,
    RegimeDashboardView,
    ResearchCenterView,
    SystemAlert,
    ValidationDashboardView,
)


class MissionControlAPI:
    """REST API and WebSocket query interface for Mission Control frontend clients."""

    def __init__(self, get_snapshot_fn: Any) -> None:
        self._get_snapshot = get_snapshot_fn

    def _get_current(self) -> MissionControlSnapshot:
        snapshot = self._get_snapshot()
        if snapshot is None:
            from core.mission_control.dashboard_engine import DashboardEngine
            snapshot = DashboardEngine.build_snapshot()
        return snapshot

    def get_executive(self) -> ExecutiveDashboardView:
        """GET /executive"""
        return self._get_current().executive

    def get_macro(self) -> MacroDashboardView:
        """GET /macro"""
        return self._get_current().macro

    def get_expectations(self) -> ExpectationDashboardView:
        """GET /expectations"""
        return self._get_current().expectations

    def get_regime(self) -> RegimeDashboardView:
        """GET /regime"""
        return self._get_current().regime

    def get_cross_asset(self) -> CrossAssetDashboardView:
        """GET /cross-asset"""
        return self._get_current().cross_asset

    def get_decision(self) -> DecisionDashboardView:
        """GET /decision"""
        return self._get_current().decision

    def get_calendar(self) -> CalendarDashboardView:
        """GET /calendar"""
        return self._get_current().calendar

    def get_validation(self) -> ValidationDashboardView:
        """GET /validation"""
        return self._get_current().validation

    def get_portfolio(self) -> PortfolioDashboardView:
        """GET /portfolio"""
        return self._get_current().portfolio

    def get_research(self) -> ResearchCenterView:
        """GET /research"""
        return self._get_current().research

    def get_alerts(self) -> list[SystemAlert]:
        """GET /alerts"""
        return self._get_current().alerts

    async def stream_websocket(self) -> MissionControlSnapshot:
        """WebSocket stream payload broadcast."""
        return self._get_current()
