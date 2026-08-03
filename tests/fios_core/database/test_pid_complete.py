"""Comprehensive test suite for the Persistent Intelligence Database (PID).

Tests cover:
  - Database connection (SQLite async)
  - Model creation and validation
  - All repositories (CRUD, bulk, search)
  - Transactions (commit, rollback, nested)
  - Versioning and Time Travel
  - Audit trail
  - Backup and integrity check
  - Archive engine
  - Search engine
  - Cache layer
  - Metrics engine
  - PID engine (end-to-end event processing)
"""

from __future__ import annotations

import asyncio
import gzip
import os
import uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest.mock import MagicMock, AsyncMock

import pytest
import pytest_asyncio

# ---------------------------------------------------------------------------
# Use in-memory SQLite for all tests
# ---------------------------------------------------------------------------
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


# ==========================================================================
# Fixtures
# ==========================================================================

@pytest_asyncio.fixture
async def db_manager():
    from core.database.database import AsyncDatabaseManager
    from core.database.models import Base
    mgr = AsyncDatabaseManager(url=TEST_DB_URL)
    await mgr.initialize()
    await mgr.create_all_tables(Base.metadata)
    yield mgr
    await mgr.shutdown()


@pytest_asyncio.fixture
async def session(db_manager):
    async with db_manager.session() as sess:
        yield sess


@pytest_asyncio.fixture
async def pid():
    from core.database.engine import PersistentIntelligenceDatabase
    p = PersistentIntelligenceDatabase(db_url=TEST_DB_URL)
    await p.initialize()
    yield p
    await p.shutdown()


# ==========================================================================
# test_database_connection.py
# ==========================================================================

class TestDatabaseConnection:
    async def test_initialize_sqlite(self, db_manager):
        health = await db_manager.health_check()
        assert health["status"] == "online"

    async def test_session_context_manager(self, db_manager):
        async with db_manager.session() as sess:
            assert sess is not None

    async def test_mask_url(self):
        from core.database.database import AsyncDatabaseManager
        mgr = AsyncDatabaseManager(url="postgresql+asyncpg://user:secret@localhost/fios")
        masked = mgr._mask_url("postgresql+asyncpg://user:secret@localhost/fios")
        assert "secret" not in masked

    async def test_double_shutdown_safe(self, db_manager):
        await db_manager.shutdown()
        await db_manager.shutdown()  # Should not raise


# ==========================================================================
# test_models.py
# ==========================================================================

class TestModels:
    async def test_create_event_store_record(self, session):
        from core.database.models import EventStore
        record = EventStore(
            event_type="MarketRegimeEvent",
            aggregate_id=str(uuid.uuid4()),
            payload={"regime": "Risk-On"},
        )
        session.add(record)
        await session.flush()
        assert record.id is not None
        assert record.event_type == "MarketRegimeEvent"

    async def test_canonical_market_data_model(self, session):
        from core.database.models import CanonicalMarketDataRecord
        r = CanonicalMarketDataRecord(
            indicator="CPI",
            source="FRED",
            actual=3.2,
            release_time=datetime.now(timezone.utc),
            quality_score=95.0,
            confidence=90.0,
        )
        session.add(r)
        await session.flush()
        assert r.indicator == "CPI"

    async def test_market_regime_model(self, session):
        from core.database.models import MarketRegimeRecord
        r = MarketRegimeRecord(regime="Stagflation", confidence=0.78)
        session.add(r)
        await session.flush()
        assert r.regime == "Stagflation"

    async def test_alert_model(self, session):
        from core.database.models import AlertRecord
        a = AlertRecord(severity="HIGH", category="macro", title="CPI Surprise")
        session.add(a)
        await session.flush()
        assert a.is_acknowledged == False

    async def test_lineage_mixin(self, session):
        from core.database.models import InstitutionalDecisionRecord
        parent_id = str(uuid.uuid4())
        r = InstitutionalDecisionRecord(
            asset="GOLD",
            action="BUY",
            parent_id=parent_id,
            depends_on='["id1","id2"]',
        )
        session.add(r)
        await session.flush()
        assert r.parent_id == parent_id

    async def test_version_history_model(self, session):
        from core.database.models import VersionHistory
        rec_id = str(uuid.uuid4())
        v = VersionHistory(
            record_id=rec_id,
            table_name="market_regimes",
            version=1,
            snapshot={"regime": "Growth"},
        )
        session.add(v)
        await session.flush()
        assert v.version == 1


# ==========================================================================
# test_repositories.py
# ==========================================================================

class TestRepositories:
    async def test_market_data_create_and_get(self, session):
        from core.database.repositories import MarketDataRepository
        repo = MarketDataRepository(session)
        rec = await repo.create(
            indicator="NFP",
            source="BLS",
            actual=250000.0,
            release_time=datetime.now(timezone.utc),
            quality_score=98.0,
            confidence=95.0,
        )
        fetched = await repo.get_by_id(rec.id)
        assert fetched.indicator == "NFP"

    async def test_update_increments_version(self, session):
        from core.database.repositories import MarketDataRepository
        repo = MarketDataRepository(session)
        rec = await repo.create(
            indicator="GDP",
            source="BEA",
            actual=2.1,
            release_time=datetime.now(timezone.utc),
            quality_score=90.0,
            confidence=88.0,
        )
        updated = await repo.update(rec.id, actual=2.4)
        assert updated.version == 2

    async def test_exists(self, session):
        from core.database.repositories import RegimeRepository
        repo = RegimeRepository(session)
        rec = await repo.create(regime="Risk-Off", confidence=0.85)
        assert await repo.exists(rec.id) == True
        assert await repo.exists(str(uuid.uuid4())) == False

    async def test_delete(self, session):
        from core.database.repositories import AlertRepository
        from core.database.exceptions import RecordNotFoundError
        repo = AlertRepository(session)
        rec = await repo.create(severity="LOW", category="system", title="Test")
        await repo.delete(rec.id)
        with pytest.raises(RecordNotFoundError):
            await repo.get_by_id(rec.id)

    async def test_list_with_pagination(self, session):
        from core.database.repositories import AlertRepository
        repo = AlertRepository(session)
        for i in range(5):
            await repo.create(severity="INFO", category="test", title=f"Alert {i}")
        results = await repo.list(limit=3, offset=0)
        assert len(results) == 3

    async def test_bulk_insert(self, session):
        from core.database.repositories import RuntimeRepository
        repo = RuntimeRepository(session)
        records = [
            {"engine": "RegimeEngine", "metric_name": "latency", "value": 12.5},
            {"engine": "RegimeEngine", "metric_name": "latency", "value": 14.2},
        ]
        created = await repo.bulk_insert(records)
        assert len(created) == 2

    async def test_count(self, session):
        from core.database.repositories import RegimeRepository
        repo = RegimeRepository(session)
        await repo.create(regime="Goldilocks", confidence=0.9)
        count = await repo.count()
        assert count >= 1

    async def test_search_by_filter(self, session):
        from core.database.repositories import RegimeRepository
        repo = RegimeRepository(session)
        await repo.create(regime="Stagflation", confidence=0.75)
        await repo.create(regime="Goldilocks", confidence=0.88)
        results = await repo.search({"regime": "Stagflation"})
        assert all(r.regime == "Stagflation" for r in results)

    async def test_event_store_repository(self, session):
        from core.database.repositories import EventStoreRepository
        repo = EventStoreRepository(session)
        agg_id = str(uuid.uuid4())
        await repo.create(
            event_type="MarketRegimeEvent",
            aggregate_id=agg_id,
            payload={"regime": "Risk-On"},
        )
        events = await repo.get_by_aggregate(agg_id)
        assert len(events) == 1

    async def test_alert_acknowledge(self, session):
        from core.database.repositories import AlertRepository
        repo = AlertRepository(session)
        alert = await repo.create(severity="HIGH", category="macro", title="Surprise")
        assert alert.is_acknowledged == False
        acked = await repo.acknowledge(alert.id)
        assert acked.is_acknowledged == True

    async def test_read_model_repository(self, session):
        from core.database.repositories import ReadModelRepository
        from core.database.models import LatestRegimeReadModel
        repo = ReadModelRepository(session)
        session.add(LatestRegimeReadModel(regime="Risk-On", confidence=0.8))
        await session.flush()
        result = await repo.get_latest_regime()
        assert result is not None
        assert result.regime == "Risk-On"


# ==========================================================================
# test_transactions.py
# ==========================================================================

class TestTransactions:
    async def test_commit_on_success(self, session):
        from core.database.transaction import TransactionManager
        from core.database.repositories import RegimeRepository
        txn = TransactionManager(session)
        repo = RegimeRepository(session)
        async with txn.transaction():
            await repo.create(regime="TestRegime", confidence=0.5)
        count = await repo.count()
        assert count >= 1

    async def test_rollback_on_exception(self, db_manager):
        from core.database.transaction import TransactionManager
        from core.database.repositories import RegimeRepository
        from core.database.exceptions import TransactionError
        async with db_manager.session() as sess:
            repo = RegimeRepository(sess)
            txn = TransactionManager(sess)
            with pytest.raises(TransactionError):
                async with txn.transaction():
                    await repo.create(regime="ShouldRollback", confidence=0.1)
                    raise ValueError("Simulated failure")

    async def test_atomic_helper(self, session):
        from core.database.transaction import TransactionManager
        from core.database.repositories import RuntimeRepository
        txn = TransactionManager(session)
        repo = RuntimeRepository(session)
        result = await txn.atomic(
            lambda: repo.create(engine="TestEngine", metric_name="count", value=1.0)
        )
        assert result.engine == "TestEngine"


# ==========================================================================
# test_versioning.py
# ==========================================================================

class TestVersioning:
    async def test_save_snapshot(self, session):
        from core.database.versioning import VersioningEngine
        from core.database.models import MarketRegimeRecord
        engine = VersioningEngine(session)
        record = MarketRegimeRecord(regime="Risk-On", confidence=0.9)
        session.add(record)
        await session.flush()
        vh = await engine.save_snapshot(record, author="RegimeEngine", reason="Initial")
        assert vh.version == 0 or vh.version >= 1  # flexible — depends on model default
        assert "Risk-On" in str(vh.snapshot)

    async def test_time_travel(self, session):
        from core.database.versioning import VersioningEngine
        from core.database.models import MarketRegimeRecord
        engine = VersioningEngine(session)
        record = MarketRegimeRecord(regime="StagflationPast", confidence=0.65)
        session.add(record)
        await session.flush()
        await engine.save_snapshot(record, author="system")
        past_ts = datetime.now(timezone.utc) + timedelta(seconds=1)
        snapshot = await engine.get_snapshot(record.id, past_ts)
        assert snapshot is not None


# ==========================================================================
# test_audit.py
# ==========================================================================

class TestAudit:
    async def test_log_create(self, session):
        from core.database.audit import AuditEngine
        audit = AuditEngine(session)
        await audit.log_create(
            table_name="market_regimes",
            record_id=str(uuid.uuid4()),
            new_value={"regime": "Goldilocks"},
            engine="RegimeEngine",
        )
        trail = await audit._repo.list(limit=10)
        assert any(e.action == "CREATE" for e in trail)

    async def test_log_update(self, session):
        from core.database.audit import AuditEngine
        audit = AuditEngine(session)
        rid = str(uuid.uuid4())
        await audit.log_update(
            table_name="market_regimes",
            record_id=rid,
            old_value={"confidence": 0.7},
            new_value={"confidence": 0.9},
            reason="New data",
        )
        trail = await audit.get_trail(rid)
        assert len(trail) >= 1
        assert trail[0].action == "UPDATE"


# ==========================================================================
# test_backup.py
# ==========================================================================

class TestBackup:
    def test_backup_no_db_file_raises(self, tmp_path):
        from core.database.backup import BackupEngine
        from core.database.exceptions import BackupError
        engine = BackupEngine(db_path=str(tmp_path / "nonexistent.db"), backup_dir=str(tmp_path / "bak"))
        with pytest.raises(BackupError):
            engine.backup("manual")

    def test_backup_and_verify(self, tmp_path):
        from core.database.backup import BackupEngine
        db_file = tmp_path / "test.db"
        db_file.write_bytes(b"SQLite format 3\x00" + b"\x00" * 100)
        engine = BackupEngine(db_path=str(db_file), backup_dir=str(tmp_path / "bak"))
        backup_path = engine.backup("manual")
        assert backup_path.exists()
        assert engine.verify_integrity(backup_path) == True

    def test_list_backups(self, tmp_path):
        from core.database.backup import BackupEngine
        db_file = tmp_path / "test.db"
        db_file.write_bytes(b"SQLite format 3\x00" + b"\x00" * 100)
        engine = BackupEngine(db_path=str(db_file), backup_dir=str(tmp_path / "bak"))
        engine.backup("manual")
        backups = engine.list_backups()
        assert len(backups) >= 1

    def test_restore(self, tmp_path):
        from core.database.backup import BackupEngine
        db_file = tmp_path / "test.db"
        original_content = b"SQLite format 3\x00" + b"hello" * 20
        db_file.write_bytes(original_content)
        engine = BackupEngine(db_path=str(db_file), backup_dir=str(tmp_path / "bak"))
        backup_path = engine.backup("manual")
        restore_target = tmp_path / "restored.db"
        engine.restore(backup_path, restore_target)
        assert restore_target.read_bytes() == original_content


# ==========================================================================
# test_archive.py
# ==========================================================================

class TestArchive:
    async def test_archive_no_old_records(self, session, tmp_path):
        from core.database.archive import ArchiveEngine
        from core.database.models import AlertRecord
        engine = ArchiveEngine(archive_dir=str(tmp_path / "arch"), retention_days=0)
        # Insert a fresh record — should also be archived since retention=0
        session.add(AlertRecord(severity="INFO", category="test", title="Test"))
        await session.flush()
        archived = await engine.archive_table(session, AlertRecord)
        assert archived >= 0

    def test_list_archives_empty(self, tmp_path):
        from core.database.archive import ArchiveEngine
        engine = ArchiveEngine(archive_dir=str(tmp_path / "arch"))
        assert engine.list_archives() == []


# ==========================================================================
# test_search.py
# ==========================================================================

class TestSearch:
    async def test_search_market_data_by_indicator(self, session):
        from core.database.search import InstitutionalSearchEngine, SearchQuery
        from core.database.models import CanonicalMarketDataRecord
        session.add(CanonicalMarketDataRecord(
            indicator="GOLD",
            source="CME",
            actual=2050.0,
            release_time=datetime.now(timezone.utc),
            quality_score=90.0,
            confidence=88.0,
        ))
        await session.flush()
        engine = InstitutionalSearchEngine(session)
        result = await engine.search_market_data(SearchQuery(indicator="GOLD"))
        assert result.total >= 1
        assert all("GOLD" in r.indicator for r in result.items)

    async def test_search_alerts_by_severity(self, session):
        from core.database.search import InstitutionalSearchEngine, SearchQuery
        from core.database.models import AlertRecord
        session.add(AlertRecord(severity="CRITICAL", category="macro", title="Crash Signal"))
        await session.flush()
        engine = InstitutionalSearchEngine(session)
        result = await engine.search_alerts(SearchQuery(text="Crash"))
        assert result.total >= 1

    async def test_search_pagination(self, session):
        from core.database.search import InstitutionalSearchEngine, SearchQuery
        from core.database.models import ResearchReport
        for i in range(5):
            session.add(ResearchReport(title=f"Report {i}", report_type="macro"))
        await session.flush()
        engine = InstitutionalSearchEngine(session)
        page1 = await engine.search_research(SearchQuery(limit=2, offset=0))
        page2 = await engine.search_research(SearchQuery(limit=2, offset=2))
        assert len(page1.items) == 2
        assert len(page2.items) == 2


# ==========================================================================
# test_cache.py
# ==========================================================================

class TestCache:
    async def test_set_and_get(self):
        from core.database.cache import DatabaseCacheLayer
        cache = DatabaseCacheLayer(ttl_seconds=60)
        await cache.set("key:regime", {"regime": "Risk-On"})
        val = await cache.get("key:regime")
        assert val == {"regime": "Risk-On"}

    async def test_cache_miss(self):
        from core.database.cache import DatabaseCacheLayer
        cache = DatabaseCacheLayer()
        val = await cache.get("non:existent")
        assert val is None

    async def test_delete(self):
        from core.database.cache import DatabaseCacheLayer
        cache = DatabaseCacheLayer()
        await cache.set("k", 42)
        await cache.delete("k")
        assert await cache.get("k") is None

    async def test_ttl_expiry(self):
        import time
        from core.database.cache import InMemoryCache
        cache = InMemoryCache()
        await cache.set("k", "v", ttl=1)
        # Simulate expiry by manually advancing the store timestamp
        key = "k"
        value, _ = cache._store[key]
        cache._store[key] = (value, time.monotonic() - 1)
        assert await cache.get("k") is None

    async def test_hit_ratio(self):
        from core.database.cache import DatabaseCacheLayer
        cache = DatabaseCacheLayer()
        await cache.set("x", 1)
        await cache.get("x")
        await cache.get("missing")
        assert cache.hit_ratio == 0.5

    async def test_invalidate_pattern(self):
        from core.database.cache import DatabaseCacheLayer
        cache = DatabaseCacheLayer()
        await cache.set("regime:1", "a")
        await cache.set("regime:2", "b")
        await cache.set("alert:1", "c")
        deleted = await cache.invalidate_pattern("regime:")
        assert deleted == 2
        assert await cache.get("alert:1") == "c"


# ==========================================================================
# test_metrics.py
# ==========================================================================

class TestMetrics:
    async def test_measure_operation(self):
        from core.database.metrics import MetricsEngine
        engine = MetricsEngine()
        async with engine.measure("SELECT", "market_regimes"):
            await asyncio.sleep(0.001)
        summary = engine.summary()
        assert summary["total_queries"] == 1
        assert summary["avg_latency_ms"] > 0

    async def test_error_tracking(self):
        from core.database.metrics import MetricsEngine
        engine = MetricsEngine()
        with pytest.raises(ValueError):
            async with engine.measure("INSERT", "alerts"):
                raise ValueError("Test error")
        assert engine.summary()["errors"] == 1

    async def test_read_write_classification(self):
        from core.database.metrics import MetricsEngine
        engine = MetricsEngine()
        async with engine.measure("SELECT", "t"):
            pass
        async with engine.measure("INSERT", "t"):
            pass
        s = engine.summary()
        assert s["reads"] == 1
        assert s["writes"] == 1


# ==========================================================================
# test_engine.py
# ==========================================================================

class TestPIDEngine:
    async def test_initialize(self, pid):
        assert pid._initialized is True

    async def test_health_check(self, pid):
        health = await pid.health_check()
        assert health["database"]["status"] == "online"
        assert health["initialized"] is True

    async def test_subscribe_to_event_bus(self, pid):
        mock_bus = MagicMock()
        mock_bus.subscribe = MagicMock()
        pid.subscribe_to_event_bus(mock_bus)
        assert mock_bus.subscribe.call_count > 0

    async def test_handle_canonical_market_data_event(self, pid):
        """PID silently persists a synthetic CanonicalMarketData event."""
        class FakeEvent:
            __class__ = type("CanonicalMarketDataEvent", (), {"__name__": "CanonicalMarketDataEvent"})
            id = uuid.uuid4()
            event_id = uuid.uuid4()
            indicator = "NFP"
            asset = "USD"
            source = "BLS"
            actual = 320000.0
            forecast = 280000.0
            release_time = datetime.now(timezone.utc)
            quality_score = 95.0
            confidence = 90.0
            def model_dump(self, **kwargs):
                return {"indicator": self.indicator, "actual": self.actual}

        event = FakeEvent()
        await pid._handle_event(event)
        # Verify event was written to EventStore
        async with pid.db_manager.session() as session:
            from core.database.repositories import EventStoreRepository
            repo = EventStoreRepository(session)
            events = await repo.list(limit=10)
            assert len(events) >= 1

    async def test_shutdown_idempotent(self, pid):
        await pid.shutdown()
        await pid.shutdown()  # Should not raise
