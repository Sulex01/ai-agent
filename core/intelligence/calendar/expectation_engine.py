"""Event Expectation Engine — models market positioning and consensus context."""

from __future__ import annotations

from core.intelligence.calendar.models import EventExpectation


# Canonical crowding & positioning snapshots (deterministic for Sprint 19)
_EXPECTATION_MAP: dict[str, dict] = {
    "FOMC": {
        "whisper_delta": -0.02,      # Whisper typically slightly more hawkish than consensus
        "positioning_bias": "Short Bonds / Long USD",
        "crowding": "High",
        "priced_in": 75.0,
        "explanation": "Market is pricing 75% of expected hold into bond yields; a surprise cut would cause violent repricing.",
    },
    "CPI": {
        "whisper_delta": +0.1,
        "positioning_bias": "Long USD / Short Gold",
        "crowding": "Moderate",
        "priced_in": 65.0,
        "explanation": "Consensus expects disinflation trend to continue; a beat would reignite hawkish repricing.",
    },
    "NFP": {
        "whisper_delta": +25.0,      # Whisper +25k above consensus
        "positioning_bias": "Long USD",
        "crowding": "High",
        "priced_in": 70.0,
        "explanation": "Labour market optimism crowded; a large miss would trigger rapid USD unwind.",
    },
    "PCE": {
        "whisper_delta": 0.0,
        "positioning_bias": "Neutral",
        "crowding": "Low",
        "priced_in": 50.0,
        "explanation": "PCE is well-telegraphed by CPI and PPI; low surprise risk.",
    },
    "GDP": {
        "whisper_delta": +0.1,
        "positioning_bias": "Long Equities",
        "crowding": "Moderate",
        "priced_in": 60.0,
        "explanation": "Equity market has priced in a soft landing; a GDP miss challenges this consensus.",
    },
    "BOJ_Rate": {
        "whisper_delta": +0.10,
        "positioning_bias": "Short JPY (Carry Trade)",
        "crowding": "Extreme",
        "priced_in": 30.0,
        "explanation": "Massive carry trade exposure; even partial normalisation causes outsized USDJPY moves.",
    },
}

_DEFAULT_EXPECTATION = {
    "whisper_delta": 0.0,
    "positioning_bias": "Neutral",
    "crowding": "Low",
    "priced_in": 40.0,
    "explanation": "Insufficient institutional positioning data for this release.",
}


class EventExpectationEngine:
    """Models market positioning and consensus context before a release."""

    @staticmethod
    def build(indicator: str, consensus_forecast: float | None = None) -> EventExpectation:
        entry = _EXPECTATION_MAP.get(indicator, _DEFAULT_EXPECTATION)

        whisper = (
            round(consensus_forecast + entry["whisper_delta"], 3)
            if consensus_forecast is not None
            else None
        )

        return EventExpectation(
            indicator=indicator,
            consensus_forecast=consensus_forecast,
            whisper_number=whisper,
            positioning_bias=entry["positioning_bias"],
            crowding_level=entry["crowding"],
            priced_in_pct=entry["priced_in"],
            explanation=entry["explanation"],
        )
