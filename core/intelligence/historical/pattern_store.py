"""Historical Knowledge Store.

Abstract interfaces for retrieving historical events and institutional memory.
"""

from __future__ import annotations

import abc
from datetime import datetime, timezone

from .models import (
    HistoricalEvent,
    HistoricalLesson,
    InstitutionalPlaybook,
    MacroEnvironment,
)


class BaseHistoricalKnowledgeStore(abc.ABC):
    """Abstract store for historical macroeconomic events."""

    @abc.abstractmethod
    async def fetch_all_events(self) -> list[HistoricalEvent]:
        """Fetch the entire corpus of historical events."""

    @abc.abstractmethod
    async def fetch_events_by_date_range(self, start: datetime, end: datetime) -> list[HistoricalEvent]:
        """Fetch events within a specific date range."""


class MockHistoricalKnowledgeStore(BaseHistoricalKnowledgeStore):
    """A deterministic in-memory store for testing and framework development."""

    def __init__(self) -> None:
        self._events = [
            HistoricalEvent(
                event_id="CPI_JUNE_2022",
                date=datetime(2022, 6, 10, tzinfo=timezone.utc),
                name="June 2022 Inflation Peak",
                environment=MacroEnvironment(
                    inflation_trend="ACCELERATING",
                    employment_trend="STRONG",
                    gdp_growth="SLOWING",
                    policy_stance="HAWKISH",
                    market_regime="BEAR_MARKET",
                    risk_sentiment="RISK_OFF",
                    yield_structure="BEAR_FLATTENING",
                    dollar_strength="STRONG",
                ),
                lesson=HistoricalLesson(
                    what_happened="CPI printed at 9.1%, forcing aggressive Fed rate hikes.",
                    why_it_happened="Supply chain shocks combined with robust consumer demand.",
                    key_takeaway="Markets consistently underestimated inflation persistence."
                ),
                playbook=InstitutionalPlaybook(
                    duration_stance="SHORT",
                    currency_stance="LONG_USD",
                    equity_style="DEFENSIVE_VALUE",
                    commodity_stance="LONG_ENERGY",
                    key_trades=["Long USD/JPY", "Short US 2Y Treasury", "Long Energy Equities"]
                ),
                asset_reactions={
                    "USD": 2.5,
                    "EURUSD": -2.1,
                    "US2Y": 0.45,   # +45 bps
                    "US10Y": 0.30,  # +30 bps
                    "SP500": -5.5,
                    "GOLD": -3.2,
                }
            ),
            HistoricalEvent(
                event_id="CPI_AUG_2011",
                date=datetime(2011, 8, 18, tzinfo=timezone.utc),
                name="August 2011 Inflation & Downgrade",
                environment=MacroEnvironment(
                    inflation_trend="ACCELERATING",
                    employment_trend="WEAK",
                    gdp_growth="SLOWING",
                    policy_stance="ACCOMMODATIVE",
                    market_regime="BEAR_MARKET",
                    risk_sentiment="PANIC",
                    yield_structure="BULL_STEEPENING",
                    dollar_strength="WEAK",
                ),
                lesson=HistoricalLesson(
                    what_happened="High inflation during a period of extreme risk aversion (US downgrade).",
                    why_it_happened="Commodity price shocks mixed with sovereign debt crisis.",
                    key_takeaway="Central banks ignored inflation to combat systemic risk."
                ),
                playbook=InstitutionalPlaybook(
                    duration_stance="LONG",
                    currency_stance="NEUTRAL",
                    equity_style="CASH",
                    commodity_stance="LONG_GOLD",
                    key_trades=["Long Gold", "Long US 10Y Treasury", "Short European Equities"]
                ),
                asset_reactions={
                    "USD": -1.5,
                    "EURUSD": 1.2,
                    "US2Y": -0.20,
                    "US10Y": -0.50,
                    "SP500": -8.0,
                    "GOLD": 12.5,
                }
            ),
            HistoricalEvent(
                event_id="CPI_JAN_2018",
                date=datetime(2018, 1, 12, tzinfo=timezone.utc),
                name="Jan 2018 Goldilocks",
                environment=MacroEnvironment(
                    inflation_trend="STABLE",
                    employment_trend="STRONG",
                    gdp_growth="ACCELERATING",
                    policy_stance="GRADUAL_HIKING",
                    market_regime="BULL_MARKET",
                    risk_sentiment="RISK_ON",
                    yield_structure="BEAR_FLATTENING",
                    dollar_strength="WEAK",
                ),
                lesson=HistoricalLesson(
                    what_happened="Inflation stayed tame while growth accelerated.",
                    why_it_happened="Synchronized global growth and US tax cuts.",
                    key_takeaway="Risk assets perform best when growth outpaces inflation."
                ),
                playbook=InstitutionalPlaybook(
                    duration_stance="SHORT",
                    currency_stance="SHORT_USD",
                    equity_style="GROWTH",
                    commodity_stance="NEUTRAL",
                    key_trades=["Long Tech Equities", "Short Volatility", "Long Emerging Markets"]
                ),
                asset_reactions={
                    "USD": -2.0,
                    "EURUSD": 2.5,
                    "US2Y": 0.25,
                    "US10Y": 0.35,
                    "SP500": 5.5,
                    "GOLD": 1.5,
                }
            )
        ]

    async def fetch_all_events(self) -> list[HistoricalEvent]:
        return self._events

    async def fetch_events_by_date_range(self, start: datetime, end: datetime) -> list[HistoricalEvent]:
        return [e for e in self._events if start <= e.date <= end]
