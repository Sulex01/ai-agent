"""Database package — Persistent Intelligence Database (PID)."""

from core.database.engine import PersistentIntelligenceDatabase, FIOSEventTypes
from core.database.database import AsyncDatabaseManager
from core.database.registry import get_database, close_database, get_database_sync
from core.database.models import Base
from core.database.exceptions import (
    PIDBaseException,
    DatabaseConnectionError,
    MigrationError,
    PersistenceError,
    RepositoryError,
    TransactionError,
    RecordNotFoundError,
    OptimisticLockError,
)
from core.database.repositories import (
    MarketDataRepository,
    DecisionRepository,
    ExpectationRepository,
    RegimeRepository,
    ValidationRepository,
    PortfolioRepository,
    ResearchRepository,
    AlertRepository,
    AuditRepository,
    RuntimeRepository,
    EventStoreRepository,
    VersionHistoryRepository,
    ReadModelRepository,
)
from core.database.transaction import TransactionManager
from core.database.versioning import VersioningEngine
from core.database.audit import AuditEngine
from core.database.cache import DatabaseCacheLayer
from core.database.metrics import MetricsEngine
from core.database.search import InstitutionalSearchEngine, SearchQuery, SearchResult
from core.database.backup import BackupEngine
from core.database.archive import ArchiveEngine

__all__ = [
    "PersistentIntelligenceDatabase",
    "FIOSEventTypes",
    "AsyncDatabaseManager",
    "get_database",
    "close_database",
    "get_database_sync",
    "Base",
    # Exceptions
    "PIDBaseException",
    "DatabaseConnectionError",
    "MigrationError",
    "PersistenceError",
    "RepositoryError",
    "TransactionError",
    "RecordNotFoundError",
    "OptimisticLockError",
    # Repositories
    "MarketDataRepository",
    "DecisionRepository",
    "ExpectationRepository",
    "RegimeRepository",
    "ValidationRepository",
    "PortfolioRepository",
    "ResearchRepository",
    "AlertRepository",
    "AuditRepository",
    "RuntimeRepository",
    "EventStoreRepository",
    "VersionHistoryRepository",
    "ReadModelRepository",
    # Services
    "TransactionManager",
    "VersioningEngine",
    "AuditEngine",
    "DatabaseCacheLayer",
    "MetricsEngine",
    "InstitutionalSearchEngine",
    "SearchQuery",
    "SearchResult",
    "BackupEngine",
    "ArchiveEngine",
]
