"""Adapters package exporting all adapter stubs."""

from core.data.adapters.base import BaseDataAdapter
from core.data.adapters.fred import FredAdapter
from core.data.adapters.bls import BlsAdapter
from core.data.adapters.providers import (
    BeaAdapter,
    TradingEconomicsAdapter,
    FederalReserveAdapter,
    EcbAdapter,
    BoeAdapter,
    BojAdapter,
    CmeAdapter,
    YahooFinanceAdapter,
    AlphaVantageAdapter,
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
]
