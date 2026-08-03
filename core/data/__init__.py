"""Data Intelligence Platform (Sprint 18).

FIOS's nervous system — the single source of truth for all market intelligence.
"""

from core.data.engine import DataIntelligencePlatform
from core.data.registry import get_data_platform, reset_data_platform
from core.data.models import (
    CanonicalMarketData,
    DataMetadata,
    DataQualityMetrics,
    ProviderHealth,
    DataLineage,
    ConsensusResult,
    ReleaseEvent,
    ReleasePriority,
    ReleaseState,
    RevisionState,
)
from core.data.adapters.base import BaseDataAdapter
from core.data.adapters.fred import FredAdapter
from core.data.event_bus import InternalEventBus

__all__ = [
    "DataIntelligencePlatform",
    "get_data_platform",
    "reset_data_platform",
    "CanonicalMarketData",
    "DataMetadata",
    "DataQualityMetrics",
    "ProviderHealth",
    "DataLineage",
    "ConsensusResult",
    "ReleaseEvent",
    "ReleasePriority",
    "ReleaseState",
    "RevisionState",
    "BaseDataAdapter",
    "FredAdapter",
    "InternalEventBus",
]
