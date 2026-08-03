"""Volatility Engine — multi-asset volatility regime and stress intelligence."""

from __future__ import annotations

from core.intelligence.cross_asset.models import VolatilityState, VolatilityStateReport


class VolatilityEngine:
    """Evaluates equity (VIX), rates (MOVE), FX, and commodity volatility regimes."""

    def evaluate(self, executive_bias: str, regime: str) -> VolatilityStateReport:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "shock" in regime_lower or "crisis" in regime_lower:
            vix = VolatilityState.EXTREME
            move = VolatilityState.EXTREME
            fx_vol = VolatilityState.HIGH
            comm_vol = VolatilityState.HIGH
            rates_vol = VolatilityState.EXTREME
            overall = VolatilityState.EXTREME
            stress = 92.0
        elif "hawkish" in bias_lower or "restrictive" in regime_lower:
            vix = VolatilityState.MODERATE
            move = VolatilityState.HIGH
            fx_vol = VolatilityState.MODERATE
            comm_vol = VolatilityState.HIGH
            rates_vol = VolatilityState.HIGH
            overall = VolatilityState.HIGH
            stress = 68.0
        elif "expansion" in regime_lower or "bullish" in bias_lower:
            vix = VolatilityState.LOW
            move = VolatilityState.LOW
            fx_vol = VolatilityState.LOW
            comm_vol = VolatilityState.MODERATE
            rates_vol = VolatilityState.LOW
            overall = VolatilityState.LOW
            stress = 22.0
        else:
            vix = VolatilityState.MODERATE
            move = VolatilityState.MODERATE
            fx_vol = VolatilityState.MODERATE
            comm_vol = VolatilityState.MODERATE
            rates_vol = VolatilityState.MODERATE
            overall = VolatilityState.MODERATE
            stress = 45.0

        return VolatilityStateReport(
            vix_state=vix,
            move_state=move,
            fx_vol_state=fx_vol,
            commodity_vol_state=comm_vol,
            rates_vol_state=rates_vol,
            overall_volatility_regime=overall,
            stress_level_pct=stress,
        )
