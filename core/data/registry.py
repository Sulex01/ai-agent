"""Registry for the Data Intelligence Platform — singleton provider."""

from __future__ import annotations

from core.data.engine import DataIntelligencePlatform

_dip_instance: DataIntelligencePlatform | None = None


def get_data_platform() -> DataIntelligencePlatform:
    """Returns the global singleton instance of the Data Intelligence Platform."""
    global _dip_instance
    if _dip_instance is None:
        _dip_instance = DataIntelligencePlatform()
    return _dip_instance


def reset_data_platform() -> None:
    """Resets the singleton — useful in tests."""
    global _dip_instance
    _dip_instance = None
