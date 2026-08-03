"""TransactionManager — Async Unit of Work with nested transactions and retries.

Provides:
  - Context manager for atomic DB operations.
  - Nested savepoint (SAVEPOINT) support.
  - Automatic rollback on exception.
  - Configurable retry with exponential backoff on serialization failures.
"""

from __future__ import annotations

import asyncio
import logging
import random
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Callable, TypeVar, Awaitable

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.exceptions import TransactionError

logger = logging.getLogger(__name__)

T = TypeVar("T")


class TransactionManager:
    """Manages async SQLAlchemy transactions with nested savepoint support.

    Usage:
        txn = TransactionManager(session)

        async with txn.transaction():
            repo.create(...)

        # With retry
        async with txn.retryable_transaction(max_retries=3):
            repo.update(...)
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self._depth: int = 0

    @asynccontextmanager
    async def transaction(self) -> AsyncGenerator[AsyncSession, None]:
        """Outer transaction or nested savepoint."""
        self._depth += 1
        if self._depth == 1:
            # Root transaction
            try:
                yield self.session
                await self.session.commit()
            except Exception as exc:
                logger.warning(f"Transaction failed, rolling back: {exc}")
                await self.session.rollback()
                raise TransactionError("Transaction rolled back", cause=exc) from exc
            finally:
                self._depth -= 1
        else:
            # Nested transaction via savepoint
            async with self.session.begin_nested() as savepoint:
                try:
                    yield self.session
                    await savepoint.commit()
                except Exception as exc:
                    logger.warning(f"Savepoint failed, rolling back to savepoint: {exc}")
                    await savepoint.rollback()
                    raise TransactionError("Nested transaction rolled back", cause=exc) from exc
                finally:
                    self._depth -= 1

    @asynccontextmanager
    async def retryable_transaction(
        self,
        max_retries: int = 3,
        base_delay: float = 0.1,
        jitter: float = 0.05,
    ) -> AsyncGenerator[AsyncSession, None]:
        """Transaction that automatically retries on serialization/deadlock errors."""
        serialization_errors = ("SerializationFailure", "DeadlockDetected", "40001", "40P01")
        attempt = 0

        while True:
            attempt += 1
            try:
                async with self.transaction() as sess:
                    yield sess
                return  # success — exit
            except TransactionError as exc:
                err_str = str(exc)
                is_retryable = any(e in err_str for e in serialization_errors)

                if is_retryable and attempt <= max_retries:
                    delay = base_delay * (2 ** (attempt - 1)) + random.uniform(0, jitter)
                    logger.info(
                        f"Retryable transaction error on attempt {attempt}/{max_retries}. "
                        f"Retrying in {delay:.3f}s…"
                    )
                    await asyncio.sleep(delay)
                else:
                    raise

    async def atomic(self, coro: Callable[[], Awaitable[T]]) -> T:
        """Run an async callable atomically inside a transaction.

        Example:
            result = await txn.atomic(lambda: repo.create(foo="bar"))
        """
        async with self.transaction():
            return await coro()
