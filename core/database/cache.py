"""Database Cache Layer — Redis-ready with in-memory fallback.

Provides:
  - In-memory TTL cache (default/dev).
  - Redis interface (production — connect by setting REDIS_URL env var).
  - Write-through and read-through strategies.
  - Cache invalidation by key or pattern.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from typing import Any

logger = logging.getLogger(__name__)


class InMemoryCache:
    """Simple TTL in-memory cache for development and testing."""

    def __init__(self) -> None:
        self._store: dict[str, tuple[Any, float]] = {}

    async def get(self, key: str) -> Any | None:
        entry = self._store.get(key)
        if entry is None:
            return None
        value, expires_at = entry
        if time.monotonic() > expires_at:
            del self._store[key]
            return None
        return value

    async def set(self, key: str, value: Any, ttl: int = 300) -> None:
        self._store[key] = (value, time.monotonic() + ttl)

    async def delete(self, key: str) -> None:
        self._store.pop(key, None)

    async def clear(self) -> None:
        self._store.clear()

    async def keys(self, pattern: str = "*") -> list[str]:
        all_keys = list(self._store.keys())
        if pattern == "*":
            return all_keys
        return [k for k in all_keys if pattern.replace("*", "") in k]


class DatabaseCacheLayer:
    """Unified cache interface with in-memory fallback.

    In production, set REDIS_URL environment variable to use Redis.
    Falls back to InMemoryCache when Redis is unavailable.
    """

    def __init__(self, ttl_seconds: int = 300) -> None:
        self.default_ttl = ttl_seconds
        self._backend: InMemoryCache = InMemoryCache()
        self._redis = None
        self._hits = 0
        self._misses = 0

    async def initialize(self) -> None:
        """Optionally connect to Redis if REDIS_URL is configured."""
        redis_url = os.environ.get("REDIS_URL")
        if redis_url:
            try:
                import redis.asyncio as aioredis
                self._redis = aioredis.from_url(redis_url, decode_responses=True)
                await self._redis.ping()
                logger.info("DatabaseCacheLayer: Connected to Redis.")
            except Exception as e:
                logger.warning(f"Redis unavailable ({e}), falling back to in-memory cache.")
                self._redis = None

    async def get(self, key: str) -> Any | None:
        """Read-through: check cache, return None on miss."""
        try:
            if self._redis:
                raw = await self._redis.get(key)
                if raw is not None:
                    self._hits += 1
                    return json.loads(raw)
            else:
                val = await self._backend.get(key)
                if val is not None:
                    self._hits += 1
                    return val
        except Exception:
            pass
        self._misses += 1
        return None

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Write-through: update cache immediately."""
        ttl = ttl or self.default_ttl
        try:
            if self._redis:
                await self._redis.setex(key, ttl, json.dumps(value, default=str))
            else:
                await self._backend.set(key, value, ttl)
        except Exception as e:
            logger.warning(f"Cache write failed for key={key!r}: {e}")

    async def delete(self, key: str) -> None:
        """Invalidate a specific key."""
        try:
            if self._redis:
                await self._redis.delete(key)
            else:
                await self._backend.delete(key)
        except Exception:
            pass

    async def invalidate_pattern(self, pattern: str) -> int:
        """Delete all keys matching a prefix pattern. Returns number deleted."""
        deleted = 0
        try:
            if self._redis:
                keys = await self._redis.keys(f"{pattern}*")
                if keys:
                    deleted = await self._redis.delete(*keys)
            else:
                keys = await self._backend.keys(pattern)
                for k in keys:
                    await self._backend.delete(k)
                deleted = len(keys)
        except Exception:
            pass
        return deleted

    @property
    def hit_ratio(self) -> float:
        total = self._hits + self._misses
        return self._hits / total if total > 0 else 0.0

    def stats(self) -> dict:
        return {
            "hits": self._hits,
            "misses": self._misses,
            "hit_ratio": round(self.hit_ratio, 4),
            "backend": "redis" if self._redis else "in_memory",
        }
