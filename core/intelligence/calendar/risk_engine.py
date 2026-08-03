"""Event Risk Engine — computes multi-dimensional risk for every release."""

from __future__ import annotations

from core.intelligence.calendar.models import EventRisk


# Canonical risk profiles (all dimensions 0–100)
_RISK_PROFILES: dict[str, dict[str, float]] = {
    "FOMC":          {"surprise": 85, "volatility": 95, "positioning": 90, "narrative": 95, "policy": 100},
    "CPI":           {"surprise": 80, "volatility": 92, "positioning": 88, "narrative": 90, "policy": 95},
    "NFP":           {"surprise": 82, "volatility": 90, "positioning": 85, "narrative": 85, "policy": 88},
    "PCE":           {"surprise": 75, "volatility": 85, "positioning": 80, "narrative": 82, "policy": 90},
    "GDP":           {"surprise": 65, "volatility": 78, "positioning": 70, "narrative": 80, "policy": 70},
    "Retail_Sales":  {"surprise": 70, "volatility": 75, "positioning": 65, "narrative": 72, "policy": 60},
    "PPI":           {"surprise": 68, "volatility": 70, "positioning": 62, "narrative": 65, "policy": 70},
    "PMI":           {"surprise": 60, "volatility": 65, "positioning": 58, "narrative": 60, "policy": 55},
    "Housing_Starts":{"surprise": 50, "volatility": 55, "positioning": 45, "narrative": 50, "policy": 40},
    "BOJ_Rate":      {"surprise": 90, "volatility": 92, "positioning": 88, "narrative": 85, "policy": 92},
    "ECB_Rate":      {"surprise": 80, "volatility": 88, "positioning": 82, "narrative": 80, "policy": 85},
    "BOE_Rate":      {"surprise": 78, "volatility": 85, "positioning": 78, "narrative": 78, "policy": 82},
}

_DEFAULT_RISK = {"surprise": 40, "volatility": 40, "positioning": 35, "narrative": 40, "policy": 30}


class EventRiskEngine:
    """Computes multi-dimensional risk for every economic release."""

    @staticmethod
    def assess(indicator: str) -> EventRisk:
        profile = _RISK_PROFILES.get(indicator, _DEFAULT_RISK)

        surprise   = profile["surprise"]
        volatility = profile["volatility"]
        positioning = profile["positioning"]
        narrative  = profile["narrative"]
        policy     = profile["policy"]

        # Weighted aggregate
        overall = round(
            surprise * 0.20 +
            volatility * 0.30 +
            positioning * 0.15 +
            narrative * 0.20 +
            policy * 0.15,
            1
        )

        # Dominant risk
        scores = {
            "Policy Risk": policy,
            "Volatility Risk": volatility,
            "Narrative Risk": narrative,
            "Surprise Risk": surprise,
            "Positioning Risk": positioning,
        }
        dominant = max(scores, key=scores.get)

        explanation = (
            f"{indicator} carries overall risk {overall}/100. "
            f"Dominant risk dimension: {dominant} ({scores[dominant]}/100)."
        )

        return EventRisk(
            indicator=indicator,
            surprise_risk=surprise,
            volatility_risk=volatility,
            positioning_risk=positioning,
            narrative_risk=narrative,
            policy_risk=policy,
            overall_risk=overall,
            dominant_risk=dominant,
            explanation=explanation,
        )
