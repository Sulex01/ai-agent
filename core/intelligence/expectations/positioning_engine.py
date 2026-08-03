"""Positioning Engine for modeling institutional positioning and squeeze risks."""

from __future__ import annotations

from core.intelligence.expectations.models import PositioningAssessment, SurpriseAnalysis


class PositioningEngine:
    """Models institutional positioning, liquidation risks, and squeeze dynamics."""

    @staticmethod
    def evaluate_positioning(surprise: SurpriseAnalysis) -> PositioningAssessment:
        z = surprise.standardized_surprise_zscore

        if z >= 2.0:
            state = "Short Covering"
            risk = 85.0
            desc = "Extreme upside surprise forces aggressive short covering and position squeeze."
        elif z <= -2.0:
            state = "Long Liquidation"
            risk = 90.0
            desc = "Extreme downside surprise forces liquidation of crowded long positions."
        elif z >= 1.0:
            state = "Crowded Long"
            risk = 60.0
            desc = "Strong data reinforces existing long positioning."
        elif z <= -1.0:
            state = "Crowded Short"
            risk = 65.0
            desc = "Weak data reinforces defensive/short positioning."
        else:
            state = "Balanced"
            risk = 25.0
            desc = "Positioning is well-balanced across institutional participants."

        return PositioningAssessment(
            positioning_state=state,
            positioning_risk_score=round(risk, 1),
            risk_description=desc,
        )
