"""Market data service wrapper."""

from tools.market_data import get_market_snapshot, compute_market_regime


def get_forex_strength() -> dict:
    snapshot = get_market_snapshot()
    forex = snapshot.get("forex", {})
    strength = {}
    for pair, data in forex.items():
        if data and isinstance(data, dict):
            change = data.get("change_percent", 0) or 0
            base = pair[:3] if len(pair) >= 6 else pair
            strength[base] = strength.get(base, 0) + float(change)
    return {"currency_strength": strength, "timestamp": snapshot.get("timestamp")}


def get_dashboard_market_summary() -> dict:
    snapshot = get_market_snapshot()
    regime = compute_market_regime(snapshot)
    return {
        "regime": regime,
        "forex": snapshot.get("forex", {}),
        "indices": snapshot.get("indices", {}),
        "commodities": snapshot.get("commodities", {}),
        "volatility": snapshot.get("volatility", {}),
        "timestamp": snapshot.get("timestamp"),
    }
