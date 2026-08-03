"""Data Intelligence Platform — top-level orchestrator (Sprint 18)."""

from __future__ import annotations

import logging
from datetime import datetime
from core.data.adapters.base import BaseDataAdapter
from core.data.adapters.fred import FredAdapter
from core.data.collector import IntelligentDataCollector
from core.data.consensus_engine import ConsensusEngine
from core.data.revision_engine import RevisionEngine
from core.data.state_machine import ReleaseStateMachine
from core.data.dependency_graph import DependencyGraph
from core.data.priority_system import PrioritySystem
from core.data.lineage_engine import LineageEngine
from core.data.versioning_engine import VersioningEngine
from core.data.time_sync_engine import TimeSyncEngine
from core.data.recovery_engine import RecoveryEngine
from core.data.scheduler import EventScheduler
from core.data.validator import DataValidator
from core.data.normalizer import NormalizationEngine
from core.data.quality_engine import DataQualityEngine
from core.data.history import HistoricalStorageEngine
from core.data.event_bus import InternalEventBus
from core.data.health import ProviderHealthMonitor
from core.data.cache import DataCacheLayer
from core.data.replay_engine import HistoricalReplayEngine
from core.data.monitoring import MonitoringEngine
from core.data.metadata import MetadataEngine
from core.data.models import CanonicalMarketData, ReleaseEvent, ReleaseState, ProviderHealth

logger = logging.getLogger(__name__)


class DataIntelligencePlatform:
    """
    The operating system for all incoming market intelligence.

    Orchestrates the full pipeline:
    External Provider → Collect → Quality → Validate → Normalize
    → Version → History → State Machine → Event Bus → Consumers
    """

    def __init__(self, adapters: list[BaseDataAdapter] | None = None) -> None:
        # Default adapter set for Sprint 18
        _adapters: list[BaseDataAdapter] = adapters or [FredAdapter()]

        # Core pipeline components
        self.collector = IntelligentDataCollector(_adapters)
        self.consensus_engine = ConsensusEngine()
        self.revision_engine = RevisionEngine()
        self.state_machine = ReleaseStateMachine()
        self.dependency_graph = DependencyGraph()
        self.priority_system = PrioritySystem()
        self.lineage_engine = LineageEngine()
        self.versioning_engine = VersioningEngine()
        self.time_sync = TimeSyncEngine()
        self.recovery_engine = RecoveryEngine(self.collector)
        self.scheduler = EventScheduler()
        self.validator = DataValidator()
        self.normalizer = NormalizationEngine()
        self.quality_engine = DataQualityEngine()
        self.history = HistoricalStorageEngine()
        self.event_bus = InternalEventBus()
        self.health_monitor = ProviderHealthMonitor(_adapters)
        self.cache = DataCacheLayer()
        self.replay_engine = HistoricalReplayEngine(self.event_bus)
        self.monitoring = MonitoringEngine()
        self.metadata_engine = MetadataEngine()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def ingest(self, data: CanonicalMarketData, period_id: str = "latest") -> ReleaseEvent:
        """
        Runs a CanonicalMarketData object through the full validation,
        versioning, and distribution pipeline.
        """
        start_time = self.time_sync.get_clock()
        release_id = str(data.id)

        # 1. Register in state machine
        self.state_machine.initialize_release(release_id)

        # 2. Validate
        self.state_machine.transition(release_id, ReleaseState.VALIDATED)
        self.validator.validate(data)

        # 3. Normalize indicator name
        canonical_name = self.normalizer.normalize_indicator_name(data.indicator)
        self.state_machine.transition(release_id, ReleaseState.NORMALIZED)

        # 4. Determine revision state
        revision_state = self.revision_engine.process_release(data, period_id)

        # 5. Version the data (never overwrite)
        self.versioning_engine.save_version(data)

        # 6. Lineage tracking
        self.lineage_engine.record_creation(data.id, sources=[data.source])
        self.lineage_engine.record_step(data.id, "Validated")
        self.lineage_engine.record_step(data.id, "Normalized")

        # 7. Persist to historical storage
        self.history.save(data)

        # 8. Update cache
        self.cache.set(canonical_name, data)

        # 9. Build release event
        priority = self.priority_system.get_priority(canonical_name)
        event = ReleaseEvent(
            indicator=canonical_name,
            priority=priority,
            state=ReleaseState.RELEASED,
            data=data,
            message=f"{canonical_name} released. Revision: {revision_state.value}. Priority: {priority.value}.",
        )

        # 10. Publish to event bus (triggers all subscribers)
        self.state_machine.transition(release_id, ReleaseState.DISTRIBUTED)
        self.event_bus.publish(event)

        # 11. Track latency
        end_time = self.time_sync.get_clock()
        latency = self.time_sync.calculate_latency_ms(start_time, end_time)
        self.monitoring.record_event("INGEST", canonical_name, data.source, latency)

        logger.info(f"Ingested {canonical_name} in {latency:.1f}ms. Revision: {revision_state.value}.")
        return event

    def get_provider_health(self) -> dict[str, ProviderHealth]:
        return self.health_monitor.check_all()

    def get_latest(self, indicator: str) -> CanonicalMarketData | None:
        """Return cached latest value for an indicator."""
        return self.cache.get(indicator)

    def get_history(self, indicator: str) -> list[CanonicalMarketData]:
        return self.history.query(indicator)

    def schedule_release(self, indicator: str, expected_time: datetime) -> ReleaseEvent:
        return self.scheduler.schedule_event(indicator, expected_time)

    def replay_period(self, session_name: str) -> list[ReleaseEvent]:
        return self.replay_engine.replay(session_name)
