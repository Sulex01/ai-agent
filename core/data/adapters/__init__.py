"""Adapters package exporting all adapter stubs."""

from core.data.adapters.base import BaseDataAdapter
from core.data.adapters.fred import FredAdapter
from core.data.adapters.bls import BlsAdapter
from core.data.adapters.bea import BeaAdapter
from core.data.adapters.central_banks import (
    FederalReserveAdapter,
    EcbAdapter,
    BoeAdapter,
    BojAdapter,
)
from core.data.adapters.market_providers import (
    TradingEconomicsAdapter,
    CmeAdapter,
    YahooFinanceAdapter,
    AlphaVantageAdapter,
    PolygonAdapter,
    TwelveDataAdapter,
    FinnhubAdapter,
)

__all__ = [
    "BaseDataAdapter",
    "FredAdapter",
    "BlsAdapter",
    "BeaAdapter",
    "TradingEconomicsAdapter",
    "FederalReserveAdapter",
    "EcbAdapter",
    "BoeAdapter",
    "BojAdapter",
    "CmeAdapter",
    "YahooFinanceAdapter",
    "AlphaVantageAdapter",
    "PolygonAdapter",
    "TwelveDataAdapter",
    "FinnhubAdapter",
]
