"""Layout Engine — constructs and manages dashboard grid layouts."""

from __future__ import annotations

from core.mission_control.models import UILayout, UIWidget, ThemeMode


class LayoutEngine:
    """Manages dashboard layouts and responsive grid configurations."""

    @staticmethod
    def create_layout(
        dashboard_id: str,
        widgets: list[UIWidget],
        theme: ThemeMode = ThemeMode.DARK_BLOOMBERG,
        columns: int = 4,
    ) -> UILayout:
        return UILayout(
            dashboard_id=dashboard_id,
            theme=theme,
            columns=columns,
            widgets=widgets,
        )
