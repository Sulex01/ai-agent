"""Trade Lifecycle Engine — maps out the full trade lifecycle."""

from __future__ import annotations

from core.intelligence.decision.models import TradeLifecycle, DecisionRecommendation
from core.intelligence.analysis.result import SignalDirection


class LifecycleEngine:
    """Generates a full trade lifecycle based on recommendations."""

    @staticmethod
    def generate_lifecycle(
        recommendation: DecisionRecommendation,
        conviction_score: float,
        bias: SignalDirection
    ) -> TradeLifecycle:
        
        is_bullish = bias == SignalDirection.BULLISH

        if conviction_score >= 80:
            scaling = "Immediate full position entry at market."
            stop = "Wide stop; institutional conviction allows for volatility."
            profit = "Scale out 50% at target, trail remaining."
        elif conviction_score >= 60:
            scaling = "Scale in 3 tranches over 1 week."
            stop = "Standard technical invalidation level."
            profit = "Take full profit at target."
        else:
            scaling = "Wait for pullback/confirmation before entry."
            stop = "Tight trailing stop to protect capital."
            profit = "Take early profits on initial momentum."

        return TradeLifecycle(
            trade=f"{recommendation.action} {recommendation.target}",
            entry_conditions=["Current pricing aligns with macro bias", "Clear technical setup"],
            scaling_plan=scaling,
            stop_loss=stop,
            profit_taking=profit,
            invalidation_conditions=recommendation.invalidation_conditions,
            reassessment_triggers=["Next major central bank meeting", "Key tier-1 data release diverging from consensus"],
            exit_conditions=["Regime change", "Conviction drops below 40"]
        )
