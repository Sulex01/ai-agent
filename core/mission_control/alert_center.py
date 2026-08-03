"""Alert Center — manages critical system and market alerts."""

from __future__ import annotations

import logging
from core.mission_control.models import AlertSeverity, SystemAlert

logger = logging.getLogger(__name__)


class AlertCenter:
    """Stores and filters real-time institutional alerts."""

    def __init__(self) -> None:
        self._alerts: list[SystemAlert] = []

    def add_alert(
        self,
        severity: AlertSeverity,
        source: str,
        message: str,
        recommended_action: str,
    ) -> SystemAlert:
        alert = SystemAlert(
            severity=severity,
            source=source,
            message=message,
            recommended_action=recommended_action,
        )
        self._alerts.insert(0, alert)  # newest first
        logger.info(f"AlertCenter added alert [{severity.value}] from {source}: {message}")
        return alert

    def get_all_alerts(self) -> list[SystemAlert]:
        return list(self._alerts)

    def get_alerts_by_severity(self, severity: AlertSeverity) -> list[SystemAlert]:
        return [a for a in self._alerts if a.severity == severity]
