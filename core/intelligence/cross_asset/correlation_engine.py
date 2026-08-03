"""Correlation Engine — tracks cross-asset relationships and correlation regimes."""

from __future__ import annotations

from core.intelligence.cross_asset.models import (
    CorrelationMatrix,
    CorrelationPair,
    CorrelationState,
)


class CorrelationEngine:
    """Evaluates cross-asset correlations, broken relationships, and regime shifts."""

    def evaluate(self, regime: str, volatility_regime: str = "Moderate") -> CorrelationMatrix:
        pairs: list[CorrelationPair] = []
        broken: list[str] = []
        regime_shift = False

        if "Inflation" in regime or volatility_regime in ["High", "Extreme"]:
            # USD vs Gold
            pairs.append(
                CorrelationPair(
                    pair_name="USD_vs_Gold",
                    asset_a="USD",
                    asset_b="Gold",
                    correlation_coefficient=-0.35,  # Weaker inverse than normal
                    state=CorrelationState.REGIME_SHIFT,
                    historical_baseline=-0.75,
                    is_anomaly=True,
                )
            )
            broken.append("USD_vs_Gold")
            regime_shift = True

            # SP500 vs VIX
            pairs.append(
                CorrelationPair(
                    pair_name="SP500_vs_VIX",
                    asset_a="S&P 500",
                    asset_b="VIX",
                    correlation_coefficient=-0.82,
                    state=CorrelationState.NEGATIVE,
                    historical_baseline=-0.80,
                    is_anomaly=False,
                )
            )

            # Yields vs Growth Stocks
            pairs.append(
                CorrelationPair(
                    pair_name="Yields_vs_Growth",
                    asset_a="US10Y",
                    asset_b="NASDAQ",
                    correlation_coefficient=-0.65,
                    state=CorrelationState.NEGATIVE,
                    historical_baseline=-0.50,
                    is_anomaly=False,
                )
            )
        else:
            # Normal / Moderate correlation matrix
            pairs.append(
                CorrelationPair(
                    pair_name="USD_vs_Gold",
                    asset_a="USD",
                    asset_b="Gold",
                    correlation_coefficient=-0.72,
                    state=CorrelationState.NEGATIVE,
                    historical_baseline=-0.75,
                    is_anomaly=False,
                )
            )
            pairs.append(
                CorrelationPair(
                    pair_name="SP500_vs_VIX",
                    asset_a="S&P 500",
                    asset_b="VIX",
                    correlation_coefficient=-0.80,
                    state=CorrelationState.NEGATIVE,
                    historical_baseline=-0.80,
                    is_anomaly=False,
                )
            )
            pairs.append(
                CorrelationPair(
                    pair_name="Oil_vs_CAD",
                    asset_a="WTI_Oil",
                    asset_b="CAD",
                    correlation_coefficient=0.68,
                    state=CorrelationState.POSITIVE,
                    historical_baseline=0.70,
                    is_anomaly=False,
                )
            )

        # Additional standard pairs
        pairs.append(
            CorrelationPair(
                pair_name="Copper_vs_GlobalGrowth",
                asset_a="Copper",
                asset_b="Global_PMI",
                correlation_coefficient=0.78,
                state=CorrelationState.POSITIVE,
                historical_baseline=0.80,
                is_anomaly=False,
            )
        )

        return CorrelationMatrix(
            pairs=pairs,
            regime_shift_detected=regime_shift,
            broken_correlations=broken,
        )
