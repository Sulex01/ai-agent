"""News intelligence service — categorized macro news with impact scoring."""

from datetime import datetime, timedelta
from typing import List, Optional

from tools.search_tools import web_search
from shared.database.redis_client import cache_get, cache_set

_CATEGORIES = ("Economic", "Central Bank", "Geopolitical", "Market")


def _categorize(title: str) -> str:
    lower = title.lower()
    if any(w in lower for w in ("fed", "ecb", "boe", "boj", "central bank", "rate decision")):
        return "Central Bank"
    if any(w in lower for w in ("war", "sanction", "election", "geopolit")):
        return "Geopolitical"
    if any(w in lower for w in ("cpi", "gdp", "nfp", "inflation", "employment", "pmi")):
        return "Economic"
    return "Market"


def _impact_from_category(category: str) -> str:
    return {"Central Bank": "HIGH", "Economic": "HIGH", "Geopolitical": "MEDIUM"}.get(
        category, "LOW"
    )


def get_news_feed(query: str = "forex economic news today", limit: int = 20) -> List[dict]:
    cache_key = f"news:{query}:{limit}"
    cached = cache_get(cache_key)
    if cached:
        return cached

    results = web_search(query, max_results=limit)
    articles = []

    for r in results:
        category = _categorize(r.get("title", ""))
        articles.append({
            "title": r.get("title", ""),
            "source": r.get("source", "web"),
            "url": r.get("link", ""),
            "category": category,
            "impact_score": _impact_from_category(category),
            "published_at": datetime.utcnow().isoformat(),
            "summary": r.get("snippet", ""),
        })

    cache_set(cache_key, articles, ttl=600)
    return articles


def get_news_by_category(category: str, limit: int = 10) -> List[dict]:
    all_news = get_news_feed(limit=30)
    return [a for a in all_news if a["category"] == category][:limit]
