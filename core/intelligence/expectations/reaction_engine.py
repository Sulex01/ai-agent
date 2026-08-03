"""Reaction Engine for modeling market reaction dynamics."""

from __future__ import annotations

from core.intelligence.analysis.result import SignalDirection
from core.intelligence.expectations.models import ReactionExpectation, SurpriseAnalysis


class ReactionEngine:
    """Models market reaction strength, speed, persistence, and cross-asset confirmations."""

    @staticmethod
    def model_reaction(surprise: SurpriseAnalysis) -> ReactionExpectation:
        z = surprise.standardized_surprise_zscore

        if z > 0:
            direction = SignalDirection.BULLISH
        elif z < 0:
            direction = SignalDirection.BEARISH
        else:
            direction = SignalDirection.NEUTRAL

        abs_z = abs(z)
        strength = min(100.0, abs_z * 35.0)

        if abs_z >= 2.0:
            speed = "Immediate"
            persistence = "Multi-Day"
            fade_prob = 15.0
            overshoot = "Overshoot"
        elif abs_z >= 1.0:
            speed = "Fast"
            persistence = "Persistent"
            fade_prob = 30.0
            overshoot = "Fair"
        else:
            speed = "Sluggish"
            persistence = "Transient"
            fade_prob = 65.0
            overshoot = "Undershoot"

        confirmations = [
            f"Yield curve repricing: {direction.value}",
            f"FX spot reaction: {direction.value}",
            f"Cross-asset confirmation strength: {strength:.1f}%",
        ]

        return ReactionExpectation(
            expected_direction=direction,
            reaction_strength=round(strength, 1),
            reaction_speed=speed,
            reaction_persistence=persistence,
            fade_probability_pct=round(fade_prob, 1),
            overshoot_undershoot=overshoot,
            cross_asset_confirmation=confirmations,
        )
