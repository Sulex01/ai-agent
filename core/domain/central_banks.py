"""Central bank domain — canonical central bank definitions for FIOS.

Usage::

    from core.domain.central_banks import CentralBank, CentralBankMetadata, CENTRAL_BANK_REGISTRY

    meta = CENTRAL_BANK_REGISTRY[CentralBank.FED]
    print(meta.official_name)    # "Federal Reserve System"
    print(meta.policy_frequency) # PolicyFrequency.BIMONTHLY
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from core.domain.currencies import Currency
from core.domain.enums import PolicyFrequency, PolicyStance


# ---------------------------------------------------------------------------
# CentralBank Enum
# ---------------------------------------------------------------------------


class CentralBank(str, Enum):
    """Canonical central bank identifiers used throughout FIOS.

    Each member maps to a :class:`CentralBankMetadata` record in
    :data:`CENTRAL_BANK_REGISTRY`.
    """

    FED    = "FED"    # US Federal Reserve
    ECB    = "ECB"    # European Central Bank
    BOE    = "BOE"    # Bank of England
    BOJ    = "BOJ"    # Bank of Japan
    SNB    = "SNB"    # Swiss National Bank
    RBA    = "RBA"    # Reserve Bank of Australia
    RBNZ   = "RBNZ"   # Reserve Bank of New Zealand
    BOC    = "BOC"    # Bank of Canada
    PBOC   = "PBOC"   # People's Bank of China
    NORGES = "NORGES" # Norges Bank (Norway)
    RIKSBANK = "RIKSBANK"  # Riksbank (Sweden)
    RBI    = "RBI"    # Reserve Bank of India
    SARB   = "SARB"   # South African Reserve Bank
    CBRT   = "CBRT"   # Central Bank of the Republic of Turkey
    HKMA   = "HKMA"   # Hong Kong Monetary Authority
    MAS    = "MAS"    # Monetary Authority of Singapore


# ---------------------------------------------------------------------------
# CentralBankMetadata
# ---------------------------------------------------------------------------


class CentralBankMetadata(BaseModel):
    """Rich metadata for a central bank.

    Describes structural properties — not current policy state.
    Use the :class:`~core.domain.monetary_policy.MonetaryPolicyStanceModel`
    for current stance.
    """

    model_config = ConfigDict(frozen=True)

    central_bank: CentralBank
    official_name: str = Field(..., description="Full official name.")
    short_name: str = Field(..., description="Commonly used short name (e.g. 'Fed', 'ECB').")
    iso_country_code: str = Field(..., min_length=2, max_length=3)
    region: str = Field(..., description="Geographic region.")
    primary_currency: Currency
    secondary_currencies: list[Currency] = Field(
        default_factory=list,
        description="Other currencies in jurisdiction (e.g. ECB covers EUR block).",
    )
    policy_frequency: PolicyFrequency
    typical_announcement_utc: str = Field(
        default="",
        description="Typical announcement time in UTC (HH:MM), e.g. '19:00'.",
    )
    announcement_day: str = Field(
        default="",
        description="Typical day of announcement (e.g. 'Wednesday', 'Thursday').",
    )
    website: str = Field(default="", description="Official website URL (metadata only).")
    founded_year: int | None = Field(default=None, description="Year the bank was established.")
    notes: str = Field(default="")


# ---------------------------------------------------------------------------
# Central Bank Registry
# ---------------------------------------------------------------------------

CENTRAL_BANK_REGISTRY: dict[CentralBank, CentralBankMetadata] = {
    CentralBank.FED: CentralBankMetadata(
        central_bank=CentralBank.FED,
        official_name="Federal Reserve System",
        short_name="Fed",
        iso_country_code="US",
        region="North America",
        primary_currency=Currency.USD,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="19:00",
        announcement_day="Wednesday",
        website="https://www.federalreserve.gov",
        founded_year=1913,
        notes="FOMC meets 8 times per year. Dual mandate: price stability + maximum employment. "
              "Highest institutional weight in FIOS Decision Engine (1.00).",
    ),
    CentralBank.ECB: CentralBankMetadata(
        central_bank=CentralBank.ECB,
        official_name="European Central Bank",
        short_name="ECB",
        iso_country_code="EU",
        region="Europe",
        primary_currency=Currency.EUR,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="13:15",
        announcement_day="Thursday",
        website="https://www.ecb.europa.eu",
        founded_year=1998,
        notes="Single mandate: price stability (CPI < 2%). Governs monetary policy for Eurozone.",
    ),
    CentralBank.BOE: CentralBankMetadata(
        central_bank=CentralBank.BOE,
        official_name="Bank of England",
        short_name="BoE",
        iso_country_code="GB",
        region="Europe",
        primary_currency=Currency.GBP,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="12:00",
        announcement_day="Thursday",
        website="https://www.bankofengland.co.uk",
        founded_year=1694,
        notes="MPC votes 9 members. Inflation target: 2% CPI. Oldest central bank in operation.",
    ),
    CentralBank.BOJ: CentralBankMetadata(
        central_bank=CentralBank.BOJ,
        official_name="Bank of Japan",
        short_name="BoJ",
        iso_country_code="JP",
        region="Asia-Pacific",
        primary_currency=Currency.JPY,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="03:00",
        announcement_day="Friday",
        website="https://www.boj.or.jp",
        founded_year=1882,
        notes="Long history of ultra-loose policy; pioneered YCC and negative rates.",
    ),
    CentralBank.SNB: CentralBankMetadata(
        central_bank=CentralBank.SNB,
        official_name="Swiss National Bank",
        short_name="SNB",
        iso_country_code="CH",
        region="Europe",
        primary_currency=Currency.CHF,
        policy_frequency=PolicyFrequency.QUARTERLY,
        typical_announcement_utc="08:30",
        announcement_day="Thursday",
        website="https://www.snb.ch",
        founded_year=1907,
        notes="Meets quarterly. Actively intervenes in FX markets to limit CHF appreciation.",
    ),
    CentralBank.RBA: CentralBankMetadata(
        central_bank=CentralBank.RBA,
        official_name="Reserve Bank of Australia",
        short_name="RBA",
        iso_country_code="AU",
        region="Oceania",
        primary_currency=Currency.AUD,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="03:30",
        announcement_day="Tuesday",
        website="https://www.rba.gov.au",
        founded_year=1960,
        notes="Moved to 8 meetings per year from 2024. Inflation target: 2–3%.",
    ),
    CentralBank.RBNZ: CentralBankMetadata(
        central_bank=CentralBank.RBNZ,
        official_name="Reserve Bank of New Zealand",
        short_name="RBNZ",
        iso_country_code="NZ",
        region="Oceania",
        primary_currency=Currency.NZD,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="01:00",
        announcement_day="Wednesday",
        website="https://www.rbnz.govt.nz",
        founded_year=1934,
        notes="Dual mandate: price stability + sustainable employment.",
    ),
    CentralBank.BOC: CentralBankMetadata(
        central_bank=CentralBank.BOC,
        official_name="Bank of Canada",
        short_name="BoC",
        iso_country_code="CA",
        region="North America",
        primary_currency=Currency.CAD,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="14:00",
        announcement_day="Wednesday",
        website="https://www.bankofcanada.ca",
        founded_year=1934,
        notes="Inflation target: 2% (within 1–3% band). Rate decisions 8 times per year.",
    ),
    CentralBank.PBOC: CentralBankMetadata(
        central_bank=CentralBank.PBOC,
        official_name="People's Bank of China",
        short_name="PBoC",
        iso_country_code="CN",
        region="Asia-Pacific",
        primary_currency=Currency.CNY,
        policy_frequency=PolicyFrequency.AD_HOC,
        typical_announcement_utc="09:15",
        announcement_day="",
        website="https://www.pbc.gov.cn",
        founded_year=1948,
        notes="No fixed schedule; adjusts LPR monthly. Strong state coordination.",
    ),
    CentralBank.NORGES: CentralBankMetadata(
        central_bank=CentralBank.NORGES,
        official_name="Norges Bank",
        short_name="Norges Bank",
        iso_country_code="NO",
        region="Europe",
        primary_currency=Currency.NOK,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="09:00",
        announcement_day="Thursday",
        website="https://www.norges-bank.no",
        founded_year=1816,
    ),
    CentralBank.RIKSBANK: CentralBankMetadata(
        central_bank=CentralBank.RIKSBANK,
        official_name="Sveriges Riksbank",
        short_name="Riksbank",
        iso_country_code="SE",
        region="Europe",
        primary_currency=Currency.SEK,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="09:30",
        announcement_day="Thursday",
        website="https://www.riksbank.se",
        founded_year=1668,
        notes="World's oldest central bank.",
    ),
    CentralBank.RBI: CentralBankMetadata(
        central_bank=CentralBank.RBI,
        official_name="Reserve Bank of India",
        short_name="RBI",
        iso_country_code="IN",
        region="Asia-Pacific",
        primary_currency=Currency.INR,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="10:00",
        announcement_day="Friday",
        website="https://www.rbi.org.in",
        founded_year=1935,
    ),
    CentralBank.SARB: CentralBankMetadata(
        central_bank=CentralBank.SARB,
        official_name="South African Reserve Bank",
        short_name="SARB",
        iso_country_code="ZA",
        region="Africa",
        primary_currency=Currency.ZAR,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="13:00",
        announcement_day="Thursday",
        website="https://www.resbank.co.za",
        founded_year=1921,
    ),
    CentralBank.CBRT: CentralBankMetadata(
        central_bank=CentralBank.CBRT,
        official_name="Central Bank of the Republic of Turkey",
        short_name="CBRT",
        iso_country_code="TR",
        region="Middle East",
        primary_currency=Currency.TRY,
        policy_frequency=PolicyFrequency.MONTHLY,
        typical_announcement_utc="11:00",
        announcement_day="Thursday",
        website="https://www.tcmb.gov.tr",
        founded_year=1930,
        notes="High political interference history; elevated inflation environment.",
    ),
    CentralBank.HKMA: CentralBankMetadata(
        central_bank=CentralBank.HKMA,
        official_name="Hong Kong Monetary Authority",
        short_name="HKMA",
        iso_country_code="HK",
        region="Asia-Pacific",
        primary_currency=Currency.HKD,
        policy_frequency=PolicyFrequency.AD_HOC,
        typical_announcement_utc="",
        announcement_day="",
        website="https://www.hkma.gov.hk",
        founded_year=1993,
        notes="Operates linked exchange rate system; follows Fed rate decisions.",
    ),
    CentralBank.MAS: CentralBankMetadata(
        central_bank=CentralBank.MAS,
        official_name="Monetary Authority of Singapore",
        short_name="MAS",
        iso_country_code="SG",
        region="Asia-Pacific",
        primary_currency=Currency.SGD,
        policy_frequency=PolicyFrequency.BIMONTHLY,
        typical_announcement_utc="08:00",
        announcement_day="",
        website="https://www.mas.gov.sg",
        founded_year=1971,
        notes="Manages SGD against trade-weighted basket rather than interest rates.",
    ),
}


# ---------------------------------------------------------------------------
# Lookup helpers
# ---------------------------------------------------------------------------


def get_central_bank_metadata(bank: CentralBank) -> CentralBankMetadata:
    """Return metadata for a :class:`CentralBank`.

    Raises
    ------
    UnknownCentralBankError
    """
    from core.domain.exceptions import UnknownCentralBankError
    if bank not in CENTRAL_BANK_REGISTRY:
        raise UnknownCentralBankError(bank.value)
    return CENTRAL_BANK_REGISTRY[bank]


def get_central_bank_for_currency(currency: Currency) -> CentralBank | None:
    """Return the primary central bank for a given currency, if known."""
    for bank, meta in CENTRAL_BANK_REGISTRY.items():
        if meta.primary_currency == currency:
            return bank
    return None


def get_g10_central_banks() -> list[CentralBank]:
    """Return the eight G10 central banks."""
    return [
        CentralBank.FED, CentralBank.ECB, CentralBank.BOE, CentralBank.BOJ,
        CentralBank.SNB, CentralBank.RBA, CentralBank.RBNZ, CentralBank.BOC,
    ]
