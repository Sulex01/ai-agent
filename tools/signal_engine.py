"""Market bias assessment — explains directional context, not trade signals."""

from typing import Dict, List


class SignalEngine:
    """Assesses market bias from quantitative inputs. FIOS does not generate trade signals."""

    def generate_signal(
        self,
        ewma_fast,
        ewma_slow,
        z_score,
        sentiment,
        atr,
    ) -> Dict:
        score = 0
        reasons: List[str] = []

        if ewma_fast > ewma_slow:
            score += 2
            reasons.append("Bullish trend structure observed")
        else:
            score -= 2
            reasons.append("Bearish trend structure observed")

        if z_score < -2:
            score += 2
            reasons.append("Deep oversold conditions — potential mean reversion context")
        elif z_score > 2:
            score -= 2
            reasons.append("Deep overbought conditions — potential mean reversion context")

        if sentiment > 0.3:
            score += 1
            reasons.append("Positive market sentiment")
        elif sentiment < -0.3:
            score -= 1
            reasons.append("Negative market sentiment")

        if atr > 0:
            if atr > 0.05:
                reasons.append("Elevated volatility — event risk may be elevated")
            else:
                reasons.append("Normal volatility range")

        if score >= 3:
            bias = "STRONG BULLISH"
        elif score >= 1:
            bias = "BULLISH"
        elif score <= -3:
            bias = "STRONG BEARISH"
        elif score <= -1:
            bias = "BEARISH"
        else:
            bias = "NEUTRAL"

        return {
            "bias": bias,
            "signal": bias,  # backward compat alias
            "score": score,
            "reasons": reasons,
        }


signal_engine = SignalEngine()
