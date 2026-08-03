"""Notification Engine — formats and broadcasts live feed notifications."""

from __future__ import annotations

import logging
from core.mission_control.models import NotificationItem

logger = logging.getLogger(__name__)


class NotificationEngine:
    """Manages real-time feed notifications for Mission Control."""

    def __init__(self) -> None:
        self._notifications: list[NotificationItem] = []

    def notify(self, category: str, title: str, body: str) -> NotificationItem:
        item = NotificationItem(category=category, title=title, body=body)
        self._notifications.insert(0, item)
        logger.info(f"NotificationEngine [{category}]: {title}")
        return item

    def get_feed(self, limit: int = 50) -> list[NotificationItem]:
        return self._notifications[:limit]
