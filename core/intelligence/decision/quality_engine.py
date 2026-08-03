"""Decision Quality Engine — evaluates the quality/robustness of the decision."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.decision.models import DecisionGrade


class DecisionQualityEngine:
    """Evaluates how robust the institutional decision is."""

    @staticmethod
    def evaluate_quality(
        decisions: list[DepartmentDecision],
        conflict_level: str,
        historical_support: float = 80.0,
        regime_stability: float = 80.0,
        expectations_alignment: float = 75.0,
    ) -> DecisionGrade:
        if not decisions:
            return DecisionGrade(
                grade="D",
                score=0.0,
                department_agreement_pct=0.0,
                conflict_level="Extreme",
                historical_support_pct=0.0,
                regime_stability_pct=0.0,
                expectations_alignment_pct=0.0,
                rationale="Insufficient data for a quality decision.",
                positioning_guidance="Avoid Positioning",
            )

        # Basic agreement calculation
        biases = [d.market_bias for d in decisions]
        dominant = max(set(biases), key=biases.count)
        agreement = (biases.count(dominant) / len(biases)) * 100.0

        # Quality score out of 100
        conflict_penalty = {"None": 0, "Low": 5, "Moderate": 15, "High": 30, "Extreme": 50}.get(conflict_level, 15)
        
        score = (
            (agreement * 0.4) + 
            (historical_support * 0.25) + 
            (regime_stability * 0.20) + 
            (expectations_alignment * 0.15)
        ) - conflict_penalty

        score = max(0.0, min(100.0, score))

        if score >= 90:
            grade = "A+"
            guidance = "Aggressive Positioning Supported"
        elif score >= 80:
            grade = "A"
            guidance = "Aggressive Positioning Supported"
        elif score >= 70:
            grade = "B+"
            guidance = "Moderate Positioning Supported"
        elif score >= 60:
            grade = "B"
            guidance = "Moderate Positioning Supported"
        elif score >= 50:
            grade = "C+"
            guidance = "Avoid Aggressive Positioning"
        elif score >= 40:
            grade = "C"
            guidance = "Avoid Aggressive Positioning"
        else:
            grade = "D"
            guidance = "Avoid Positioning Completely"

        rationale = (
            f"Department agreement is {agreement:.0f}%. "
            f"Historical support is {historical_support:.0f}%. "
            f"Conflict level is {conflict_level}."
        )

        return DecisionGrade(
            grade=grade,
            score=round(score, 1),
            department_agreement_pct=round(agreement, 1),
            conflict_level=conflict_level,
            historical_support_pct=round(historical_support, 1),
            regime_stability_pct=round(regime_stability, 1),
            expectations_alignment_pct=round(expectations_alignment, 1),
            rationale=rationale,
            positioning_guidance=guidance,
        )
