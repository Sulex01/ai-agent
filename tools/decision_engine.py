"""Scenario assessment — evaluates market context confidence, not trade execution."""

import logging

logger = logging.getLogger(__name__)


class DecisionEngine:
    """Produces scenario assessments and risk context. Does not recommend trade execution."""

    def build_decision(self, signal_data, regime_data, risk_data):
        bias = signal_data.get("bias") or signal_data.get("signal", "NEUTRAL")
        regime = regime_data.get("regime", "NEUTRAL")
        score = float(signal_data.get("score", 0))
        reasons = list(signal_data.get("reasons", []))

        confidence = 50
        is_bull = score > 0
        is_bear = score < 0

        confidence += abs(score) * 5

        if regime in ["TRENDING_BULL", "EUPHORIA", "RISK_ON"]:
            if is_bull:
                confidence += 15
                reasons.append(f"Macro alignment: bullish bias aligns with {regime} regime.")
            elif is_bear:
                confidence -= 25
                reasons.append(f"Macro divergence: bearish bias conflicts with {regime} regime.")
            else:
                confidence += 5

        elif regime in ["TRENDING_BEAR", "PANIC", "RISK_OFF"]:
            if is_bear:
                confidence += 15
                reasons.append(f"Macro alignment: bearish bias aligns with {regime} regime.")
            elif is_bull:
                confidence -= 25
                reasons.append(f"Macro divergence: bullish bias conflicts with {regime} regime.")
            else:
                confidence += 5

        elif regime == "RANGING":
            confidence -= 10
            reasons.append("Ranging market — directional conviction reduced.")

        if isinstance(risk_data, dict):
            risk_level = str(risk_data.get("risk_level", risk_data.get("level", ""))).upper()
            risk_score = risk_data.get("risk_score", risk_data.get("score", 0))

            if risk_level in ["HIGH", "CRITICAL"] or (
                isinstance(risk_score, (int, float)) and risk_score >= 70
            ):
                confidence -= 15
                reasons.append("Elevated systemic risk — reduce conviction on directional views.")
            elif risk_level == "LOW" or (
                isinstance(risk_score, (int, float)) and 0 < risk_score <= 30
            ):
                confidence += 5

        confidence = max(0, min(100, round(float(confidence))))

        if confidence >= 80:
            assessment = "HIGH CONVICTION"
        elif confidence >= 60:
            assessment = "MODERATE CONVICTION"
        else:
            assessment = "LOW CONVICTION"

        logger.info(
            "Scenario assessment -> %s | Conf: %s%% | Regime: %s",
            assessment,
            confidence,
            regime,
        )

        return {
            "assessment": assessment,
            "action": assessment,  # backward compat alias
            "confidence": confidence,
            "bias": bias,
            "signal": bias,
            "regime": regime,
            "risk": risk_data,
            "reasons": reasons,
        }


decision_engine = DecisionEngine()
