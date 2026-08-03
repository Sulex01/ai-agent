"""Timing Engine — determines optimal execution timing and urgency."""

from __future__ import annotations

from core.intelligence.decision.models import ExecutionSignal


class TimingEngine:
    """Determines when to act based on conviction, regime, and expectation dynamics."""

    @staticmethod
    def determine_timing(
        conviction_score: float,
        conflict_level: str,
        expectation_state: str,
        regime: str,
    ) -> ExecutionSignal:
        # High conviction + fully priced = act now
        if conviction_score >= 80.0 and conflict_level in ["None", "Low"] and expectation_state not in ["Overpriced"]:
            return ExecutionSignal(
                signal="Act Immediately",
                urgency="Immediate",
                reasoning=f"High conviction ({conviction_score:.1f}) with low conflict. Regime is {regime}. Expectation state is {expectation_state}.",
                catalyst_needed=None,
            )
        # Conviction OK but conflict or overpriced
        elif conviction_score >= 60.0 and conflict_level in ["None", "Low", "Moderate"]:
            return ExecutionSignal(
                signal="Scale In",
                urgency="This Week",
                reasoning=f"Good conviction ({conviction_score:.1f}) supports staged entry. Build position gradually over 2-5 sessions.",
                catalyst_needed="Confirm direction after next macro release.",
            )
        # Low conviction or high conflict — wait
        elif conviction_score >= 40.0 and conflict_level in ["High"]:
            return ExecutionSignal(
                signal="Wait",
                urgency="This Month",
                reasoning=f"Conviction is {conviction_score:.1f} but conflict level is {conflict_level}. Wait for department alignment before committing.",
                catalyst_needed="Require resolution of department conflict.",
            )
        # Repricing / capitulation environment
        elif expectation_state in ["Repricing", "Capitulation"]:
            return ExecutionSignal(
                signal="Reduce Exposure",
                urgency="Immediate",
                reasoning="Market is in a repricing/capitulation phase. Reduce risk exposure until new equilibrium forms.",
                catalyst_needed="Stabilization in yield markets and credit spreads.",
            )
        elif conviction_score < 30.0:
            return ExecutionSignal(
                signal="Hold",
                urgency="Conditional",
                reasoning=f"Low conviction ({conviction_score:.1f}). No new positioning recommended. Monitor for cleaner setup.",
                catalyst_needed="Conviction must improve to > 50 before action.",
            )
        else:
            return ExecutionSignal(
                signal="Scale In",
                urgency="This Week",
                reasoning=f"Moderate conviction ({conviction_score:.1f}). Scale into position carefully.",
                catalyst_needed="Monitor key data releases this week.",
            )
