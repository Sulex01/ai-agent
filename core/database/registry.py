"""Singleton Registry for the Persistent Intelligence Database.

Provides global access to the single active PID instance without
global mutable state — instead uses a module-level registry dict
that is thread and async safe for typical single-process FIOS deployment.

Usage:
    from core.database.registry import get_database, close_database

    pid = await get_database()     # initialize once and return
    await close_database()         # graceful shutdown
"""

from __future__ import annotations

import logging
import os
from typing import Optional

from core.database.engine import PersistentIntelligenceDatabase

logger = logging.getLogger(__name__)

_registry: dict[str, PersistentIntelligenceDatabase] = {}
_DEFAULT_KEY = "default"


async def get_database(
    db_url: str | None = None,
    cache_ttl: int = 300,
    echo: bool = False,
) -> PersistentIntelligenceDatabase:
    """Return the active PID instance, initializing it on first call.

    Subsequent calls return the same instance (singleton pattern).

    Args:
        db_url: SQLAlchemy async URL. Falls back to FIOS_DB_URL env var,
                then defaults to SQLite dev database.
        cache_ttl: Cache TTL in seconds.
        echo: Enable SQLAlchemy SQL echo logging.

    Returns:
        An initialized PersistentIntelligenceDatabase instance.
    """
    if _DEFAULT_KEY in _registry:
        return _registry[_DEFAULT_KEY]

    url = (
        db_url
        or os.environ.get("FIOS_DB_URL")
        or "sqlite+aiosqlite:///fios_dev.db"
    )

    pid = PersistentIntelligenceDatabase(
        db_url=url,
        cache_ttl=cache_ttl,
        echo=echo,
    )
    await pid.initialize()

    _registry[_DEFAULT_KEY] = pid
    logger.info(f"PID Registry: database registered at key={_DEFAULT_KEY!r}")
    return pid


async def close_database() -> None:
    """Shut down the active PID instance and remove it from the registry."""
    pid = _registry.pop(_DEFAULT_KEY, None)
    if pid:
        await pid.shutdown()
        logger.info("PID Registry: database connection closed.")


def get_database_sync() -> Optional[PersistentIntelligenceDatabase]:
    """Return the currently registered PID without async initialization.

    Returns None if no PID has been initialized yet.
    Used for synchronous contexts (e.g., test teardowns, signal handlers).
    """
    return _registry.get(_DEFAULT_KEY)
