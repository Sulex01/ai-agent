"""Redis pub/sub event bus foundation."""

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List

from shared.database.redis_client import _try_redis

logger = logging.getLogger(__name__)

_subscribers: Dict[str, List[Callable]] = {}
_local_events: List[dict] = []


def emit_event(
    event_type: str,
    producer: str,
    payload: dict,
    entity_id: str = None,
    correlation_id: str = None,
) -> dict:
    event = {
        "eventId": str(uuid.uuid4()),
        "eventType": event_type,
        "version": "1.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "producer": producer,
        "entityId": entity_id or str(uuid.uuid4()),
        "correlationId": correlation_id or str(uuid.uuid4()),
        "payload": payload,
        "metadata": {},
    }

    _local_events.append(event)

    for handler in _subscribers.get(event_type, []):
        try:
            handler(event)
        except Exception as e:
            logger.error("Event handler failed for %s: %s", event_type, e)

    client = _try_redis()
    if client:
        try:
            client.publish(f"fios:events:{event_type}", json.dumps(event, default=str))
        except Exception as e:
            logger.warning("Failed to publish event to Redis: %s", e)

    return event


def subscribe(event_type: str, handler: Callable) -> None:
    _subscribers.setdefault(event_type, []).append(handler)


def get_recent_events(limit: int = 50) -> List[dict]:
    return _local_events[-limit:]
