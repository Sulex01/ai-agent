"""Domain integrity tests — cross-module consistency validation.

These tests verify that the ontology is internally consistent:
- Every registry entry references valid enum members
- Cross-module mappings are bidirectionally coherent
- All asset and bond registries are complete
- All risk events are properly catalogued
- Public __init__.py exports are importable
"""

from __future__ import annotations

import pytest

from core.domain import (
    # Public API surface test
    Currency, CentralBank, Country, EconomicIndicator,
    Commodity, EquityIndex, CryptoAsset, GovernmentBond,
    CURRENCY_REGISTRY, CENTRAL_BANK_REGISTRY, COUNTRY_REGISTRY,
    INDICATOR_REGISTRY, COMMODITY_REGISTRY, EQUITY_INDEX_REGISTRY,
    CRYPTO_REGISTRY, BOND_REGISTRY, RELATIONSHIP_REGISTRY,
    REGIME_REGISTRY, RISK_EVENT_REGISTRY, SESSION_REGISTRY,
    get_reserve_currencies, get_petrocurrencies, get_safe_haven_currencies,
    get_g10_central_banks, get_g10_countries,
    get_tier1_indicators, get_benchmark_bonds, get_safe_haven_bonds,
    RelationshipKey, MarketRegime, RiskEventType, TradingSession,
    get_risk_event_metadata, get_systemic_risk_events,
)
from core.domain.asset_classes import COMMODITY_REGISTRY, EQUITY_INDEX_REGISTRY, CRYPTO_REGISTRY
from core.domain.bond_markets import BOND_REGISTRY
from core.domain.enums import RiskSeverityLevel


class TestPublicAPIImportable:
    """All names exported in __init__.py must be importable."""

    def test_currency_importable(self):
        assert Currency.USD is not None

    def test_central_bank_importable(self):
        assert CentralBank.FED is not None

    def test_country_importable(self):
        assert Country.US is not None

    def test_indicator_importable(self):
        assert EconomicIndicator.NFP is not None

    def test_commodity_importable(self):
        assert Commodity.GOLD is not None

    def test_equity_index_importable(self):
        assert EquityIndex.SP500 is not None

    def test_crypto_importable(self):
        assert CryptoAsset.BTC is not None

    def test_government_bond_importable(self):
        assert GovernmentBond.US_10Y is not None

    def test_relationship_key_importable(self):
        key = RelationshipKey("GOLD", "USD")
        assert key is not None

    def test_market_regime_importable(self):
        assert MarketRegime.RISK_ON is not None

    def test_risk_event_type_importable(self):
        assert RiskEventType.WAR is not None


class TestCurrencyRegistryIntegrity:
    def test_every_currency_in_registry(self):
        for ccy in Currency:
            assert ccy in CURRENCY_REGISTRY

    def test_every_registry_entry_references_valid_currency(self):
        for key in CURRENCY_REGISTRY:
            assert key in Currency

    def test_reserve_currencies_are_all_in_registry(self):
        for ccy in get_reserve_currencies():
            assert ccy in CURRENCY_REGISTRY

    def test_petrocurrencies_are_all_in_registry(self):
        for ccy in get_petrocurrencies():
            assert ccy in CURRENCY_REGISTRY


class TestCentralBankRegistryIntegrity:
    def test_every_bank_in_registry(self):
        for bank in CentralBank:
            assert bank in CENTRAL_BANK_REGISTRY

    def test_every_registry_currency_is_valid(self):
        for bank, meta in CENTRAL_BANK_REGISTRY.items():
            assert meta.primary_currency in Currency, (
                f"{bank} has invalid currency {meta.primary_currency}"
            )

    def test_g10_banks_all_in_registry(self):
        for bank in get_g10_central_banks():
            assert bank in CENTRAL_BANK_REGISTRY


class TestCountryRegistryIntegrity:
    def test_every_country_in_registry(self):
        for country in Country:
            assert country in COUNTRY_REGISTRY

    def test_every_registry_currency_is_valid(self):
        for country, meta in COUNTRY_REGISTRY.items():
            assert meta.currency in Currency, (
                f"{country} has invalid currency {meta.currency}"
            )

    def test_every_registry_central_bank_is_valid(self):
        for country, meta in COUNTRY_REGISTRY.items():
            assert meta.central_bank in CentralBank, (
                f"{country} has invalid central bank {meta.central_bank}"
            )

    def test_g10_countries_all_in_registry(self):
        for country in get_g10_countries():
            assert country in COUNTRY_REGISTRY


class TestIndicatorRegistryIntegrity:
    def test_every_indicator_in_registry(self):
        for ind in EconomicIndicator:
            assert ind in INDICATOR_REGISTRY

    def test_every_registry_currency_is_valid(self):
        for ind, meta in INDICATOR_REGISTRY.items():
            assert meta.primary_currency in Currency

    def test_tier1_indicators_have_critical_or_high_impact(self):
        from core.domain.enums import IndicatorImportance, MarketImpactLevel
        for ind, meta in INDICATOR_REGISTRY.items():
            if meta.importance == IndicatorImportance.TIER_1:
                assert meta.typical_market_impact in (
                    MarketImpactLevel.CRITICAL, MarketImpactLevel.HIGH
                ), f"{ind} is TIER_1 but has {meta.typical_market_impact} impact"


class TestAssetRegistryIntegrity:
    def test_every_commodity_in_registry(self):
        for c in Commodity:
            assert c in COMMODITY_REGISTRY

    def test_every_equity_index_in_registry(self):
        for idx in EquityIndex:
            assert idx in EQUITY_INDEX_REGISTRY

    def test_every_crypto_in_registry(self):
        for crypto in CryptoAsset:
            assert crypto in CRYPTO_REGISTRY

    def test_all_commodity_pricing_currencies_valid(self):
        for c, meta in COMMODITY_REGISTRY.items():
            assert meta.pricing_currency in Currency

    def test_all_equity_index_pricing_currencies_valid(self):
        for idx, meta in EQUITY_INDEX_REGISTRY.items():
            assert meta.pricing_currency in Currency

    def test_stablecoins_are_pegged(self):
        from core.domain.asset_classes import CryptoAsset, CRYPTO_REGISTRY
        usdt = CRYPTO_REGISTRY[CryptoAsset.USDT]
        usdc = CRYPTO_REGISTRY[CryptoAsset.USDC]
        assert usdt.is_stablecoin is True
        assert usdc.is_stablecoin is True

    def test_btc_is_store_of_value(self):
        from core.domain.asset_classes import CRYPTO_REGISTRY
        assert CRYPTO_REGISTRY[CryptoAsset.BTC].is_store_of_value is True

    def test_vix_is_volatility_index(self):
        vix = EQUITY_INDEX_REGISTRY[EquityIndex.VIX]
        assert vix.is_volatility_index is True


class TestBondRegistryIntegrity:
    def test_every_bond_in_registry(self):
        from core.domain.bond_markets import GovernmentBond as GB
        for bond in GB:
            assert bond in BOND_REGISTRY

    def test_benchmark_bonds_non_empty(self):
        benchmarks = get_benchmark_bonds()
        assert len(benchmarks) >= 5

    def test_us_10y_is_benchmark(self):
        assert GovernmentBond.US_10Y in get_benchmark_bonds()

    def test_de_10y_is_benchmark(self):
        assert GovernmentBond.DE_10Y in get_benchmark_bonds()

    def test_safe_haven_bonds_non_empty(self):
        havens = get_safe_haven_bonds()
        assert len(havens) >= 4

    def test_us_10y_is_safe_haven(self):
        assert GovernmentBond.US_10Y in get_safe_haven_bonds()

    def test_all_bond_currencies_valid(self):
        for bond, meta in BOND_REGISTRY.items():
            assert meta.currency in Currency


class TestRegimeRegistryIntegrity:
    def test_all_10_regimes_in_registry(self):
        for regime in MarketRegime:
            assert regime in REGIME_REGISTRY, f"Missing regime: {regime}"

    def test_all_regimes_have_bullish_assets(self):
        for regime, meta in REGIME_REGISTRY.items():
            assert len(meta.bullish_assets) > 0, f"{regime} has no bullish assets"

    def test_all_regimes_have_bearish_assets(self):
        for regime, meta in REGIME_REGISTRY.items():
            assert len(meta.bearish_assets) > 0, f"{regime} has no bearish assets"

    def test_all_regimes_have_descriptions(self):
        for regime, meta in REGIME_REGISTRY.items():
            assert meta.description, f"{regime} has no description"

    def test_risk_on_includes_equities_as_bullish(self):
        meta = REGIME_REGISTRY[MarketRegime.RISK_ON]
        assert any("Equit" in a or "equit" in a for a in meta.bullish_assets)

    def test_risk_off_includes_gold_as_bullish(self):
        meta = REGIME_REGISTRY[MarketRegime.RISK_OFF]
        assert any("Gold" in a or "gold" in a for a in meta.bullish_assets)


class TestRiskEventRegistryIntegrity:
    def test_all_12_risk_event_types_in_registry(self):
        for event_type in RiskEventType:
            assert event_type in RISK_EVENT_REGISTRY, f"Missing: {event_type}"

    def test_systemic_events_non_empty(self):
        systemic = get_systemic_risk_events()
        assert len(systemic) >= 3

    def test_war_is_systemic(self):
        assert RiskEventType.WAR in get_systemic_risk_events()

    def test_pandemic_is_systemic(self):
        assert RiskEventType.PANDEMIC in get_systemic_risk_events()

    def test_all_events_have_bullish_assets(self):
        for event_type, meta in RISK_EVENT_REGISTRY.items():
            assert len(meta.bullish_assets) > 0, f"{event_type} has no bullish assets"

    def test_all_events_have_historical_examples(self):
        for event_type, meta in RISK_EVENT_REGISTRY.items():
            assert len(meta.historical_examples) > 0, f"{event_type} has no examples"

    def test_get_risk_event_metadata_war(self):
        meta = get_risk_event_metadata(RiskEventType.WAR)
        assert meta.severity == RiskSeverityLevel.SYSTEMIC


class TestSessionRegistryIntegrity:
    def test_all_5_sessions_in_registry(self):
        for session in TradingSession:
            assert session in SESSION_REGISTRY, f"Missing session: {session}"

    def test_all_sessions_have_open_utc(self):
        for session, meta in SESSION_REGISTRY.items():
            assert meta.open_utc, f"{session} has no open_utc"

    def test_all_sessions_have_primary_pairs(self):
        for session, meta in SESSION_REGISTRY.items():
            assert len(meta.primary_pairs) > 0, f"{session} has no primary pairs"

    def test_london_is_ultra_liquid(self):
        from core.domain.enums import LiquidityTier
        london = SESSION_REGISTRY[TradingSession.LONDON]
        assert london.liquidity_tier == LiquidityTier.ULTRA_LIQUID

    def test_new_york_is_ultra_liquid(self):
        from core.domain.enums import LiquidityTier
        ny = SESSION_REGISTRY[TradingSession.NEW_YORK]
        assert ny.liquidity_tier == LiquidityTier.ULTRA_LIQUID

    def test_overlap_is_ultra_liquid(self):
        from core.domain.enums import LiquidityTier
        overlap = SESSION_REGISTRY[TradingSession.OVERLAP]
        assert overlap.liquidity_tier == LiquidityTier.ULTRA_LIQUID


class TestRelationshipRegistryIntegrity:
    def test_all_relationships_have_valid_directions(self):
        from core.domain.enums import CorrelationDirection
        for key, rel in RELATIONSHIP_REGISTRY.items():
            assert rel.direction in CorrelationDirection

    def test_all_relationships_have_valid_strengths(self):
        from core.domain.enums import CorrelationStrength
        for key, rel in RELATIONSHIP_REGISTRY.items():
            assert rel.correlation_strength in CorrelationStrength

    def test_no_self_relationships(self):
        for key in RELATIONSHIP_REGISTRY:
            assert key.source != key.target, (
                f"Self-relationship detected: {key.source} → {key.target}"
            )


class TestExceptions:
    def test_domain_error_base_class(self):
        from core.domain.exceptions import DomainError, UnknownCurrencyError
        err = UnknownCurrencyError("XYZ")
        assert isinstance(err, DomainError)
        assert isinstance(err, Exception)

    def test_invalid_relationship_error_fields(self):
        from core.domain.exceptions import InvalidRelationshipError
        err = InvalidRelationshipError("A", "B", "circular")
        assert err.source == "A"
        assert err.target == "B"
        assert err.reason == "circular"

    def test_domain_validation_error_fields(self):
        from core.domain.exceptions import DomainValidationError
        err = DomainValidationError("CurrencyModel", "iso_code", "must be 3 chars")
        assert err.model == "CurrencyModel"
        assert err.field == "iso_code"

    def test_unknown_asset_error(self):
        from core.domain.exceptions import UnknownAssetError
        err = UnknownAssetError("FAKE_TICKER")
        assert "FAKE_TICKER" in str(err)
