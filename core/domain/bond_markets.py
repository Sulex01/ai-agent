"""Bond markets domain — government bond and yield curve definitions."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from core.domain.currencies import Currency
from core.domain.enums import BondRating, BondType, LiquidityTier


class BondTenor(str, Enum):
    """Standard bond maturities tracked by FIOS."""

    T_2Y    = "2Y"
    T_5Y    = "5Y"
    T_10Y   = "10Y"
    T_30Y   = "30Y"
    T_3M    = "3M"    # Short-end
    T_6M    = "6M"


class GovernmentBond(str, Enum):
    """Canonical government bond identifiers."""

    # US Treasuries
    US_2Y    = "US_2Y"
    US_5Y    = "US_5Y"
    US_10Y   = "US_10Y"
    US_30Y   = "US_30Y"

    # European
    DE_10Y   = "DE_10Y"   # German Bund — Euro safe haven
    GB_10Y   = "GB_10Y"   # UK Gilt
    FR_10Y   = "FR_10Y"   # OAT
    IT_10Y   = "IT_10Y"   # BTP — Eurozone peripheral

    # Asia-Pacific
    JP_10Y   = "JP_10Y"   # JGB
    AU_10Y   = "AU_10Y"   # ACGB
    NZ_10Y   = "NZ_10Y"

    # Americas
    CA_10Y   = "CA_10Y"

    # Inflation-linked
    US_TIPS_10Y = "US_TIPS_10Y"  # Real yield benchmark


class GovernmentBondMetadata(BaseModel):
    """Rich metadata for a government bond."""

    model_config = ConfigDict(frozen=True)

    bond: GovernmentBond
    display_name: str
    issuer_country: str = Field(..., description="ISO 2-letter country code.")
    tenor: BondTenor
    currency: Currency
    bond_type: BondType
    rating: BondRating
    liquidity_tier: LiquidityTier
    is_benchmark: bool = Field(
        default=False,
        description="True if this is the primary benchmark for its curve.",
    )
    is_safe_haven: bool = False
    description: str = Field(default="")


BOND_REGISTRY: dict[GovernmentBond, GovernmentBondMetadata] = {
    GovernmentBond.US_2Y: GovernmentBondMetadata(
        bond=GovernmentBond.US_2Y, display_name="US Treasury 2-Year",
        issuer_country="US", tenor=BondTenor.T_2Y,
        currency=Currency.USD, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AAA, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        is_safe_haven=True,
        description="Most rate-sensitive to Fed expectations; heavily traded.",
    ),
    GovernmentBond.US_5Y: GovernmentBondMetadata(
        bond=GovernmentBond.US_5Y, display_name="US Treasury 5-Year",
        issuer_country="US", tenor=BondTenor.T_5Y,
        currency=Currency.USD, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AAA, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        is_safe_haven=True,
    ),
    GovernmentBond.US_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.US_10Y, display_name="US Treasury 10-Year",
        issuer_country="US", tenor=BondTenor.T_10Y,
        currency=Currency.USD, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AAA, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        is_benchmark=True, is_safe_haven=True,
        description="Global benchmark yield; 'risk-free' rate; drives USD and global assets.",
    ),
    GovernmentBond.US_30Y: GovernmentBondMetadata(
        bond=GovernmentBond.US_30Y, display_name="US Treasury 30-Year",
        issuer_country="US", tenor=BondTenor.T_30Y,
        currency=Currency.USD, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AAA, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        is_safe_haven=True,
    ),
    GovernmentBond.DE_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.DE_10Y, display_name="German Bund 10-Year",
        issuer_country="DE", tenor=BondTenor.T_10Y,
        currency=Currency.EUR, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AAA, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        is_benchmark=True, is_safe_haven=True,
        description="Euro area benchmark; 'risk-free' EUR rate; spread vs BTPs = Eurozone stress.",
    ),
    GovernmentBond.GB_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.GB_10Y, display_name="UK Gilt 10-Year",
        issuer_country="GB", tenor=BondTenor.T_10Y,
        currency=Currency.GBP, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AA, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        is_benchmark=True,
    ),
    GovernmentBond.FR_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.FR_10Y, display_name="French OAT 10-Year",
        issuer_country="FR", tenor=BondTenor.T_10Y,
        currency=Currency.EUR, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AA, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    GovernmentBond.IT_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.IT_10Y, display_name="Italian BTP 10-Year",
        issuer_country="IT", tenor=BondTenor.T_10Y,
        currency=Currency.EUR, bond_type=BondType.GOVERNMENT,
        rating=BondRating.BBB, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        description="Peripheral Eurozone bond; BTP-Bund spread is primary Eurozone stress gauge.",
    ),
    GovernmentBond.JP_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.JP_10Y, display_name="Japanese Government Bond 10-Year",
        issuer_country="JP", tenor=BondTenor.T_10Y,
        currency=Currency.JPY, bond_type=BondType.GOVERNMENT,
        rating=BondRating.A, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        is_benchmark=True,
        description="BoJ YCC target; carries massive impact on JPY and global carry trades.",
    ),
    GovernmentBond.AU_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.AU_10Y, display_name="Australian Government Bond 10-Year",
        issuer_country="AU", tenor=BondTenor.T_10Y,
        currency=Currency.AUD, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AAA, liquidity_tier=LiquidityTier.LIQUID,
        is_benchmark=True,
    ),
    GovernmentBond.NZ_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.NZ_10Y, display_name="New Zealand Government Bond 10-Year",
        issuer_country="NZ", tenor=BondTenor.T_10Y,
        currency=Currency.NZD, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AA, liquidity_tier=LiquidityTier.LIQUID,
        is_benchmark=True,
    ),
    GovernmentBond.CA_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.CA_10Y, display_name="Canadian Government Bond 10-Year",
        issuer_country="CA", tenor=BondTenor.T_10Y,
        currency=Currency.CAD, bond_type=BondType.GOVERNMENT,
        rating=BondRating.AAA, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        is_benchmark=True,
    ),
    GovernmentBond.US_TIPS_10Y: GovernmentBondMetadata(
        bond=GovernmentBond.US_TIPS_10Y, display_name="US TIPS 10-Year (Real Yield)",
        issuer_country="US", tenor=BondTenor.T_10Y,
        currency=Currency.USD, bond_type=BondType.INFLATION_LINKED,
        rating=BondRating.AAA, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        is_benchmark=True,
        description="Real yield benchmark; inversely correlated with Gold.",
    ),
}


def get_bond_metadata(bond: GovernmentBond) -> GovernmentBondMetadata:
    """Return metadata for a :class:`GovernmentBond`."""
    if bond not in BOND_REGISTRY:
        raise KeyError(f"Unknown bond: {bond!r}")
    return BOND_REGISTRY[bond]


def get_benchmark_bonds() -> list[GovernmentBond]:
    """Return all benchmark bonds."""
    return [b for b, m in BOND_REGISTRY.items() if m.is_benchmark]


def get_safe_haven_bonds() -> list[GovernmentBond]:
    """Return all safe-haven bonds."""
    return [b for b, m in BOND_REGISTRY.items() if m.is_safe_haven]
