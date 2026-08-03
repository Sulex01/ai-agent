"""Event Impact Engine — expected market exposure and volatility per release."""

from __future__ import annotations

from core.intelligence.calendar.models import EventImpact


_IMPACT_MAP: dict[str, dict] = {
    "FOMC": {
        "assets": ["USD", "US2Y", "US10Y", "Gold", "Equities", "USDJPY", "EURUSD"],
        "vol_label": "Very High",
        "vol_score": 95.0,
        "narrative": "Can single-handedly shift the entire macro narrative from hawkish to dovish.",
        "policy": "Directly determines the next rate decision and forward guidance trajectory.",
    },
    "CPI": {
        "assets": ["USD", "US2Y", "Gold", "Nasdaq", "Bonds"],
        "vol_label": "Very High",
        "vol_score": 90.0,
        "narrative": "Hot CPI accelerates hawkish narrative; cool CPI opens door to cuts.",
        "policy": "Primary trigger for Fed pivot decisions.",
    },
    "NFP": {
        "assets": ["USD", "US2Y", "S&P500", "Gold"],
        "vol_label": "Very High",
        "vol_score": 88.0,
        "narrative": "Defines labour market health; strong NFP reduces probability of cuts.",
        "policy": "Fed's dual mandate means NFP directly affects rate path expectations.",
    },
    "PCE": {
        "assets": ["USD", "US10Y", "Gold"],
        "vol_label": "High",
        "vol_score": 82.0,
        "narrative": "Fed's preferred inflation gauge; can move rate path pricing meaningfully.",
        "policy": "Most directly tied to FOMC decision inputs.",
    },
    "GDP": {
        "assets": ["USD", "Equities", "Bonds"],
        "vol_label": "High",
        "vol_score": 75.0,
        "narrative": "Confirms or challenges growth regime; recession fears if miss.",
        "policy": "Below-trend GDP can accelerate rate cut expectations.",
    },
    "Retail_Sales": {
        "assets": ["USD", "Equities", "Consumer ETFs"],
        "vol_label": "High",
        "vol_score": 72.0,
        "narrative": "Consumer spending drives growth; a miss questions recession landing.",
        "policy": "Influences growth leg of Fed dual mandate.",
    },
    "PMI": {
        "assets": ["USD", "Equities"],
        "vol_label": "Medium",
        "vol_score": 60.0,
        "narrative": "Contraction below 50 triggers recession fears.",
        "policy": "Soft PMI adds to rate cut probability.",
    },
    "Housing_Starts": {
        "assets": ["Homebuilders ETF", "USD"],
        "vol_label": "Medium",
        "vol_score": 50.0,
        "narrative": "Housing slowdown confirms rate-sensitive sector weakness.",
        "policy": "Limited direct policy impact; confirms mortgage rate transmission.",
    },
    "BOJ_Rate": {
        "assets": ["USDJPY", "JPY", "Nikkei", "Gold", "US Treasuries"],
        "vol_label": "Very High",
        "vol_score": 92.0,
        "narrative": "BOJ policy shifts unwind the global carry trade with massive ripple effects.",
        "policy": "BOJ normalisation is the most disruptive central bank event in 2024–26.",
    },
}

_DEFAULT_IMPACT = {
    "assets": ["USD"],
    "vol_label": "Low",
    "vol_score": 30.0,
    "narrative": "Limited narrative impact.",
    "policy": "Minimal policy implications.",
}


class EventImpactEngine:
    """Assesses expected market exposure and volatility for a release."""

    @staticmethod
    def assess(indicator: str) -> EventImpact:
        entry = _IMPACT_MAP.get(indicator, _DEFAULT_IMPACT)
        return EventImpact(
            indicator=indicator,
            high_exposure_assets=entry["assets"],
            expected_volatility_label=entry["vol_label"],
            expected_vol_score=entry["vol_score"],
            narrative_sensitivity=entry["narrative"],
            policy_sensitivity=entry["policy"],
        )
