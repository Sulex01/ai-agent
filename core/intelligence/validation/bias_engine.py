"""Bias Engine — detects systematic mistakes."""

from __future__ import annotations

from core.intelligence.validation.models import BiasMetrics


class BiasEngine:
    """Detects systematic overestimation or underestimation biases."""

    @staticmethod
    def detect_bias(entity_name: str, bullish_ratio: float, bearish_ratio: float, accuracy: float) -> BiasMetrics:
        """
        Identifies structural biases in decision making.
        """
        mistake = None
        
        if accuracy < 50.0:
            if bullish_ratio > 70.0:
                mistake = "Structurally too bullish. Poor performance on upside calls."
            elif bearish_ratio > 70.0:
                mistake = "Structurally too bearish. Poor performance on downside calls."
            else:
                mistake = "Inconsistent directionality with poor edge."
                
        return BiasMetrics(
            entity_name=entity_name,
            bullish_bias_pct=round(bullish_ratio, 1),
            bearish_bias_pct=round(bearish_ratio, 1),
            systematic_mistake=mistake
        )
