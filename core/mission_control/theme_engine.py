"""Theme Engine — manages color palettes and visual styles."""

from __future__ import annotations

from core.mission_control.models import ThemeMode


class ThemeEngine:
    """Provides style definitions for Bloomberg Terminal / Institutional UI modes."""

    @staticmethod
    def get_theme_palette(mode: ThemeMode) -> dict[str, str]:
        if mode == ThemeMode.DARK_BLOOMBERG:
            return {
                "background": "#0B0E14",
                "surface": "#161B22",
                "text_primary": "#F0F6FC",
                "accent_amber": "#FF9E00",
                "accent_green": "#00E676",
                "accent_red": "#FF5252",
                "border": "#30363D",
            }
        elif mode == ThemeMode.LIGHT_INSTITUTIONAL:
            return {
                "background": "#F6F8FA",
                "surface": "#FFFFFF",
                "text_primary": "#24292F",
                "accent_amber": "#D97706",
                "accent_green": "#16A34A",
                "accent_red": "#DC2626",
                "border": "#D0D7DE",
            }
        else:
            return {
                "background": "#000000",
                "surface": "#121212",
                "text_primary": "#FFFFFF",
                "accent_amber": "#FFFF00",
                "accent_green": "#00FF00",
                "accent_red": "#FF0000",
                "border": "#FFFFFF",
            }
