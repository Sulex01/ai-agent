"""Capital Allocation Engine — determines macro stance and capital deployment."""

from __future__ import annotations

from core.intelligence.decision.models import CapitalAllocation, ConvictionProfile


class CapitalEngine:
    """Determines high-level capital deployment strategy based on conviction."""

    @staticmethod
    def allocate_capital(conviction: ConvictionProfile, conflict_level: str) -> CapitalAllocation:
        score = conviction.conviction_score

        if score >= 85.0 and conflict_level in ["None", "Low"]:
            stance = "Aggressive"
            max_exposure = 100.0
            rationale = "High conviction alignment with low departmental conflict."
            deploy = ["Immediate deployment across primary targets", "Scale into secondary targets"]
            reduce = ["Regime change", "Macro scorecard drops below 70"]
        elif score >= 65.0:
            stance = "Moderate"
            max_exposure = 75.0
            rationale = "Solid conviction but some data ambiguity."
            deploy = ["Scale in on dips", "Focus on highest-quality assets only"]
            reduce = ["Conflict level rises to High", "Expectations misalign"]
        elif score >= 40.0:
            stance = "Defensive"
            max_exposure = 40.0
            rationale = "Low conviction or high conflict requires capital protection."
            deploy = ["Only tactical trades with tight stops"]
            reduce = ["Any bearish data surprise"]
        else:
            stance = "Preserve Capital"
            max_exposure = 15.0
            rationale = "Extreme uncertainty or maximum conflict. Cash is the primary position."
            deploy = ["Do not deploy until clarity emerges"]
            reduce = ["Immediate reduction of all cyclical risk"]

        return CapitalAllocation(
            stance=stance,
            max_exposure_pct=max_exposure,
            rationale=rationale,
            conditions_to_deploy=deploy,
            conditions_to_reduce=reduce,
        )
