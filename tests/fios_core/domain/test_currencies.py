"""Tests for currencies.py — Currency enum, CurrencyMetadata, CURRENCY_REGISTRY, helpers."""

from __future__ import annotations

import pytest

from core.domain.currencies import (
    Currency,
    CurrencyMetadata,
    CURRENCY_REGISTRY,
    get_currency_metadata,
    get_major_currencies,
    get_petrocurrencies,
    get_reserve_currencies,
    get_safe_haven_currencies,
)
from core.domain.enums import CurrencyClassification, Region
from core.domain.exceptions import UnknownCurrencyError


class TestCurrencyEnum:
    def test_all_20_members_present(self):
        expected = {"USD", "EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD",
                    "CNY", "HKD", "SGD", "NOK", "SEK", "MXN", "ZAR", "TRY",
                    "INR", "BRL", "RUB", "NGN"}
        assert {c.value for c in Currency} == expected

    def test_currency_is_str_enum(self):
        assert isinstance(Currency.USD, str)
        assert Currency.USD == "USD"

    def test_currency_usd_value(self):
        assert Currency.USD.value == "USD"

    def test_currency_eur_value(self):
        assert Currency.EUR.value == "EUR"

    def test_currency_gbp_value(self):
        assert Currency.GBP.value == "GBP"


class TestCurrencyRegistry:
    def test_registry_covers_all_currencies(self):
        for currency in Currency:
            assert currency in CURRENCY_REGISTRY, f"Missing: {currency}"

    def test_registry_size_matches_enum(self):
        assert len(CURRENCY_REGISTRY) == len(Currency)

    def test_usd_metadata_iso_code(self):
        meta = CURRENCY_REGISTRY[Currency.USD]
        assert meta.iso_code == "USD"

    def test_usd_metadata_display_name(self):
        meta = CURRENCY_REGISTRY[Currency.USD]
        assert meta.display_name == "US Dollar"

    def test_usd_metadata_symbol(self):
        meta = CURRENCY_REGISTRY[Currency.USD]
        assert meta.symbol == "$"

    def test_usd_is_reserve(self):
        assert CURRENCY_REGISTRY[Currency.USD].is_reserve is True

    def test_usd_region_is_north_america(self):
        assert CURRENCY_REGISTRY[Currency.USD].region == Region.NORTH_AMERICA

    def test_usd_is_major(self):
        assert CURRENCY_REGISTRY[Currency.USD].classification == CurrencyClassification.MAJOR

    def test_eur_is_reserve(self):
        assert CURRENCY_REGISTRY[Currency.EUR].is_reserve is True

    def test_gbp_is_reserve(self):
        assert CURRENCY_REGISTRY[Currency.GBP].is_reserve is True

    def test_jpy_is_reserve(self):
        assert CURRENCY_REGISTRY[Currency.JPY].is_reserve is True

    def test_chf_is_reserve(self):
        assert CURRENCY_REGISTRY[Currency.CHF].is_reserve is True

    def test_cad_is_petrocurrency(self):
        assert CURRENCY_REGISTRY[Currency.CAD].is_petrocurrency is True

    def test_nok_is_petrocurrency(self):
        assert CURRENCY_REGISTRY[Currency.NOK].is_petrocurrency is True

    def test_ngn_is_petrocurrency(self):
        assert CURRENCY_REGISTRY[Currency.NGN].is_petrocurrency is True

    def test_jpy_decimal_places_is_zero(self):
        assert CURRENCY_REGISTRY[Currency.JPY].decimal_places == 0

    def test_metadata_is_immutable(self):
        meta = CURRENCY_REGISTRY[Currency.USD]
        with pytest.raises(Exception):  # pydantic ValidationError or AttributeError
            meta.iso_code = "XXX"

    def test_all_iso_codes_are_3_chars(self):
        for currency, meta in CURRENCY_REGISTRY.items():
            assert len(meta.iso_code) == 3, f"ISO code wrong for {currency}"

    def test_all_symbols_non_empty(self):
        for currency, meta in CURRENCY_REGISTRY.items():
            assert meta.symbol, f"Empty symbol for {currency}"

    def test_all_display_names_non_empty(self):
        for currency, meta in CURRENCY_REGISTRY.items():
            assert meta.display_name, f"Empty display name for {currency}"


class TestCurrencyLookupHelpers:
    def test_get_currency_metadata_returns_correct_type(self):
        meta = get_currency_metadata(Currency.EUR)
        assert isinstance(meta, CurrencyMetadata)

    def test_get_currency_metadata_usd(self):
        meta = get_currency_metadata(Currency.USD)
        assert meta.currency == Currency.USD

    def test_get_reserve_currencies_contains_usd(self):
        reserves = get_reserve_currencies()
        assert Currency.USD in reserves

    def test_get_reserve_currencies_contains_eur(self):
        assert Currency.EUR in get_reserve_currencies()

    def test_get_reserve_currencies_contains_gbp(self):
        assert Currency.GBP in get_reserve_currencies()

    def test_get_reserve_currencies_count(self):
        reserves = get_reserve_currencies()
        assert len(reserves) >= 5

    def test_get_petrocurrencies_contains_cad(self):
        petros = get_petrocurrencies()
        assert Currency.CAD in petros

    def test_get_petrocurrencies_contains_nok(self):
        assert Currency.NOK in get_petrocurrencies()

    def test_get_petrocurrencies_contains_ngn(self):
        assert Currency.NGN in get_petrocurrencies()

    def test_get_safe_haven_currencies(self):
        havens = get_safe_haven_currencies()
        assert Currency.USD in havens
        assert Currency.CHF in havens
        assert Currency.JPY in havens

    def test_get_major_currencies_contains_g10(self):
        majors = get_major_currencies()
        for ccy in [Currency.USD, Currency.EUR, Currency.GBP, Currency.JPY,
                    Currency.CHF, Currency.CAD, Currency.AUD, Currency.NZD]:
            assert ccy in majors

    def test_get_major_currencies_does_not_include_exotic(self):
        majors = get_major_currencies()
        assert Currency.NGN not in majors
        assert Currency.TRY not in majors


class TestCurrencyExceptions:
    def test_unknown_currency_error_message(self):
        err = UnknownCurrencyError("XYZ")
        assert "XYZ" in str(err)
        assert err.code == "XYZ"
