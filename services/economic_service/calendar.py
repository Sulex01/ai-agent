"""Economic calendar service — structured macro event data."""

from datetime import datetime, timedelta
from typing import List

from shared.database.redis_client import cache_get, cache_set

# Seed data representing typical high-impact forex events
_SEED_EVENTS = [
    {
        "event_name": "Consumer Price Index (CPI) YoY",
        "country": "United States",
        "currency": "USD",
        "category": "Inflation",
        "previous": "3.2%",
        "forecast": "3.1%",
        "actual": None,
        "impact": "HIGH",
        "release_time": (datetime.utcnow() + timedelta(hours=4)).isoformat(),
    },
    {
        "event_name": "Non-Farm Payrolls",
        "country": "United States",
        "currency": "USD",
        "category": "Employment",
        "previous": "175K",
        "forecast": "180K",
        "actual": None,
        "impact": "HIGH",
        "release_time": (datetime.utcnow() + timedelta(days=2)).isoformat(),
    },
    {
        "event_name": "ECB Interest Rate Decision",
        "country": "Eurozone",
        "currency": "EUR",
        "category": "Interest Rates",
        "previous": "4.50%",
        "forecast": "4.25%",
        "actual": None,
        "impact": "HIGH",
        "release_time": (datetime.utcnow() + timedelta(days=5)).isoformat(),
    },
    {
        "event_name": "GDP Growth Rate QoQ",
        "country": "United Kingdom",
        "currency": "GBP",
        "category": "GDP",
        "previous": "0.3%",
        "forecast": "0.2%",
        "actual": None,
        "impact": "MEDIUM",
        "release_time": (datetime.utcnow() + timedelta(days=1)).isoformat(),
    },
    {
        "event_name": "PMI Manufacturing",
        "country": "Germany",
        "currency": "EUR",
        "category": "PMI",
        "previous": "43.2",
        "forecast": "43.8",
        "actual": None,
        "impact": "MEDIUM",
        "release_time": (datetime.utcnow() + timedelta(hours=8)).isoformat(),
    },
    {
        "event_name": "Retail Sales MoM",
        "country": "United States",
        "currency": "USD",
        "category": "Retail Sales",
        "previous": "0.4%",
        "forecast": "0.3%",
        "actual": None,
        "impact": "MEDIUM",
        "release_time": (datetime.utcnow() + timedelta(days=3)).isoformat(),
    },
    {
        "event_name": "Unemployment Rate",
        "country": "United States",
        "currency": "USD",
        "category": "Employment",
        "previous": "3.9%",
        "forecast": "3.8%",
        "actual": None,
        "impact": "HIGH",
        "release_time": (datetime.utcnow() + timedelta(days=7)).isoformat(),
    },
    {
        "event_name": "BOJ Policy Rate",
        "country": "Japan",
        "currency": "JPY",
        "category": "Interest Rates",
        "previous": "0.10%",
        "forecast": "0.10%",
        "actual": None,
        "impact": "HIGH",
        "release_time": (datetime.utcnow() + timedelta(days=10)).isoformat(),
    },
]


def get_calendar_events(
    currency: str = None,
    impact: str = None,
    limit: int = 50,
) -> List[dict]:
    cache_key = f"calendar:{currency}:{impact}:{limit}"
    cached = cache_get(cache_key)
    if cached:
        return cached

    events = _SEED_EVENTS.copy()
    if currency:
        events = [e for e in events if e["currency"].upper() == currency.upper()]
    if impact:
        events = [e for e in events if e["impact"].upper() == impact.upper()]

    result = events[:limit]
    cache_set(cache_key, result, ttl=300)
    return result


def get_today_high_impact() -> List[dict]:
    return [e for e in get_calendar_events(impact="HIGH") if e.get("actual") is None]
