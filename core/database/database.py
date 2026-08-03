"""Asynchronous Database Manager for the Persistent Intelligence Database (PID).

Manages async SQLAlchemy engines, session factories, and lifecycle for both
SQLite (development) and PostgreSQL (production) backends.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool, AsyncAdaptedQueuePool

from core.database.exceptions import DatabaseConnectionError

logger = logging.getLogger(__name__)


class AsyncDatabaseManager:
    """Manages the lifecycle of the async SQLAlchemy engine and session factory.

    Supports:
        - SQLite via aiosqlite (development/testing)
        - PostgreSQL via asyncpg (production)

    Usage:
        db = AsyncDatabaseManager(url="sqlite+aiosqlite:///fios.db")
        await db.initialize()

        async with db.session() as session:
            result = await session.execute(...)

        await db.shutdown()
    """

    def __init__(
        self,
        url: str = "sqlite+aiosqlite:///fios_dev.db",
        echo: bool = False,
        pool_size: int = 10,
        max_overflow: int = 20,
    ) -> None:
        self.url = url
        self.echo = echo
        self.pool_size = pool_size
        self.max_overflow = max_overflow

        self._engine: AsyncEngine | None = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    def _is_sqlite(self) -> bool:
        return "sqlite" in self.url

    async def initialize(self) -> None:
        """Create the async engine and session factory."""
        try:
            if self._is_sqlite():
                # SQLite does not support connection pooling in async mode
                self._engine = create_async_engine(
                    self.url,
                    echo=self.echo,
                    poolclass=NullPool,
                )
            else:
                self._engine = create_async_engine(
                    self.url,
                    echo=self.echo,
                    pool_size=self.pool_size,
                    max_overflow=self.max_overflow,
                    poolclass=AsyncAdaptedQueuePool,
                )

            self._session_factory = async_sessionmaker(
                bind=self._engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
                autocommit=False,
            )
            logger.info(f"Database engine initialized: {self._mask_url(self.url)}")

        except Exception as e:
            raise DatabaseConnectionError(
                f"Failed to initialize database engine for URL: {self._mask_url(self.url)}",
                cause=e,
            ) from e

    async def create_all_tables(self, base_metadata) -> None:
        """Create all tables from SQLAlchemy metadata (for testing/dev)."""
        if not self._engine:
            raise DatabaseConnectionError("Engine not initialized. Call initialize() first.")
        async with self._engine.begin() as conn:
            await conn.run_sync(base_metadata.create_all)

    async def drop_all_tables(self, base_metadata) -> None:
        """Drop all tables (test teardown only)."""
        if not self._engine:
            raise DatabaseConnectionError("Engine not initialized.")
        async with self._engine.begin() as conn:
            await conn.run_sync(base_metadata.drop_all)

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """Provide a transactional session scope.

        Automatically commits on success, rolls back on exception.
        """
        if not self._session_factory:
            raise DatabaseConnectionError("Session factory not initialized. Call initialize() first.")

        async with self._session_factory() as sess:
            try:
                yield sess
                await sess.commit()
            except Exception:
                await sess.rollback()
                raise

    async def health_check(self) -> dict:
        """Run a lightweight connectivity check against the database."""
        if not self._engine:
            return {"status": "offline", "error": "Engine not initialized"}
        try:
            async with self._engine.connect() as conn:
                await conn.execute(
                    __import__("sqlalchemy").text("SELECT 1")
                )
            return {"status": "online", "url": self._mask_url(self.url)}
        except Exception as e:
            return {"status": "offline", "error": str(e)}

    async def shutdown(self) -> None:
        """Dispose of the engine and release all connections."""
        if self._engine:
            await self._engine.dispose()
            self._engine = None
            self._session_factory = None
            logger.info("Database engine shut down.")

    @staticmethod
    def _mask_url(url: str) -> str:
        """Mask password in database URL for safe logging."""
        if "@" in url:
            parts = url.rsplit("@", 1)
            credentials = parts[0].split("//", 1)
            if len(credentials) > 1:
                cred_parts = credentials[1].split(":")
                if len(cred_parts) > 1:
                    cred_parts[-1] = "****"
                    credentials[1] = ":".join(cred_parts)
                return f"{credentials[0]}//{credentials[1]}@{parts[1]}"
        return url

    @property
    def engine(self) -> AsyncEngine:
        if not self._engine:
            raise DatabaseConnectionError("Engine not initialized.")
        return self._engine

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        if not self._session_factory:
            raise DatabaseConnectionError("Session factory not initialized.")
        return self._session_factory
