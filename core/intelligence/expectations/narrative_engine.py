"""Narrative Engine for tracking macro narrative confidence and fragility."""

from __future__ import annotations

from core.intelligence.expectations.models import NarrativeMetrics, NarrativeState, SurpriseAnalysis


class NarrativeEngine:
    """Tracks macro narratives, confidence %, momentum, and fragility."""

    @staticmethod
    def evaluate_narrative(surprise: SurpriseAnalysis) -> NarrativeState:
        z = surprise.standardized_surprise_zscore

        if z >= 1.5:
            dom_name = "Inflation"
            dom_conf = 88.0
            dom_mom = "Increasing"
            dom_frag = "Low"
            conflict = "Moderate"
            shift_risk = 25.0
        elif z <= -1.5:
            dom_name = "Hard Landing"
            dom_conf = 82.0
            dom_mom = "Increasing"
            dom_frag = "Moderate"
            conflict = "High"
            shift_risk = 45.0
        else:
            dom_name = "Soft Landing"
            dom_conf = 85.0
            dom_mom = "Stable"
            dom_frag = "Low"
            conflict = "Low"
            shift_risk = 15.0

        dominant = NarrativeMetrics(
            narrative_name=dom_name,
            confidence_pct=dom_conf,
            momentum=dom_mom,
            fragility=dom_frag,
        )

        supporting = [
            NarrativeMetrics(
                narrative_name="Disinflation" if z < 0 else "Fiscal Expansion",
                confidence_pct=70.0,
                momentum="Stable",
                fragility="Low",
            )
        ]

        weak = [
            NarrativeMetrics(
                narrative_name="Banking Stress",
                confidence_pct=25.0,
                momentum="Weakening",
                fragility="High",
            )
        ]

        return NarrativeState(
            dominant_narrative=dominant,
            supporting_narratives=supporting,
            weak_narratives=weak,
            narrative_momentum=dom_mom,
            narrative_conflict_level=conflict,
            narrative_shift_risk_pct=shift_risk,
        )
