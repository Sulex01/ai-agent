"""Reusable aggregate domain models for the FIOS Financial Domain.

These models combine multiple domain primitives into meaningful
composite structures used by intelligence departments, APIs, and services.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from core.domain.asset_classes import Commodity, CryptoAsset, EquityIndex
from core.domain.bond_markets import GovernmentBond
from core.domain.central_banks import CentralBank
from core.domain.countries import Country
from core.domain.currencies import Currency
from core.domain.economic_indicators import EconomicIndicator
from core.domain.enums import (
    AssetClass,
    CorrelationDirection,
    CorrelationStrength,
    EconomicCyclePhase,
    MarketImpactLevel,
    MarketRegime,
    PolicyStance,
    RiskSeverityLevel,
)
from core.domain.relationships import RelationshipModel


# ---------------------------------------------------------------------------
# CurrencyModel — full composite currency record
# ---------------------------------------------------------------------------


class CurrencyModel(BaseModel):
    """Composite model combining a Currency enum with market snapshot data."""

    model_config = ConfigDict(frozen=True)

    currency: Currency
    spot_rate_vs_usd: float | None = Field(
        default=None,
        description="Current spot rate vs USD (updated dynamically; None = not yet populated).",
    )
    day_change_pct: float | None = None
    week_change_pct: float | None = None
    strength_score: float | None = Field(
        default=None, ge=0.0, le=100.0,
        description="Normalized 0–100 strength score from FIOS currency strength engine.",
    )
    is_safe_haven: bool = False
    snapshot_at: datetime | None = None


# ---------------------------------------------------------------------------
# CountryModel — full composite country record
# ---------------------------------------------------------------------------


class CountryModel(BaseModel):
    """Composite model for a country combining metadata with live economic state."""

    model_config = ConfigDict(frozen=True)

    country: Country
    current_policy_stance: PolicyStance | None = None
    current_cycle_phase: EconomicCyclePhase | None = None
    current_regime: MarketRegime | None = None
    notes: str = Field(default="")


# ---------------------------------------------------------------------------
# CentralBankModel — central bank with current policy state
# ---------------------------------------------------------------------------


class CentralBankModel(BaseModel):
    """Composite model combining a CentralBank with its current policy state."""

    central_bank: CentralBank
    current_stance: PolicyStance
    effective_rate: float | None = Field(
        default=None,
        description="Current policy rate in percentage.",
    )
    rate_bias: str = Field(
        default="",
        description="Direction: 'hiking', 'cutting', 'pausing', 'holding'.",
    )
    next_meeting_date: datetime | None = None
    market_expectation: str = Field(
        default="",
        description="Market consensus on next move (e.g. '25bp cut priced 70%').",
    )
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# IndicatorModel — economic indicator with release data
# ---------------------------------------------------------------------------


class IndicatorModel(BaseModel):
    """Composite model combining an EconomicIndicator with a live data point."""

    model_config = ConfigDict(frozen=True)

    indicator: EconomicIndicator
    country_code: str = Field(..., min_length=2, max_length=2)
    actual: float | None = None
    forecast: float | None = None
    previous: float | None = None
    unit: str = Field(default="")
    release_time_utc: datetime | None = None
    impact: MarketImpactLevel = MarketImpactLevel.MEDIUM
    is_beat: bool = False
    is_miss: bool = False

    @property
    def surprise_magnitude(self) -> float | None:
        """Difference between actual and forecast."""
        if self.actual is not None and self.forecast is not None:
            return round(self.actual - self.forecast, 4)
        return None


# ---------------------------------------------------------------------------
# CommodityModel — commodity with market snapshot
# ---------------------------------------------------------------------------


class CommodityModel(BaseModel):
    """Composite model combining a Commodity with a market price snapshot."""

    model_config = ConfigDict(frozen=True)

    commodity: Commodity
    price: float | None = None
    pricing_currency: Currency = Currency.USD
    day_change_pct: float | None = None
    week_change_pct: float | None = None
    snapshot_at: datetime | None = None


# ---------------------------------------------------------------------------
# RiskEventModel — live risk event instance
# ---------------------------------------------------------------------------


class RiskEventInstanceModel(BaseModel):
    """A specific live occurrence of a macro risk event.

    Distinct from the catalog model :class:`~core.domain.risk_events.RiskEventModel`
    which describes the *class* of event.
    """

    event_id: UUID = Field(default_factory=uuid4)
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(default="", max_length=5000)
    severity: RiskSeverityLevel
    impacted_assets: list[str] = Field(default_factory=list)
    impacted_countries: list[Country] = Field(default_factory=list)
    impacted_currencies: list[Currency] = Field(default_factory=list)
    started_at: datetime | None = None
    resolved_at: datetime | None = None
    is_active: bool = True
    source_urls: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def is_resolved(self) -> bool:
        return self.resolved_at is not None


# ---------------------------------------------------------------------------
# RelationshipModel — re-exported for clean import surface
# ---------------------------------------------------------------------------

# RelationshipModel is defined in relationships.py; re-export here for
# consumers who prefer a single import from core.domain.models.
__all__ = [
    "CurrencyModel",
    "CountryModel",
    "CentralBankModel",
    "IndicatorModel",
    "CommodityModel",
    "RiskEventInstanceModel",
    "RelationshipModel",
]
