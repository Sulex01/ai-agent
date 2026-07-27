"""Tests for central_banks.py — CentralBank enum, metadata, registry, helpers."""

from __future__ import annotations

import pytest

from core.domain.central_banks import (
    CentralBank,
    CentralBankMetadata,
    CENTRAL_BANK_REGISTRY,
    get_central_bank_for_currency,
    get_central_bank_metadata,
    get_g10_central_banks,
)
from core.domain.currencies import Currency
from core.domain.enums import PolicyFrequency
from core.domain.exceptions import UnknownCentralBankError


class TestCentralBankEnum:
    def test_all_16_banks_present(self):
        expected = {
            "FED", "ECB", "BOE", "BOJ", "SNB", "RBA", "RBNZ", "BOC",
            "PBOC", "NORGES", "RIKSBANK", "RBI", "SARB", "CBRT", "HKMA", "MAS",
        }
        assert {b.value for b in CentralBank} == expected

    def test_central_bank_is_str_enum(self):
        assert isinstance(CentralBank.FED, str)
        assert CentralBank.FED == "FED"

    def test_ecb_value(self):
        assert CentralBank.ECB.value == "ECB"


class TestCentralBankRegistry:
    def test_registry_covers_all_banks(self):
        for bank in CentralBank:
            assert bank in CENTRAL_BANK_REGISTRY, f"Missing: {bank}"

    def test_registry_size_matches_enum(self):
        assert len(CENTRAL_BANK_REGISTRY) == len(CentralBank)

    def test_fed_official_name(self):
        meta = CENTRAL_BANK_REGISTRY[CentralBank.FED]
        assert meta.official_name == "Federal Reserve System"

    def test_fed_short_name(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.FED].short_name == "Fed"

    def test_fed_primary_currency_is_usd(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.FED].primary_currency == Currency.USD

    def test_ecb_primary_currency_is_eur(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.ECB].primary_currency == Currency.EUR

    def test_boe_primary_currency_is_gbp(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.BOE].primary_currency == Currency.GBP

    def test_boj_primary_currency_is_jpy(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.BOJ].primary_currency == Currency.JPY

    def test_snb_meets_quarterly(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.SNB].policy_frequency == PolicyFrequency.QUARTERLY

    def test_fed_meets_bimonthly(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.FED].policy_frequency == PolicyFrequency.BIMONTHLY

    def test_riksbank_is_oldest_central_bank(self):
        riksbank = CENTRAL_BANK_REGISTRY[CentralBank.RIKSBANK]
        assert riksbank.founded_year == 1668

    def test_fed_founded_year(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.FED].founded_year == 1913

    def test_boe_is_oldest_in_operation(self):
        assert CENTRAL_BANK_REGISTRY[CentralBank.BOE].founded_year == 1694

    def test_all_official_names_non_empty(self):
        for bank, meta in CENTRAL_BANK_REGISTRY.items():
            assert meta.official_name, f"Empty official name for {bank}"

    def test_all_short_names_non_empty(self):
        for bank, meta in CENTRAL_BANK_REGISTRY.items():
            assert meta.short_name, f"Empty short name for {bank}"

    def test_all_iso_country_codes_valid_length(self):
        for bank, meta in CENTRAL_BANK_REGISTRY.items():
            assert 2 <= len(meta.iso_country_code) <= 3, f"Bad ISO code for {bank}"

    def test_metadata_is_immutable(self):
        meta = CENTRAL_BANK_REGISTRY[CentralBank.FED]
        with pytest.raises(Exception):
            meta.official_name = "Changed"


class TestCentralBankHelpers:
    def test_get_central_bank_metadata_returns_correct_type(self):
        meta = get_central_bank_metadata(CentralBank.ECB)
        assert isinstance(meta, CentralBankMetadata)

    def test_get_central_bank_metadata_fed(self):
        meta = get_central_bank_metadata(CentralBank.FED)
        assert meta.central_bank == CentralBank.FED

    def test_get_central_bank_for_currency_usd_returns_fed(self):
        bank = get_central_bank_for_currency(Currency.USD)
        assert bank == CentralBank.FED

    def test_get_central_bank_for_currency_eur_returns_ecb(self):
        assert get_central_bank_for_currency(Currency.EUR) == CentralBank.ECB

    def test_get_central_bank_for_currency_gbp_returns_boe(self):
        assert get_central_bank_for_currency(Currency.GBP) == CentralBank.BOE

    def test_get_central_bank_for_currency_jpy_returns_boj(self):
        assert get_central_bank_for_currency(Currency.JPY) == CentralBank.BOJ

    def test_get_central_bank_for_currency_nok_returns_norges(self):
        assert get_central_bank_for_currency(Currency.NOK) == CentralBank.NORGES

    def test_get_g10_central_banks_returns_8(self):
        g10 = get_g10_central_banks()
        assert len(g10) == 8

    def test_get_g10_central_banks_contains_fed(self):
        assert CentralBank.FED in get_g10_central_banks()

    def test_get_g10_central_banks_contains_ecb(self):
        assert CentralBank.ECB in get_g10_central_banks()

    def test_get_g10_central_banks_contains_boj(self):
        assert CentralBank.BOJ in get_g10_central_banks()

    def test_unknown_central_bank_error(self):
        err = UnknownCentralBankError("FAKE_CB")
        assert "FAKE_CB" in str(err)
        assert err.identifier == "FAKE_CB"
