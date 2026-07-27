"""Data validation per Data Bible canonical entity rules."""

from typing import Any, Dict, List, Optional


def validate_economic_release(data: Dict[str, Any]) -> Optional[str]:
    required = ["event_name", "country", "currency"]
    for field in required:
        if not data.get(field):
            return f"Missing required field: {field}"
    if data.get("impact") and data["impact"] not in ("LOW", "MEDIUM", "HIGH"):
        return "impact must be LOW, MEDIUM, or HIGH"
    return None


def validate_news_article(data: Dict[str, Any]) -> Optional[str]:
    if not data.get("title"):
        return "Missing required field: title"
    if not data.get("source"):
        return "Missing required field: source"
    return None


def validate_api_payload(entity_type: str, data: Dict[str, Any]) -> List[str]:
    validators = {
        "economic_release": validate_economic_release,
        "news_article": validate_news_article,
    }
    validator = validators.get(entity_type)
    if not validator:
        return []
    error = validator(data)
    return [error] if error else []
