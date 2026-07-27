"""Country domain — canonical country definitions for the FIOS platform.

Usage::

    from core.domain.countries import Country, CountryMetadata, COUNTRY_REGISTRY

    meta = COUNTRY_REGISTRY[Country.US]
    print(meta.official_name)     # "United States of America"
    print(meta.currency)          # Currency.USD
    print(meta.central_bank)      # CentralBank.FED
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from core.domain.central_banks import CentralBank
from core.domain.currencies import Currency
from core.domain.enums import EconomicTier, Region, TradingSession


# ---------------------------------------------------------------------------
# Country Enum — ISO 3166-1 alpha-2 codes
# ---------------------------------------------------------------------------


class Country(str, Enum):
    """ISO 3166-1 alpha-2 country codes for countries covered by FIOS."""

    US  = "US"   # United States
    EU  = "EU"   # Eurozone (not a country — special)
    GB  = "GB"   # United Kingdom
    JP  = "JP"   # Japan
    CH  = "CH"   # Switzerland
    AU  = "AU"   # Australia
    NZ  = "NZ"   # New Zealand
    CA  = "CA"   # Canada
    CN  = "CN"   # China
    HK  = "HK"   # Hong Kong
    SG  = "SG"   # Singapore
    IN  = "IN"   # India
    NO  = "NO"   # Norway
    SE  = "SE"   # Sweden
    MX  = "MX"   # Mexico
    ZA  = "ZA"   # South Africa
    TR  = "TR"   # Turkey
    BR  = "BR"   # Brazil
    RU  = "RU"   # Russia
    NG  = "NG"   # Nigeria
    DE  = "DE"   # Germany (EU member, key ECB driver)
    FR  = "FR"   # France (EU member)


# ---------------------------------------------------------------------------
# CountryMetadata
# ---------------------------------------------------------------------------


class CountryMetadata(BaseModel):
    """Rich metadata for a country.

    Describes structural, geographic, and financial properties.
    """

    model_config = ConfigDict(frozen=True)

    country: Country
    iso_alpha2: str = Field(..., min_length=2, max_length=2)
    iso_alpha3: str = Field(..., min_length=3, max_length=3)
    official_name: str
    common_name: str = Field(default="")
    region: Region
    currency: Currency
    central_bank: CentralBank
    trading_session: TradingSession
    economic_tier: EconomicTier
    timezone: str = Field(..., description="Primary IANA timezone identifier.")
    gdp_rank: int | None = Field(
        default=None,
        description="Approximate global GDP rank (nominal USD).",
    )
    notes: str = Field(default="")


# ---------------------------------------------------------------------------
# Country Registry
# ---------------------------------------------------------------------------

COUNTRY_REGISTRY: dict[Country, CountryMetadata] = {
    Country.US: CountryMetadata(
        country=Country.US, iso_alpha2="US", iso_alpha3="USA",
        official_name="United States of America", common_name="USA",
        region=Region.NORTH_AMERICA, currency=Currency.USD,
        central_bank=CentralBank.FED,
        trading_session=TradingSession.NEW_YORK,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="America/New_York", gdp_rank=1,
        notes="World's largest economy; issuer of global reserve currency.",
    ),
    Country.EU: CountryMetadata(
        country=Country.EU, iso_alpha2="EU", iso_alpha3="EUR",
        official_name="European Union (Eurozone)", common_name="Eurozone",
        region=Region.EUROPE, currency=Currency.EUR,
        central_bank=CentralBank.ECB,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Europe/Brussels", gdp_rank=2,
        notes="Economic bloc; ECB sets monetary policy for 20 member states.",
    ),
    Country.GB: CountryMetadata(
        country=Country.GB, iso_alpha2="GB", iso_alpha3="GBR",
        official_name="United Kingdom of Great Britain and Northern Ireland",
        common_name="UK",
        region=Region.EUROPE, currency=Currency.GBP,
        central_bank=CentralBank.BOE,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Europe/London", gdp_rank=6,
    ),
    Country.JP: CountryMetadata(
        country=Country.JP, iso_alpha2="JP", iso_alpha3="JPN",
        official_name="Japan", common_name="Japan",
        region=Region.ASIA_PACIFIC, currency=Currency.JPY,
        central_bank=CentralBank.BOJ,
        trading_session=TradingSession.TOKYO,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Asia/Tokyo", gdp_rank=4,
        notes="World's largest creditor nation; carry trade funding currency.",
    ),
    Country.CH: CountryMetadata(
        country=Country.CH, iso_alpha2="CH", iso_alpha3="CHE",
        official_name="Swiss Confederation", common_name="Switzerland",
        region=Region.EUROPE, currency=Currency.CHF,
        central_bank=CentralBank.SNB,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Europe/Zurich",
        notes="Global financial hub; CHF primary safe-haven currency.",
    ),
    Country.AU: CountryMetadata(
        country=Country.AU, iso_alpha2="AU", iso_alpha3="AUS",
        official_name="Commonwealth of Australia", common_name="Australia",
        region=Region.OCEANIA, currency=Currency.AUD,
        central_bank=CentralBank.RBA,
        trading_session=TradingSession.SYDNEY,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Australia/Sydney", gdp_rank=13,
    ),
    Country.NZ: CountryMetadata(
        country=Country.NZ, iso_alpha2="NZ", iso_alpha3="NZL",
        official_name="New Zealand", common_name="New Zealand",
        region=Region.OCEANIA, currency=Currency.NZD,
        central_bank=CentralBank.RBNZ,
        trading_session=TradingSession.SYDNEY,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Pacific/Auckland",
    ),
    Country.CA: CountryMetadata(
        country=Country.CA, iso_alpha2="CA", iso_alpha3="CAN",
        official_name="Canada", common_name="Canada",
        region=Region.NORTH_AMERICA, currency=Currency.CAD,
        central_bank=CentralBank.BOC,
        trading_session=TradingSession.NEW_YORK,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="America/Toronto", gdp_rank=10,
    ),
    Country.CN: CountryMetadata(
        country=Country.CN, iso_alpha2="CN", iso_alpha3="CHN",
        official_name="People's Republic of China", common_name="China",
        region=Region.ASIA_PACIFIC, currency=Currency.CNY,
        central_bank=CentralBank.PBOC,
        trading_session=TradingSession.TOKYO,
        economic_tier=EconomicTier.EMERGING,
        timezone="Asia/Shanghai", gdp_rank=2,
        notes="Second-largest economy; managed currency; G20 systemic importance.",
    ),
    Country.HK: CountryMetadata(
        country=Country.HK, iso_alpha2="HK", iso_alpha3="HKG",
        official_name="Hong Kong Special Administrative Region", common_name="Hong Kong",
        region=Region.ASIA_PACIFIC, currency=Currency.HKD,
        central_bank=CentralBank.HKMA,
        trading_session=TradingSession.TOKYO,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Asia/Hong_Kong",
    ),
    Country.SG: CountryMetadata(
        country=Country.SG, iso_alpha2="SG", iso_alpha3="SGP",
        official_name="Republic of Singapore", common_name="Singapore",
        region=Region.ASIA_PACIFIC, currency=Currency.SGD,
        central_bank=CentralBank.MAS,
        trading_session=TradingSession.TOKYO,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Asia/Singapore",
    ),
    Country.IN: CountryMetadata(
        country=Country.IN, iso_alpha2="IN", iso_alpha3="IND",
        official_name="Republic of India", common_name="India",
        region=Region.ASIA_PACIFIC, currency=Currency.INR,
        central_bank=CentralBank.RBI,
        trading_session=TradingSession.TOKYO,
        economic_tier=EconomicTier.EMERGING,
        timezone="Asia/Kolkata", gdp_rank=5,
    ),
    Country.NO: CountryMetadata(
        country=Country.NO, iso_alpha2="NO", iso_alpha3="NOR",
        official_name="Kingdom of Norway", common_name="Norway",
        region=Region.EUROPE, currency=Currency.NOK,
        central_bank=CentralBank.NORGES,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Europe/Oslo",
    ),
    Country.SE: CountryMetadata(
        country=Country.SE, iso_alpha2="SE", iso_alpha3="SWE",
        official_name="Kingdom of Sweden", common_name="Sweden",
        region=Region.EUROPE, currency=Currency.SEK,
        central_bank=CentralBank.RIKSBANK,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Europe/Stockholm",
    ),
    Country.MX: CountryMetadata(
        country=Country.MX, iso_alpha2="MX", iso_alpha3="MEX",
        official_name="United Mexican States", common_name="Mexico",
        region=Region.NORTH_AMERICA, currency=Currency.MXN,
        central_bank=CentralBank.FED,   # Closest major CB context; Banxico is not in enum
        trading_session=TradingSession.NEW_YORK,
        economic_tier=EconomicTier.EMERGING,
        timezone="America/Mexico_City", gdp_rank=12,
        notes="Central bank is Banco de México (Banxico) — classified under FED region for now.",
    ),
    Country.ZA: CountryMetadata(
        country=Country.ZA, iso_alpha2="ZA", iso_alpha3="ZAF",
        official_name="Republic of South Africa", common_name="South Africa",
        region=Region.AFRICA, currency=Currency.ZAR,
        central_bank=CentralBank.SARB,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.EMERGING,
        timezone="Africa/Johannesburg",
    ),
    Country.TR: CountryMetadata(
        country=Country.TR, iso_alpha2="TR", iso_alpha3="TUR",
        official_name="Republic of Turkey", common_name="Turkey",
        region=Region.MIDDLE_EAST, currency=Currency.TRY,
        central_bank=CentralBank.CBRT,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.EMERGING,
        timezone="Europe/Istanbul",
    ),
    Country.BR: CountryMetadata(
        country=Country.BR, iso_alpha2="BR", iso_alpha3="BRA",
        official_name="Federative Republic of Brazil", common_name="Brazil",
        region=Region.SOUTH_AMERICA, currency=Currency.BRL,
        central_bank=CentralBank.FED,   # Banco Central do Brasil not in current enum
        trading_session=TradingSession.NEW_YORK,
        economic_tier=EconomicTier.EMERGING,
        timezone="America/Sao_Paulo", gdp_rank=9,
    ),
    Country.RU: CountryMetadata(
        country=Country.RU, iso_alpha2="RU", iso_alpha3="RUS",
        official_name="Russian Federation", common_name="Russia",
        region=Region.EUROPE, currency=Currency.RUB,
        central_bank=CentralBank.FED,  # CBR not in current enum
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.EMERGING,
        timezone="Europe/Moscow",
        notes="Heavily sanctioned post-2022; limited FX access.",
    ),
    Country.NG: CountryMetadata(
        country=Country.NG, iso_alpha2="NG", iso_alpha3="NGA",
        official_name="Federal Republic of Nigeria", common_name="Nigeria",
        region=Region.AFRICA, currency=Currency.NGN,
        central_bank=CentralBank.FED,  # CBN not in current enum
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.FRONTIER,
        timezone="Africa/Lagos",
    ),
    Country.DE: CountryMetadata(
        country=Country.DE, iso_alpha2="DE", iso_alpha3="DEU",
        official_name="Federal Republic of Germany", common_name="Germany",
        region=Region.EUROPE, currency=Currency.EUR,
        central_bank=CentralBank.ECB,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Europe/Berlin", gdp_rank=3,
        notes="Largest Eurozone economy; German Bund is the Euro safe-haven benchmark.",
    ),
    Country.FR: CountryMetadata(
        country=Country.FR, iso_alpha2="FR", iso_alpha3="FRA",
        official_name="French Republic", common_name="France",
        region=Region.EUROPE, currency=Currency.EUR,
        central_bank=CentralBank.ECB,
        trading_session=TradingSession.LONDON,
        economic_tier=EconomicTier.DEVELOPED,
        timezone="Europe/Paris", gdp_rank=7,
    ),
}


# ---------------------------------------------------------------------------
# Lookup helpers
# ---------------------------------------------------------------------------


def get_country_metadata(country: Country) -> CountryMetadata:
    """Return metadata for a :class:`Country`.

    Raises
    ------
    UnknownCountryError
    """
    from core.domain.exceptions import UnknownCountryError
    if country not in COUNTRY_REGISTRY:
        raise UnknownCountryError(country.value)
    return COUNTRY_REGISTRY[country]


def get_countries_by_currency(currency: Currency) -> list[Country]:
    """Return all countries that use a given primary currency."""
    return [c for c, m in COUNTRY_REGISTRY.items() if m.currency == currency]


def get_countries_by_central_bank(bank: CentralBank) -> list[Country]:
    """Return all countries associated with a given central bank."""
    return [c for c, m in COUNTRY_REGISTRY.items() if m.central_bank == bank]


def get_g10_countries() -> list[Country]:
    """Return the G10 countries (US, EU, GB, JP, CH, AU, NZ, CA, SE, NO)."""
    return [
        Country.US, Country.EU, Country.GB, Country.JP,
        Country.CH, Country.AU, Country.NZ, Country.CA,
        Country.SE, Country.NO,
    ]
