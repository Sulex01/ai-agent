"""Statistics Engine.

Calculates win rates, average outcome, median outcome, and outcome volatility
based on historical analogs.
"""

from __future__ import annotations

import statistics

from .models import HistoricalAnalog


class StatisticsEngine:
    """Calculates statistical aggregations for historical analogs."""

    def calculate_average_reactions(self, analogs: list[HistoricalAnalog]) -> dict[str, float]:
        """Calculate the average percentage reaction per asset across all analogs."""
        if not analogs:
            return {}
            
        asset_sums: dict[str, float] = {}
        asset_counts: dict[str, int] = {}
        
        for analog in analogs:
            for asset, reaction in analog.event.asset_reactions.items():
                asset_sums[asset] = asset_sums.get(asset, 0.0) + reaction
                asset_counts[asset] = asset_counts.get(asset, 0) + 1
                
        return {
            asset: asset_sums[asset] / asset_counts[asset]
            for asset in asset_sums
        }

    def calculate_win_rates(self, analogs: list[HistoricalAnalog]) -> dict[str, float]:
        """Calculate the win rate (percentage of time the asset had a positive reaction)."""
        if not analogs:
            return {}
            
        asset_positives: dict[str, int] = {}
        asset_counts: dict[str, int] = {}
        
        for analog in analogs:
            for asset, reaction in analog.event.asset_reactions.items():
                if reaction > 0:
                    asset_positives[asset] = asset_positives.get(asset, 0) + 1
                asset_counts[asset] = asset_counts.get(asset, 0) + 1
                
        return {
            asset: asset_positives.get(asset, 0) / asset_counts[asset]
            for asset in asset_counts
        }
