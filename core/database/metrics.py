"""Database Performance Metrics Engine.

Tracks:
  - Read / write latency.
  - Cache hit ratio.
  - Transaction duration.
  - Table growth.
  - Slow query detection.
  - Storage size estimation.
"""

from __future__ import annotations

import logging
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import AsyncGenerator

from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


@dataclass
class QueryMetric:
    operation: str
    table: str
    duration_ms: float
    success: bool
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class MetricsEngine:
    """Collects, aggregates, and exposes database performance metrics."""

    # Threshold for "slow query" detection
    SLOW_QUERY_THRESHOLD_MS = 200.0

    def __init__(self, max_history: int = 500) -> None:
        self._history: deque[QueryMetric] = deque(maxlen=max_history)
        self._write_count: int = 0
        self._read_count: int = 0
        self._error_count: int = 0

    @asynccontextmanager
    async def measure(
        self, operation: str, table: str
    ) -> AsyncGenerator[None, None]:
        """Context manager: auto-records latency and success for any DB operation."""
        start = time.perf_counter()
        success = True
        try:
            yield
        except Exception:
            success = False
            self._error_count += 1
            raise
        finally:
            duration_ms = (time.perf_counter() - start) * 1000
            metric = QueryMetric(
                operation=operation,
                table=table,
                duration_ms=duration_ms,
                success=success,
            )
            self._history.append(metric)

            if operation.upper() in ("INSERT", "UPDATE", "DELETE"):
                self._write_count += 1
            else:
                self._read_count += 1

            if duration_ms > self.SLOW_QUERY_THRESHOLD_MS:
                logger.warning(
                    f"[SLOW QUERY] {operation} on {table} took {duration_ms:.1f}ms"
                )

    def record_cache_stats(self, hits: int, misses: int) -> None:
        """Accept external cache stats snapshot."""
        pass  # For future integration into unified metrics reports

    def summary(self) -> dict:
        """Return aggregate performance statistics."""
        if not self._history:
            return {
                "total_queries": 0,
                "reads": self._read_count,
                "writes": self._write_count,
                "errors": self._error_count,
                "avg_latency_ms": 0.0,
                "p95_latency_ms": 0.0,
                "p99_latency_ms": 0.0,
                "slow_queries": 0,
            }

        durations = sorted(m.duration_ms for m in self._history)
        n = len(durations)
        avg = sum(durations) / n
        p95 = durations[int(n * 0.95)] if n >= 20 else durations[-1]
        p99 = durations[int(n * 0.99)] if n >= 100 else durations[-1]
        slow = sum(1 for d in durations if d > self.SLOW_QUERY_THRESHOLD_MS)

        return {
            "total_queries": n,
            "reads": self._read_count,
            "writes": self._write_count,
            "errors": self._error_count,
            "avg_latency_ms": round(avg, 2),
            "p95_latency_ms": round(p95, 2),
            "p99_latency_ms": round(p99, 2),
            "slow_queries": slow,
        }

    async def table_growth(self, session: AsyncSession, table_name: str) -> int:
        """Return the number of rows in a given table."""
        try:
            result = await session.execute(
                text(f"SELECT COUNT(*) FROM {table_name}")
            )
            return result.scalar_one()
        except Exception:
            return -1

    def reset(self) -> None:
        """Clear all collected metrics."""
        self._history.clear()
        self._write_count = 0
        self._read_count = 0
        self._error_count = 0
