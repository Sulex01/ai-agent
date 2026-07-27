"""Tests for economic_indicators.py — EconomicIndicator enum, metadata, registry, helpers."""

from __future__ import annotations

import pytest

from core.domain.currencies import Currency
from core.domain.economic_indicators import (
    EconomicIndicator,
    IndicatorMetadata,
    INDICATOR_REGISTRY,
    get_indicator_metadata,
    get_indicators_by_category,
    get_indicators_by_currency,
    get_tier1_indicators,
)
from core.domain.enums import (
    IndicatorCategory,
    IndicatorImportance,
    LeadLagClassification,
    MarketImpactLevel,
)
from core.domain.exceptions import UnknownIndicatorError


class TestEconomicIndicatorEnum:
    def test_38_members_present(self):
        assert len(EconomicIndicator) >= 38

    def test_nfp_value(self):
        assert EconomicIndicator.NFP.value == "NFP"

    def test_cpi_value(self):
        assert EconomicIndicator.CPI.value == "CPI"

    def test_is_str_enum(self):
        assert isinstance(EconomicIndicator.NFP, str)
        assert EconomicIndicator.NFP == "NFP"

    def test_interest_rate_decision_present(self):
        assert EconomicIndicator.INTEREST_RATE_DECISION in EconomicIndicator


class TestIndicatorRegistry:
    def test_registry_covers_all_indicators(self):
        for ind in EconomicIndicator:
            assert ind in INDICATOR_REGISTRY, f"Missing: {ind}"

    def test_nfp_metadata_display_name(self):
        meta = INDICATOR_REGISTRY[EconomicIndicator.NFP]
        assert meta.display_name == "Nonfarm Payrolls"

    def test_nfp_short_name(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.NFP].short_name == "NFP"

    def test_nfp_is_tier1(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.NFP].importance == IndicatorImportance.TIER_1

    def test_nfp_primary_currency_usd(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.NFP].primary_currency == Currency.USD

    def test_nfp_critical_impact(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.NFP].typical_market_impact == MarketImpactLevel.CRITICAL

    def test_nfp_is_employment_category(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.NFP].category == IndicatorCategory.EMPLOYMENT

    def test_cpi_is_inflation_category(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.CPI].category == IndicatorCategory.INFLATION

    def test_cpi_is_lagging(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.CPI].lead_lag == LeadLagClassification.LAGGING

    def test_pmi_manufacturing_is_leading(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.PMI_MANUFACTURING].lead_lag == LeadLagClassification.LEADING

    def test_core_pce_is_tier1(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.CORE_PCE].importance == IndicatorImportance.TIER_1

    def test_interest_rate_decision_critical_impact(self):
        meta = INDICATOR_REGISTRY[EconomicIndicator.INTEREST_RATE_DECISION]
        assert meta.typical_market_impact == MarketImpactLevel.CRITICAL

    def test_interest_rate_decision_is_tier1(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.INTEREST_RATE_DECISION].importance == IndicatorImportance.TIER_1

    def test_housing_starts_is_leading(self):
        meta = INDICATOR_REGISTRY[EconomicIndicator.HOUSING_STARTS]
        assert meta.lead_lag == LeadLagClassification.LEADING

    def test_zew_primary_currency_eur(self):
        assert INDICATOR_REGISTRY[EconomicIndicator.ZEW_SURVEY].primary_currency == Currency.EUR

    def test_all_display_names_non_empty(self):
        for ind, meta in INDICATOR_REGISTRY.items():
            assert meta.display_name, f"Empty display name for {ind}"

    def test_all_have_affected_asset_classes(self):
        # Tier 1 indicators must affect at least 2 asset classes
        tier1 = [ind for ind, m in INDICATOR_REGISTRY.items()
                 if m.importance == IndicatorImportance.TIER_1]
        for ind in tier1:
            meta = INDICATOR_REGISTRY[ind]
            assert len(meta.affected_asset_classes) >= 2, (
                f"{ind} is TIER_1 but affects only {len(meta.affected_asset_classes)} asset classes"
            )

    def test_metadata_is_immutable(self):
        meta = INDICATOR_REGISTRY[EconomicIndicator.NFP]
        with pytest.raises(Exception):
            meta.display_name = "Changed"


class TestIndicatorHelpers:
    def test_get_indicator_metadata_returns_type(self):
        meta = get_indicator_metadata(EconomicIndicator.CPI)
        assert isinstance(meta, IndicatorMetadata)

    def test_get_tier1_indicators_non_empty(self):
        t1 = get_tier1_indicators()
        assert len(t1) > 0

    def test_get_tier1_indicators_contains_nfp(self):
        assert EconomicIndicator.NFP in get_tier1_indicators()

    def test_get_tier1_indicators_contains_cpi(self):
        assert EconomicIndicator.CPI in get_tier1_indicators()

    def test_get_tier1_indicators_contains_core_pce(self):
        assert EconomicIndicator.CORE_PCE in get_tier1_indicators()

    def test_get_tier1_indicators_contains_rate_decision(self):
        assert EconomicIndicator.INTEREST_RATE_DECISION in get_tier1_indicators()

    def test_get_tier1_indicators_contains_fomc_minutes(self):
        assert EconomicIndicator.FOMC_MINUTES in get_tier1_indicators()

    def test_get_indicators_by_currency_usd_contains_nfp(self):
        usd_inds = get_indicators_by_currency(Currency.USD)
        assert EconomicIndicator.NFP in usd_inds

    def test_get_indicators_by_currency_eur_contains_zew(self):
        eur_inds = get_indicators_by_currency(Currency.EUR)
        assert EconomicIndicator.ZEW_SURVEY in eur_inds

    def test_get_indicators_by_category_inflation(self):
        inflation_inds = get_indicators_by_category(IndicatorCategory.INFLATION)
        assert EconomicIndicator.CPI in inflation_inds
        assert EconomicIndicator.CORE_CPI in inflation_inds
        assert EconomicIndicator.PPI in inflation_inds

    def test_get_indicators_by_category_employment(self):
        emp_inds = get_indicators_by_category(IndicatorCategory.EMPLOYMENT)
        assert EconomicIndicator.NFP in emp_inds
        assert EconomicIndicator.UNEMPLOYMENT_RATE in emp_inds
        assert EconomicIndicator.AHE in emp_inds

    def test_get_indicators_by_category_monetary(self):
        mon_inds = get_indicators_by_category(IndicatorCategory.MONETARY)
        assert EconomicIndicator.INTEREST_RATE_DECISION in mon_inds
        assert EconomicIndicator.FOMC_MINUTES in mon_inds

    def test_unknown_indicator_error(self):
        err = UnknownIndicatorError("FAKE_IND")
        assert "FAKE_IND" in str(err)
        assert err.code == "FAKE_IND"
