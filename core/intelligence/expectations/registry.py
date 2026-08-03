"""Registry for Market Expectations Intelligence Engine."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.intelligence.expectations.engine import MarketExpectationsEngine


class ExpectationsEngineRegistry:
    """Registry registering MarketExpectationsEngine as a core intelligence service."""

    _instance: MarketExpectationsEngine | None = None

    @classmethod
    def register(cls, engine: MarketExpectationsEngine) -> None:
        """Register the MarketExpectationsEngine singleton instance."""
        cls._instance = engine

    @classmethod
    def get_engine(cls) -> MarketExpectationsEngine:
        """Retrieve the registered MarketExpectationsEngine."""
        if cls._instance is None:
            from core.intelligence.expectations.engine import MarketExpectationsEngine
            cls._instance = MarketExpectationsEngine()
        return cls._instance
