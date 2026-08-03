"""Widget Engine — builds reusable UI widget models."""

from __future__ import annotations

from typing import Any
from core.mission_control.models import UIWidget, WidgetType


class WidgetEngine:
    """Factory and registry for reusable Mission Control widgets."""

    @staticmethod
    def create_widget(
        widget_id: str,
        title: str,
        widget_type: WidgetType,
        data: dict[str, Any],
        width_span: int = 1,
        height_span: int = 1,
    ) -> UIWidget:
        return UIWidget(
            widget_id=widget_id,
            title=title,
            widget_type=widget_type,
            data=data,
            width_span=width_span,
            height_span=height_span,
        )
