"""Recommendation Engine — generates deterministic institutional trade recommendations."""

from __future__ import annotations

from core.intelligence.analysis.result import SignalDirection
from core.intelligence.decision.models import DecisionRecommendation, CrossAssetRecommendation


class RecommendationEngine:
    """Generates institutional-grade actionable trade recommendations."""

    @staticmethod
    def generate_recommendations(
        bias: SignalDirection,
        bias_target: str,
        conviction: float,
        regime: str,
    ) -> tuple[list[DecisionRecommendation], list[CrossAssetRecommendation]]:
        recommendations: list[DecisionRecommendation] = []
        cross_asset: list[CrossAssetRecommendation] = []

        # If neutral or low conviction, just return empty/defensive
        if bias == SignalDirection.NEUTRAL or conviction < 40.0:
            recommendations.append(DecisionRecommendation(
                action="Avoid",
                target="Aggressive Risk Exposure",
                confidence=60.0,
                time_horizon="1-2 Weeks",
                supporting_evidence=["Low conviction or neutral institutional bias."],
                historical_analog="Standard wait-and-see periods before major catalysts.",
                invalidation_conditions=["Clear directional breakout.", "Conviction score > 60."],
            ))
            cross_asset.append(CrossAssetRecommendation(
                asset="Cash", bias=SignalDirection.BULLISH, conviction=70.0, reasoning="Capital preservation."
            ))
            return recommendations, cross_asset

        is_bullish = bias == SignalDirection.BULLISH
        
        target = bias_target if bias_target else "Broad Market"

        # Construct primary recommendation
        action = "Overweight" if is_bullish else "Underweight"
        recommendations.append(DecisionRecommendation(
            action=action,
            target=target,
            confidence=conviction,
            time_horizon="1-3 Months",
            supporting_evidence=[f"Institutional consensus supports {bias.value} view on {target}."],
            historical_analog=f"Similar to past {regime} transitions.",
            invalidation_conditions=["Change in regime classification.", f"Macro scorecard dropping below 50."],
        ))

        # Add cross asset implications based on basic correlations
        # Real logic would use financial ontology, but we hardcode deterministic rules for Sprint 16
        if is_bullish:
            cross_asset.append(CrossAssetRecommendation(asset="Equities", bias=SignalDirection.BULLISH, conviction=conviction*0.9, reasoning="Positive macro environment."))
            cross_asset.append(CrossAssetRecommendation(asset="Credit Spreads", bias=SignalDirection.BEARISH, conviction=conviction*0.8, reasoning="Spread tightening expected."))
            cross_asset.append(CrossAssetRecommendation(asset="Safe Havens", bias=SignalDirection.BEARISH, conviction=conviction*0.7, reasoning="Risk-on sentiment."))
        else:
            cross_asset.append(CrossAssetRecommendation(asset="Equities", bias=SignalDirection.BEARISH, conviction=conviction*0.9, reasoning="Negative macro environment."))
            cross_asset.append(CrossAssetRecommendation(asset="Duration (Bonds)", bias=SignalDirection.BULLISH, conviction=conviction*0.8, reasoning="Flight to safety and duration bid."))
            cross_asset.append(CrossAssetRecommendation(asset="Gold", bias=SignalDirection.BULLISH, conviction=conviction*0.8, reasoning="Safe haven demand."))

        return recommendations, cross_asset
