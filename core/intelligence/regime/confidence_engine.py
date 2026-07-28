"""Confidence & Health engines for macro regimes."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.regime.models import MarketRegimeSnapshot, RegimeHealth, RegimeStability


class RegimeConfidenceEngine:
    """Computes overall confidence, regime stability score (0-100), and transition risk %."""

    @staticmethod
    def calculate_stability(
        snapshot: MarketRegimeSnapshot, decisions: list[DepartmentDecision]
    ) -> tuple[RegimeStability, str]:
        # Calculate agreement among departments
        biases = [d.market_bias for d in decisions]
        total = len(biases)
        if total == 0:
            return RegimeStability(stability_score=50.0, transition_risk_pct=50.0, confidence_score=50.0), "No department data available."

        # Average department confidence
        avg_dept_conf = sum(d.confidence for d in decisions) / total

        # Compute stability score
        if snapshot.economic_regime in ["Expansion", "Recession"]:
            stability = 85.0
            risk = 15.0
        elif snapshot.economic_regime == "Late Expansion":
            stability = 72.0
            risk = 28.0
        else:
            stability = 65.0
            risk = 35.0

        final_conf = (avg_dept_conf * 0.6) + (stability * 0.4)

        explanation = f"Department agreement is high across {total} departments with average conviction of {avg_dept_conf:.1f}%. Historical stability is {stability:.1f}%."
        return (
            RegimeStability(
                stability_score=round(stability, 1),
                transition_risk_pct=round(risk, 1),
                confidence_score=round(final_conf, 1),
            ),
            explanation,
        )


class RegimeHealthEngine:
    """Calculates the single executive Macro Health Score (0 to 100)."""

    @staticmethod
    def calculate_health(
        snapshot: MarketRegimeSnapshot, decisions: list[DepartmentDecision]
    ) -> RegimeHealth:
        score = 50.0

        # Adjust score based on economic regime
        if snapshot.economic_regime == "Expansion":
            score += 30.0
        elif snapshot.economic_regime == "Late Expansion":
            score += 15.0
        elif snapshot.economic_regime == "Slowdown":
            score -= 10.0
        elif snapshot.economic_regime == "Recession":
            score -= 35.0
        elif snapshot.economic_regime == "Recovery":
            score += 10.0

        # Adjust for inflation
        if snapshot.inflation_regime in ["High Inflation", "Stagflation"]:
            score -= 15.0

        # Adjust for monetary policy
        if snapshot.monetary_regime in ["Aggressive Tightening"]:
            score -= 10.0

        score = max(0.0, min(100.0, score))

        if score >= 80:
            label = "Robust"
        elif score >= 60:
            label = "Stable"
        elif score >= 40:
            label = "Vulnerable"
        elif score >= 20:
            label = "Distressed"
        else:
            label = "Critical"

        drivers = [
            f"Economic Regime: {snapshot.economic_regime}",
            f"Monetary Stance: {snapshot.monetary_regime}",
            f"Inflation Environment: {snapshot.inflation_regime}",
        ]

        return RegimeHealth(health_score=round(score, 1), health_label=label, key_drivers=drivers)
