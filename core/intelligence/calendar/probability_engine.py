"""Release Probability Engine — calculates outcome probabilities pre-release."""

from __future__ import annotations

from core.intelligence.calendar.models import ReleaseProbability


# Canonical probability profiles by indicator (deterministic heuristics)
_PROBABILITY_MAP: dict[str, dict[str, float]] = {
    "FOMC":         {"beat": 15, "inline": 65, "miss": 20, "exp_change": 40, "revision": 5,  "vol_exp": 85, "narrative": 55},
    "CPI":          {"beat": 30, "inline": 45, "miss": 25, "exp_change": 55, "revision": 15, "vol_exp": 80, "narrative": 60},
    "NFP":          {"beat": 35, "inline": 40, "miss": 25, "exp_change": 50, "revision": 40, "vol_exp": 78, "narrative": 55},
    "PCE":          {"beat": 25, "inline": 55, "miss": 20, "exp_change": 35, "revision": 10, "vol_exp": 65, "narrative": 40},
    "GDP":          {"beat": 25, "inline": 50, "miss": 25, "exp_change": 40, "revision": 50, "vol_exp": 70, "narrative": 50},
    "Retail_Sales": {"beat": 30, "inline": 45, "miss": 25, "exp_change": 40, "revision": 20, "vol_exp": 65, "narrative": 45},
    "PMI":          {"beat": 35, "inline": 40, "miss": 25, "exp_change": 30, "revision": 5,  "vol_exp": 55, "narrative": 35},
    "Housing_Starts":{"beat": 30, "inline": 45, "miss": 25, "exp_change": 25, "revision": 15, "vol_exp": 45, "narrative": 25},
    "BOJ_Rate":     {"beat": 20, "inline": 55, "miss": 25, "exp_change": 60, "revision": 5,  "vol_exp": 90, "narrative": 70},
}

_DEFAULT_PROBS = {"beat": 30, "inline": 45, "miss": 25, "exp_change": 30, "revision": 10, "vol_exp": 40, "narrative": 30}


class ReleaseProbabilityEngine:
    """Calculates probabilistic outcomes for upcoming economic releases."""

    @staticmethod
    def assess(indicator: str) -> ReleaseProbability:
        p = _PROBABILITY_MAP.get(indicator, _DEFAULT_PROBS)

        explanation = (
            f"{indicator}: {p['beat']}% beat / {p['inline']}% inline / {p['miss']}% miss. "
            f"Revision probability: {p['revision']}%. "
            f"Volatility expansion probability: {p['vol_exp']}%. "
            f"Narrative change probability: {p['narrative']}%."
        )

        return ReleaseProbability(
            indicator=indicator,
            prob_beat_pct=float(p["beat"]),
            prob_inline_pct=float(p["inline"]),
            prob_miss_pct=float(p["miss"]),
            prob_expectations_change_pct=float(p["exp_change"]),
            prob_revision_pct=float(p["revision"]),
            prob_volatility_expansion_pct=float(p["vol_exp"]),
            prob_narrative_change_pct=float(p["narrative"]),
            explanation=explanation,
        )
