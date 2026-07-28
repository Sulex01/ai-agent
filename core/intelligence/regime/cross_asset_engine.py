"""Cross-Asset Engine for generating asset-level expectations from macro regimes."""

from __future__ import annotations

from core.intelligence.analysis.result import SignalDirection
from core.intelligence.regime.models import CrossAssetExpectation, MarketRegimeSnapshot


class CrossAssetEngine:
    """Produces asset-level expectations for FX, Rates, Commodities, Equities, and Sectors."""

    @staticmethod
    def generate_expectations(snapshot: MarketRegimeSnapshot) -> list[CrossAssetExpectation]:
        is_expansion = snapshot.economic_regime in ["Expansion", "Late Expansion"]
        is_tightening = snapshot.monetary_regime in ["Aggressive Tightening", "Restrictive"]
        is_risk_on = snapshot.risk_appetite_regime == "Risk On"

        expectations = []

        # FX
        expectations.append(CrossAssetExpectation(
            asset_symbol="USD",
            bias=SignalDirection.BULLISH if is_tightening or not is_risk_on else SignalDirection.BEARISH,
            confidence=85.0,
            reasoning="Monetary tightening and safe-haven flows support USD strength.",
            expected_time_horizon="1-3 Months"
        ))
        expectations.append(CrossAssetExpectation(
            asset_symbol="EURUSD",
            bias=SignalDirection.BEARISH if is_tightening else SignalDirection.BULLISH,
            confidence=80.0,
            reasoning="Rate differentials favor USD over EUR.",
            expected_time_horizon="1-3 Months"
        ))

        # Rates
        expectations.append(CrossAssetExpectation(
            asset_symbol="US2Y",
            bias=SignalDirection.BULLISH if is_tightening else SignalDirection.BEARISH,
            confidence=90.0,
            reasoning="2-Year yield tracks central bank policy stance directly.",
            expected_time_horizon="1-6 Months"
        ))
        expectations.append(CrossAssetExpectation(
            asset_symbol="US10Y",
            bias=SignalDirection.BULLISH if is_expansion and is_tightening else SignalDirection.BEARISH,
            confidence=85.0,
            reasoning="10-Year yield incorporates economic growth expectations and term premium.",
            expected_time_horizon="3-12 Months"
        ))

        # Commodities
        expectations.append(CrossAssetExpectation(
            asset_symbol="Gold",
            bias=SignalDirection.BULLISH if is_tightening or not is_risk_on else SignalDirection.NEUTRAL,
            confidence=88.0,
            reasoning="Gold acts as a safe haven and hedge against policy mistakes and inflation.",
            expected_time_horizon="6-12 Months"
        ))
        expectations.append(CrossAssetExpectation(
            asset_symbol="Copper",
            bias=SignalDirection.BULLISH if is_expansion else SignalDirection.BEARISH,
            confidence=82.0,
            reasoning="Doctor Copper tracks global industrial activity and demand.",
            expected_time_horizon="3-6 Months"
        ))

        # Equities & Sectors
        expectations.append(CrossAssetExpectation(
            asset_symbol="SP500",
            bias=SignalDirection.BULLISH if is_expansion and not is_tightening else SignalDirection.BEARISH,
            confidence=80.0,
            reasoning="Broad equity market valuation compresses under high interest rates and slowdowns.",
            expected_time_horizon="3-6 Months"
        ))
        expectations.append(CrossAssetExpectation(
            asset_symbol="Utilities",
            bias=SignalDirection.BULLISH if not is_risk_on or snapshot.economic_regime == "Slowdown" else SignalDirection.BEARISH,
            confidence=85.0,
            reasoning="Defensive dividend yield sector outperforming during growth slowdowns.",
            expected_time_horizon="3-6 Months"
        ))
        expectations.append(CrossAssetExpectation(
            asset_symbol="Homebuilders",
            bias=SignalDirection.BEARISH if is_tightening else SignalDirection.BULLISH,
            confidence=88.0,
            reasoning="Mortgage rates heavily dictate construction activity and valuation multiples.",
            expected_time_horizon="1-6 Months"
        ))

        return expectations
