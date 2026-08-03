"""Cross-Asset Score Engine — computes aggregate institutional health and risk scores."""

from __future__ import annotations

from core.intelligence.cross_asset.models import CrossAssetScore


class CrossAssetScoreEngine:
    """Calculates 0-100 composite cross-asset scores and institutional grades."""

    def evaluate(
        self,
        liquidity_score: float,
        capital_flow_strength: float,
        volatility_stress: float,
        regime_shift_detected: bool,
    ) -> CrossAssetScore:

        health = max(0.0, min(100.0, (liquidity_score + (100.0 - volatility_stress)) / 2.0))
        risk = max(0.0, min(100.0, volatility_stress))
        transmission_str = max(0.0, min(100.0, capital_flow_strength))
        correlation_stab = 40.0 if regime_shift_detected else 85.0

        # Composite weighting
        composite = round(
            health * 0.30 +
            liquidity_score * 0.25 +
            capital_flow_strength * 0.20 +
            (100.0 - risk) * 0.15 +
            correlation_stab * 0.10,
            1,
        )

        if composite >= 85.0:
            grade = "A+ (Optimal Institutional Health)"
        elif composite >= 75.0:
            grade = "A (Strong Market Structure)"
        elif composite >= 65.0:
            grade = "B (Stable Conditions)"
        elif composite >= 50.0:
            grade = "C (Moderate Strain)"
        else:
            grade = "D (Severe Liquidity / Volatility Stress)"

        return CrossAssetScore(
            composite_score=composite,
            market_health_score=round(health, 1),
            liquidity_score=round(liquidity_score, 1),
            capital_flow_score=round(capital_flow_strength, 1),
            risk_score=round(risk, 1),
            transmission_strength=round(transmission_str, 1),
            correlation_stability=round(correlation_stab, 1),
            grade=grade,
        )
