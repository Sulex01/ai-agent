"""Conflict Resolution Engine — deterministic institutional weight-based arbitration."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.decision.models import ConflictResolution

# Institutional weight table — Fed has highest authority
DEPARTMENT_WEIGHTS: dict[str, float] = {
    "macro_central_bank": 1.00,
    "macro_inflation": 0.95,
    "macro_employment": 0.90,
    "macro_gdp": 0.85,
    "macro_pmi": 0.75,
    "macro_housing": 0.70,
    "macro_retail_sales": 0.70,
}
DEFAULT_WEIGHT = 0.65


class ConflictResolutionEngine:
    """Resolves cross-department disagreements using institutional weight rankings.

    Never averages. Weights by institutional authority exactly as committees operate.
    """

    def resolve(self, decisions: list[DepartmentDecision]) -> ConflictResolution:
        if not decisions:
            return ConflictResolution(
                resolved_bias=SignalDirection.NEUTRAL,
                weighted_confidence=50.0,
                conflict_level="None",
                conflict_count=0,
                resolution_method="Insufficient Data",
                dissenting_departments=[],
                explanation="No department decisions available.",
            )

        # Compute weighted votes
        bias_weights: dict[SignalDirection, float] = {
            SignalDirection.BULLISH: 0.0,
            SignalDirection.BEARISH: 0.0,
            SignalDirection.NEUTRAL: 0.0,
            SignalDirection.MIXED: 0.0,
        }
        total_weight = 0.0

        for d in decisions:
            w = DEPARTMENT_WEIGHTS.get(d.department_id, DEFAULT_WEIGHT)
            effective_w = w * (d.confidence / 100.0)
            bias_weights[d.market_bias] = bias_weights.get(d.market_bias, 0.0) + effective_w
            total_weight += effective_w

        # Determine winning bias
        resolved_bias = max(bias_weights, key=bias_weights.get)

        # Weighted confidence
        winning_weight = bias_weights[resolved_bias]
        weighted_conf = (winning_weight / total_weight * 100.0) if total_weight > 0 else 50.0

        # Identify dissenters
        dissenters = [
            d.department_id for d in decisions
            if d.market_bias != resolved_bias and d.market_bias != SignalDirection.NEUTRAL
        ]
        conflict_count = len(dissenters)

        if conflict_count == 0:
            level = "None"
        elif conflict_count == 1:
            level = "Low"
        elif conflict_count == 2:
            level = "Moderate"
        elif conflict_count <= 3:
            level = "High"
        else:
            level = "Extreme"

        explanation = (
            f"Resolved to {resolved_bias.value} with weighted confidence {weighted_conf:.1f}% "
            f"across {len(decisions)} departments. {conflict_count} dissenting department(s). "
            f"Conflict level: {level}. Resolution via institutional authority weighting "
            f"(Fed=1.0, Inflation=0.95, Employment=0.90, GDP=0.85)."
        )

        return ConflictResolution(
            resolved_bias=resolved_bias,
            weighted_confidence=round(weighted_conf, 1),
            conflict_level=level,
            conflict_count=conflict_count,
            resolution_method="Institutional Authority Weighting",
            dissenting_departments=dissenters,
            explanation=explanation,
        )
