"""Registry for the Cross-Asset Intelligence Engine."""

from __future__ import annotations

from core.intelligence.cross_asset.engine import CrossAssetIntelligenceEngine

_cross_asset_engine_instance: CrossAssetIntelligenceEngine | None = None


def get_cross_asset_engine() -> CrossAssetIntelligenceEngine:
    """Returns the singleton instance of the Cross-Asset Intelligence Engine."""
    global _cross_asset_engine_instance
    if _cross_asset_engine_instance is None:
        _cross_asset_engine_instance = CrossAssetIntelligenceEngine()
    return _cross_asset_engine_instance


def reset_cross_asset_engine() -> None:
    """Resets the singleton instance (useful for unit tests)."""
    global _cross_asset_engine_instance
    _cross_asset_engine_instance = None
