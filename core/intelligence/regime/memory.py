"""Regime Memory Engine for tracking historical macro trajectories."""

from __future__ import annotations

from typing import Any
from core.intelligence.regime.models import RegimeMemory


class RegimeMemoryEngine:
    """Tracks and recalls regime memory, transitions, and historical timeline."""

    @staticmethod
    def process_memory(
        current_regime: str,
        previous_memory: RegimeMemory | None = None,
        key_drivers: list[str] | None = None,
    ) -> RegimeMemory:
        """Processes current regime against memory state deterministically."""
        drivers = key_drivers or ["Monetary Policy", "Consumer Spending", "Labor Market"]

        if previous_memory is None:
            # Baseline initialization
            return RegimeMemory(
                previous_regime=current_regime,
                regime_duration_days=90,
                transition_history=["Recovery -> Expansion"],
                previous_confidence=85.0,
                historical_stability_score=88.0,
                consecutive_days_in_regime=30,
                previous_drivers=["Central Bank Easing", "Fiscal Stimulus"],
                timeline_summary=["2025 Q1: Recovery", f"Current: {current_regime}"],
            )

        # Update existing memory
        is_same = current_regime == previous_memory.previous_regime
        new_consecutive = (previous_memory.consecutive_days_in_regime + 1) if is_same else 1
        new_history = list(previous_memory.transition_history)

        if not is_same:
            new_history.append(f"{previous_memory.previous_regime} -> {current_regime}")

        timeline = list(previous_memory.timeline_summary)
        if f"Current: {current_regime}" not in timeline:
            timeline.append(f"Updated: {current_regime}")

        return RegimeMemory(
            previous_regime=current_regime if is_same else previous_memory.previous_regime,
            regime_duration_days=previous_memory.regime_duration_days + (1 if is_same else 0),
            transition_history=new_history[-5:],  # Keep last 5
            previous_confidence=previous_memory.previous_confidence,
            historical_stability_score=max(50.0, min(100.0, previous_memory.historical_stability_score + (1.0 if is_same else -5.0))),
            consecutive_days_in_regime=new_consecutive,
            previous_drivers=drivers,
            timeline_summary=timeline[-5:],
        )
