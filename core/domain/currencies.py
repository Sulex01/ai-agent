"""Currency domain — canonical currency definitions for the FIOS platform.

Usage::

    from core.domain.currencies import Currency, CurrencyMetadata, CURRENCY_REGISTRY

    # Enum access
    Currency.USD
    Currency.EUR

    # Rich metadata
    meta = CURRENCY_REGISTRY[Currency.USD]
    print(meta.display_name)    # "US Dollar"
    print(meta.symbol)          # "$"
    print(meta.is_reserve)      # True
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from core.domain.enums import CurrencyClassification, Region


# ---------------------------------------------------------------------------
# Currency Enum — canonical ISO 4217 codes
# ---------------------------------------------------------------------------


class Currency(str, Enum):
    """ISO 4217 currency codes supported by the FIOS platform.

    These are the canonical currency identifiers.  All intelligence
    departments, services, and APIs must use these values instead of
    raw strings.
    """

    # G10 Majors
    USD = "USD"   # US Dollar
    EUR = "EUR"   # Euro
    GBP = "GBP"   # British Pound Sterling
    JPY = "JPY"   # Japanese Yen
    CHF = "CHF"   # Swiss Franc
    CAD = "CAD"   # Canadian Dollar
    AUD = "AUD"   # Australian Dollar
    NZD = "NZD"   # New Zealand Dollar

    # Asia
    CNY = "CNY"   # Chinese Yuan Renminbi
    HKD = "HKD"   # Hong Kong Dollar
    SGD = "SGD"   # Singapore Dollar
    INR = "INR"   # Indian Rupee

    # Scandinavia
    NOK = "NOK"   # Norwegian Krone
    SEK = "SEK"   # Swedish Krona

    # Emerging / EM
    MXN = "MXN"   # Mexican Peso
    ZAR = "ZAR"   # South African Rand
    TRY = "TRY"   # Turkish Lira
    BRL = "BRL"   # Brazilian Real
    RUB = "RUB"   # Russian Ruble
    NGN = "NGN"   # Nigerian Naira


# ---------------------------------------------------------------------------
# CurrencyMetadata — rich Pydantic model for each currency
# ---------------------------------------------------------------------------


class CurrencyMetadata(BaseModel):
    """Rich metadata associated with a :class:`Currency` enum member.

    This model is immutable — it describes a currency's structural properties,
    not its current market state.
    """

    model_config = ConfigDict(frozen=True)

    currency: Currency
    iso_code: str = Field(..., min_length=3, max_length=3, description="ISO 4217 code.")
    display_name: str = Field(..., description="Full official name, e.g. 'US Dollar'.")
    symbol: str = Field(..., description="Market display symbol, e.g. '$', '€', '£'.")
    region: Region
    classification: CurrencyClassification
    is_reserve: bool = Field(
        default=False,
        description="True if designated as a global reserve currency (USD, EUR, GBP, JPY, CHF).",
    )
    is_petrocurrency: bool = Field(
        default=False,
        description="True if strongly correlated with oil prices (CAD, NOK, RUB).",
    )
    decimal_places: int = Field(default=2, ge=0, le=4)
    notes: str = Field(default="")


# ---------------------------------------------------------------------------
# Currency Registry — single source of truth
# ---------------------------------------------------------------------------

CURRENCY_REGISTRY: dict[Currency, CurrencyMetadata] = {
    Currency.USD: CurrencyMetadata(
        currency=Currency.USD, iso_code="USD", display_name="US Dollar",
        symbol="$", region=Region.NORTH_AMERICA,
        classification=CurrencyClassification.MAJOR,
        is_reserve=True, decimal_places=2,
        notes="World's primary reserve currency; dominates global trade invoicing.",
    ),
    Currency.EUR: CurrencyMetadata(
        currency=Currency.EUR, iso_code="EUR", display_name="Euro",
        symbol="€", region=Region.EUROPE,
        classification=CurrencyClassification.MAJOR,
        is_reserve=True, decimal_places=2,
        notes="Currency of the Eurozone; second largest reserve currency.",
    ),
    Currency.GBP: CurrencyMetadata(
        currency=Currency.GBP, iso_code="GBP", display_name="British Pound Sterling",
        symbol="£", region=Region.EUROPE,
        classification=CurrencyClassification.MAJOR,
        is_reserve=True, decimal_places=2,
        notes="'Cable' against USD; historically among the oldest reserve currencies.",
    ),
    Currency.JPY: CurrencyMetadata(
        currency=Currency.JPY, iso_code="JPY", display_name="Japanese Yen",
        symbol="¥", region=Region.ASIA_PACIFIC,
        classification=CurrencyClassification.MAJOR,
        is_reserve=True, decimal_places=0,
        notes="Major safe-haven currency; key carry trade funding currency.",
    ),
    Currency.CHF: CurrencyMetadata(
        currency=Currency.CHF, iso_code="CHF", display_name="Swiss Franc",
        symbol="Fr", region=Region.EUROPE,
        classification=CurrencyClassification.MAJOR,
        is_reserve=True, decimal_places=2,
        notes="Canonical safe-haven currency; SNB actively manages vs EUR.",
    ),
    Currency.CAD: CurrencyMetadata(
        currency=Currency.CAD, iso_code="CAD", display_name="Canadian Dollar",
        symbol="C$", region=Region.NORTH_AMERICA,
        classification=CurrencyClassification.MAJOR,
        is_petrocurrency=True, decimal_places=2,
        notes="'Loonie'; strongly correlated with WTI oil prices.",
    ),
    Currency.AUD: CurrencyMetadata(
        currency=Currency.AUD, iso_code="AUD", display_name="Australian Dollar",
        symbol="A$", region=Region.OCEANIA,
        classification=CurrencyClassification.MAJOR,
        decimal_places=2,
        notes="'Aussie'; risk-sensitive; correlated with iron ore and China growth.",
    ),
    Currency.NZD: CurrencyMetadata(
        currency=Currency.NZD, iso_code="NZD", display_name="New Zealand Dollar",
        symbol="NZ$", region=Region.OCEANIA,
        classification=CurrencyClassification.MAJOR,
        decimal_places=2,
        notes="'Kiwi'; risk-sensitive; closely tracks AUD.",
    ),
    Currency.CNY: CurrencyMetadata(
        currency=Currency.CNY, iso_code="CNY", display_name="Chinese Yuan Renminbi",
        symbol="¥", region=Region.ASIA_PACIFIC,
        classification=CurrencyClassification.MINOR,
        is_reserve=True, decimal_places=2,
        notes="Managed float by PBoC; growing reserve currency status via IMF SDR.",
    ),
    Currency.HKD: CurrencyMetadata(
        currency=Currency.HKD, iso_code="HKD", display_name="Hong Kong Dollar",
        symbol="HK$", region=Region.ASIA_PACIFIC,
        classification=CurrencyClassification.MINOR,
        decimal_places=2,
        notes="Pegged to USD at 7.75–7.85 via HKMA linked exchange rate system.",
    ),
    Currency.SGD: CurrencyMetadata(
        currency=Currency.SGD, iso_code="SGD", display_name="Singapore Dollar",
        symbol="S$", region=Region.ASIA_PACIFIC,
        classification=CurrencyClassification.MINOR,
        decimal_places=2,
        notes="Managed against a trade-weighted basket by MAS.",
    ),
    Currency.INR: CurrencyMetadata(
        currency=Currency.INR, iso_code="INR", display_name="Indian Rupee",
        symbol="₹", region=Region.ASIA_PACIFIC,
        classification=CurrencyClassification.EXOTIC,
        decimal_places=2,
        notes="RBI intervenes regularly; largest emerging Asia currency by GDP.",
    ),
    Currency.NOK: CurrencyMetadata(
        currency=Currency.NOK, iso_code="NOK", display_name="Norwegian Krone",
        symbol="kr", region=Region.EUROPE,
        classification=CurrencyClassification.MINOR,
        is_petrocurrency=True, decimal_places=2,
        notes="Highly correlated with Brent crude; Norges Bank targets inflation.",
    ),
    Currency.SEK: CurrencyMetadata(
        currency=Currency.SEK, iso_code="SEK", display_name="Swedish Krona",
        symbol="kr", region=Region.EUROPE,
        classification=CurrencyClassification.MINOR,
        decimal_places=2,
        notes="Risk-sensitive Nordic currency; Riksbank policy-driven.",
    ),
    Currency.MXN: CurrencyMetadata(
        currency=Currency.MXN, iso_code="MXN", display_name="Mexican Peso",
        symbol="$", region=Region.NORTH_AMERICA,
        classification=CurrencyClassification.EXOTIC,
        decimal_places=2,
        notes="High carry, NAFTA/USMCA trade-linked; USD dominant influence.",
    ),
    Currency.ZAR: CurrencyMetadata(
        currency=Currency.ZAR, iso_code="ZAR", display_name="South African Rand",
        symbol="R", region=Region.AFRICA,
        classification=CurrencyClassification.EXOTIC,
        decimal_places=2,
        notes="Most liquid African currency; correlated with gold and platinum prices.",
    ),
    Currency.TRY: CurrencyMetadata(
        currency=Currency.TRY, iso_code="TRY", display_name="Turkish Lira",
        symbol="₺", region=Region.MIDDLE_EAST,
        classification=CurrencyClassification.EXOTIC,
        decimal_places=2,
        notes="Chronically high inflation; CBRT policy subject to political interference.",
    ),
    Currency.BRL: CurrencyMetadata(
        currency=Currency.BRL, iso_code="BRL", display_name="Brazilian Real",
        symbol="R$", region=Region.SOUTH_AMERICA,
        classification=CurrencyClassification.EXOTIC,
        decimal_places=2,
        notes="High carry; sensitive to commodity prices (soy, iron ore) and political risk.",
    ),
    Currency.RUB: CurrencyMetadata(
        currency=Currency.RUB, iso_code="RUB", display_name="Russian Ruble",
        symbol="₽", region=Region.EUROPE,
        classification=CurrencyClassification.EXOTIC,
        is_petrocurrency=True, decimal_places=2,
        notes="Heavily sanctioned post-2022; oil/gas export revenue dominant driver.",
    ),
    Currency.NGN: CurrencyMetadata(
        currency=Currency.NGN, iso_code="NGN", display_name="Nigerian Naira",
        symbol="₦", region=Region.AFRICA,
        classification=CurrencyClassification.EXOTIC,
        is_petrocurrency=True, decimal_places=2,
        notes="CBN manages peg; oil export revenue dominant; high unofficial FX premium.",
    ),
}


def get_currency_metadata(currency: Currency) -> CurrencyMetadata:
    """Return rich metadata for a :class:`Currency`.

    Raises
    ------
    UnknownCurrencyError
        If the currency is not in the registry (should not occur for
        well-typed callers, but protects against future registry gaps).
    """
    from core.domain.exceptions import UnknownCurrencyError
    if currency not in CURRENCY_REGISTRY:
        raise UnknownCurrencyError(currency.value)
    return CURRENCY_REGISTRY[currency]


def get_reserve_currencies() -> list[Currency]:
    """Return all currencies designated as global reserves."""
    return [c for c, m in CURRENCY_REGISTRY.items() if m.is_reserve]


def get_petrocurrencies() -> list[Currency]:
    """Return all currencies with strong oil-price correlation."""
    return [c for c, m in CURRENCY_REGISTRY.items() if m.is_petrocurrency]


def get_safe_haven_currencies() -> list[Currency]:
    """Return the canonical safe-haven currencies (USD, CHF, JPY)."""
    return [Currency.USD, Currency.CHF, Currency.JPY]


def get_major_currencies() -> list[Currency]:
    """Return G10 major currencies."""
    return [
        c for c, m in CURRENCY_REGISTRY.items()
        if m.classification == CurrencyClassification.MAJOR
    ]
