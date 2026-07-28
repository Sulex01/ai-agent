"""Registry for Market Regime Intelligence Engine."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.intelligence.regime.engine import MarketRegimeEngine


class RegimeEngineRegistry:
    """Registry registering MarketRegimeEngine as a core meta-intelligence service."""

    _instance: MarketRegimeEngine | None = None

    @classmethod
    def register(cls, engine: MarketRegimeEngine) -> None:
        """Register the MarketRegimeEngine singleton instance."""
        cls._instance = engine

    @classmethod
    def get_engine(cls) -> MarketRegimeEngine:
        """Retrieve the registered MarketRegimeEngine."""
        if cls._instance is None:
            from core.intelligence.regime.engine import MarketRegimeEngine
            cls._instance = MarketRegimeEngine()
        return cls._instance
