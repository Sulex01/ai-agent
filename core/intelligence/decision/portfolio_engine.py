"""Portfolio Construction Engine — translates recommendations into allocations."""

from __future__ import annotations

from core.intelligence.decision.models import (
    PortfolioConstruction,
    PortfolioAllocation,
    ConvictionProfile,
    ExecutionSignal,
)
from core.intelligence.analysis.result import SignalDirection


class PortfolioEngine:
    """Translates institutional conviction and execution signals into portfolio weights."""

    @staticmethod
    def construct_portfolio(
        bias: SignalDirection,
        conviction: ConvictionProfile,
        execution: ExecutionSignal,
        regime: str,
    ) -> PortfolioConstruction:
        allocations: list[PortfolioAllocation] = []
        is_bullish = bias == SignalDirection.BULLISH

        score = conviction.conviction_score
        
        # Determine risk budget and cash based on conviction
        if score >= 85.0:
            cash = 5.0
            risk = 25.0
            tilt = "Aggressive Cyclical" if is_bullish else "Aggressive Defensive"
        elif score >= 70.0:
            cash = 10.0
            risk = 20.0
            tilt = "Cyclical" if is_bullish else "Defensive"
        elif score >= 50.0:
            cash = 15.0
            risk = 15.0
            tilt = "Balanced"
        elif score >= 30.0:
            cash = 25.0
            risk = 10.0
            tilt = "Defensive"
        else:
            cash = 40.0
            risk = 5.0
            tilt = "Risk-Off"

        # Apply basic allocation rules based on bias and regime
        if is_bullish:
            allocations.append(PortfolioAllocation(asset="Equities", allocation_pct=risk * 1.5, rationale="Risk-on macro environment."))
            allocations.append(PortfolioAllocation(asset="High Yield Credit", allocation_pct=risk * 0.8, rationale="Spread compression expected."))
            if regime in ["Expansion", "Recovery"]:
                allocations.append(PortfolioAllocation(asset="Commodities", allocation_pct=risk * 0.5, rationale="Late cycle inflation hedge."))
        else:
            allocations.append(PortfolioAllocation(asset="Treasuries (Long Duration)", allocation_pct=risk * 1.2, rationale="Flight to quality bid."))
            allocations.append(PortfolioAllocation(asset="Gold", allocation_pct=risk * 0.8, rationale="Safe haven demand."))
            allocations.append(PortfolioAllocation(asset="Defensive Equities", allocation_pct=risk * 0.5, rationale="Lower beta equity exposure."))

        # Normalization (ensure sum(allocations) + cash <= 100)
        # Simplified for Sprint 16
        return PortfolioConstruction(
            positions=allocations,
            cash_pct=cash,
            risk_budget_pct=risk,
            regime_tilt=tilt,
        )
