import json
import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

_redis_client = None
_redis_available: Optional[bool] = None
_memory_cache: dict = {}


def _try_redis():
    global _redis_client, _redis_available
    if _redis_available is False:
        return None
    if _redis_client is not None:
        return _redis_client
    try:
        import redis
        from shared.config.settings import settings

        client = redis.from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=1)
        client.ping()
        _redis_client = client
        _redis_available = True
        return _redis_client
    except Exception as e:
        logger.warning("Redis unavailable, using in-memory cache: %s", e)
        _redis_available = False
        return None


def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    client = _try_redis()
    if client:
        client.setex(key, ttl, json.dumps(value, default=str))
    else:
        _memory_cache[key] = value


def cache_get(key: str) -> Optional[Any]:
    client = _try_redis()
    if client:
        try:
            raw = client.get(key)
            if raw is None:
                return None
            return json.loads(raw)
        except Exception:
            return _memory_cache.get(key)
    return _memory_cache.get(key)
