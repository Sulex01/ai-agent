"""Tests for countries.py — Country enum, metadata, registry, helpers."""

from __future__ import annotations

import pytest

from core.domain.central_banks import CentralBank
from core.domain.countries import (
    Country,
    CountryMetadata,
    COUNTRY_REGISTRY,
    get_countries_by_central_bank,
    get_countries_by_currency,
    get_country_metadata,
    get_g10_countries,
)
from core.domain.currencies import Currency
from core.domain.enums import EconomicTier, Region, TradingSession
from core.domain.exceptions import UnknownCountryError


class TestCountryEnum:
    def test_22_members_present(self):
        assert len(Country) == 22

    def test_us_value(self):
        assert Country.US.value == "US"

    def test_eu_value(self):
        assert Country.EU.value == "EU"

    def test_is_str_enum(self):
        assert isinstance(Country.GB, str)
        assert Country.GB == "GB"


class TestCountryRegistry:
    def test_registry_covers_all_countries(self):
        for country in Country:
            assert country in COUNTRY_REGISTRY, f"Missing: {country}"

    def test_registry_size_matches_enum(self):
        assert len(COUNTRY_REGISTRY) == len(Country)

    def test_us_iso_alpha2(self):
        assert COUNTRY_REGISTRY[Country.US].iso_alpha2 == "US"

    def test_us_iso_alpha3(self):
        assert COUNTRY_REGISTRY[Country.US].iso_alpha3 == "USA"

    def test_us_official_name(self):
        assert "United States" in COUNTRY_REGISTRY[Country.US].official_name

    def test_us_currency_is_usd(self):
        assert COUNTRY_REGISTRY[Country.US].currency == Currency.USD

    def test_us_central_bank_is_fed(self):
        assert COUNTRY_REGISTRY[Country.US].central_bank == CentralBank.FED

    def test_us_trading_session_is_new_york(self):
        assert COUNTRY_REGISTRY[Country.US].trading_session == TradingSession.NEW_YORK

    def test_us_economic_tier_is_developed(self):
        assert COUNTRY_REGISTRY[Country.US].economic_tier == EconomicTier.DEVELOPED

    def test_us_gdp_rank_is_1(self):
        assert COUNTRY_REGISTRY[Country.US].gdp_rank == 1

    def test_jp_trading_session_is_tokyo(self):
        assert COUNTRY_REGISTRY[Country.JP].trading_session == TradingSession.TOKYO

    def test_jp_currency_is_jpy(self):
        assert COUNTRY_REGISTRY[Country.JP].currency == Currency.JPY

    def test_gb_trading_session_is_london(self):
        assert COUNTRY_REGISTRY[Country.GB].trading_session == TradingSession.LONDON

    def test_au_trading_session_is_sydney(self):
        assert COUNTRY_REGISTRY[Country.AU].trading_session == TradingSession.SYDNEY

    def test_au_currency_is_aud(self):
        assert COUNTRY_REGISTRY[Country.AU].currency == Currency.AUD

    def test_cn_economic_tier_is_emerging(self):
        assert COUNTRY_REGISTRY[Country.CN].economic_tier == EconomicTier.EMERGING

    def test_ng_economic_tier_is_frontier(self):
        assert COUNTRY_REGISTRY[Country.NG].economic_tier == EconomicTier.FRONTIER

    def test_eu_central_bank_is_ecb(self):
        assert COUNTRY_REGISTRY[Country.EU].central_bank == CentralBank.ECB

    def test_de_currency_is_eur(self):
        assert COUNTRY_REGISTRY[Country.DE].currency == Currency.EUR

    def test_all_timezones_non_empty(self):
        for country, meta in COUNTRY_REGISTRY.items():
            assert meta.timezone, f"Empty timezone for {country}"

    def test_all_iso_alpha2_two_chars(self):
        for country, meta in COUNTRY_REGISTRY.items():
            assert len(meta.iso_alpha2) == 2, f"Bad alpha2 for {country}"

    def test_all_iso_alpha3_three_chars(self):
        for country, meta in COUNTRY_REGISTRY.items():
            assert len(meta.iso_alpha3) == 3, f"Bad alpha3 for {country}"

    def test_metadata_is_immutable(self):
        meta = COUNTRY_REGISTRY[Country.US]
        with pytest.raises(Exception):
            meta.official_name = "Changed"


class TestCountryHelpers:
    def test_get_country_metadata_returns_type(self):
        meta = get_country_metadata(Country.JP)
        assert isinstance(meta, CountryMetadata)

    def test_get_country_metadata_us(self):
        meta = get_country_metadata(Country.US)
        assert meta.country == Country.US

    def test_get_countries_by_currency_usd(self):
        countries = get_countries_by_currency(Currency.USD)
        assert Country.US in countries

    def test_get_countries_by_currency_eur_includes_eu_de_fr(self):
        countries = get_countries_by_currency(Currency.EUR)
        assert Country.EU in countries
        assert Country.DE in countries
        assert Country.FR in countries

    def test_get_countries_by_currency_gbp_only_gb(self):
        countries = get_countries_by_currency(Currency.GBP)
        assert Country.GB in countries
        assert Country.US not in countries

    def test_get_countries_by_central_bank_fed(self):
        fed_countries = get_countries_by_central_bank(CentralBank.FED)
        assert Country.US in fed_countries

    def test_get_countries_by_central_bank_ecb_includes_eu_de_fr(self):
        ecb_countries = get_countries_by_central_bank(CentralBank.ECB)
        assert Country.EU in ecb_countries
        assert Country.DE in ecb_countries
        assert Country.FR in ecb_countries

    def test_get_g10_countries_returns_10(self):
        g10 = get_g10_countries()
        assert len(g10) == 10

    def test_get_g10_countries_contains_us(self):
        assert Country.US in get_g10_countries()

    def test_get_g10_countries_contains_eu(self):
        assert Country.EU in get_g10_countries()

    def test_get_g10_countries_contains_jp(self):
        assert Country.JP in get_g10_countries()

    def test_unknown_country_error(self):
        err = UnknownCountryError("XX")
        assert "XX" in str(err)


class TestCountryCurrencyCentralBankTriangle:
    """Verify the three-way consistency: Country → Currency → CentralBank."""

    def test_us_currency_central_bank_consistent(self):
        meta = COUNTRY_REGISTRY[Country.US]
        from core.domain.central_banks import CENTRAL_BANK_REGISTRY
        cb_meta = CENTRAL_BANK_REGISTRY[meta.central_bank]
        assert cb_meta.primary_currency == meta.currency

    def test_gb_currency_central_bank_consistent(self):
        meta = COUNTRY_REGISTRY[Country.GB]
        from core.domain.central_banks import CENTRAL_BANK_REGISTRY
        cb_meta = CENTRAL_BANK_REGISTRY[meta.central_bank]
        assert cb_meta.primary_currency == meta.currency

    def test_jp_currency_central_bank_consistent(self):
        meta = COUNTRY_REGISTRY[Country.JP]
        from core.domain.central_banks import CENTRAL_BANK_REGISTRY
        cb_meta = CENTRAL_BANK_REGISTRY[meta.central_bank]
        assert cb_meta.primary_currency == meta.currency

    def test_au_currency_central_bank_consistent(self):
        meta = COUNTRY_REGISTRY[Country.AU]
        from core.domain.central_banks import CENTRAL_BANK_REGISTRY
        cb_meta = CENTRAL_BANK_REGISTRY[meta.central_bank]
        assert cb_meta.primary_currency == meta.currency

    def test_ch_currency_central_bank_consistent(self):
        meta = COUNTRY_REGISTRY[Country.CH]
        from core.domain.central_banks import CENTRAL_BANK_REGISTRY
        cb_meta = CENTRAL_BANK_REGISTRY[meta.central_bank]
        assert cb_meta.primary_currency == meta.currency
