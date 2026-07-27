"""Tests for composite domain models — CurrencyModel, IndicatorModel, etc."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

import pytest

from core.domain.asset_classes import Commodity
from core.domain.central_banks import CentralBank
from core.domain.countries import Country
from core.domain.currencies import Currency
from core.domain.economic_indicators import EconomicIndicator
from core.domain.enums import (
    EconomicCyclePhase,
    MarketImpactLevel,
    MarketRegime,
    PolicyStance,
    RiskSeverityLevel,
)
from core.domain.models import (
    CentralBankModel,
    CommodityModel,
    CountryModel,
    CurrencyModel,
    IndicatorModel,
    RiskEventInstanceModel,
)


class TestCurrencyModel:
    def test_construction_minimal(self):
        model = CurrencyModel(currency=Currency.USD)
        assert model.currency == Currency.USD

    def test_spot_rate_optional(self):
        model = CurrencyModel(currency=Currency.EUR)
        assert model.spot_rate_vs_usd is None

    def test_with_spot_rate(self):
        model = CurrencyModel(currency=Currency.GBP, spot_rate_vs_usd=1.2650)
        assert model.spot_rate_vs_usd == pytest.approx(1.265)

    def test_strength_score_bounds(self):
        model = CurrencyModel(currency=Currency.JPY, strength_score=72.5)
        assert model.strength_score == pytest.approx(72.5)

    def test_strength_score_upper_bound(self):
        with pytest.raises(Exception):
            CurrencyModel(currency=Currency.USD, strength_score=101.0)

    def test_strength_score_lower_bound(self):
        with pytest.raises(Exception):
            CurrencyModel(currency=Currency.USD, strength_score=-1.0)

    def test_is_safe_haven_default_false(self):
        model = CurrencyModel(currency=Currency.AUD)
        assert model.is_safe_haven is False

    def test_is_immutable(self):
        model = CurrencyModel(currency=Currency.USD)
        with pytest.raises(Exception):
            model.currency = Currency.EUR


class TestCountryModel:
    def test_construction_minimal(self):
        model = CountryModel(country=Country.US)
        assert model.country == Country.US

    def test_current_policy_stance_optional(self):
        model = CountryModel(country=Country.JP)
        assert model.current_policy_stance is None

    def test_with_policy_stance(self):
        model = CountryModel(country=Country.US, current_policy_stance=PolicyStance.HAWKISH)
        assert model.current_policy_stance == PolicyStance.HAWKISH

    def test_with_cycle_phase(self):
        model = CountryModel(country=Country.US, current_cycle_phase=EconomicCyclePhase.EXPANSION)
        assert model.current_cycle_phase == EconomicCyclePhase.EXPANSION

    def test_with_regime(self):
        model = CountryModel(country=Country.US, current_regime=MarketRegime.RISK_ON)
        assert model.current_regime == MarketRegime.RISK_ON

    def test_is_immutable(self):
        model = CountryModel(country=Country.US)
        with pytest.raises(Exception):
            model.country = Country.JP


class TestCentralBankModel:
    def test_construction(self):
        model = CentralBankModel(
            central_bank=CentralBank.FED,
            current_stance=PolicyStance.HAWKISH,
            effective_rate=5.25,
        )
        assert model.central_bank == CentralBank.FED
        assert model.current_stance == PolicyStance.HAWKISH
        assert model.effective_rate == pytest.approx(5.25)

    def test_rate_bias_default_empty(self):
        model = CentralBankModel(
            central_bank=CentralBank.ECB,
            current_stance=PolicyStance.NEUTRAL,
        )
        assert model.rate_bias == ""

    def test_last_updated_is_utc_aware(self):
        model = CentralBankModel(
            central_bank=CentralBank.BOE,
            current_stance=PolicyStance.DOVISH,
        )
        assert model.last_updated.tzinfo is not None

    def test_next_meeting_date_optional(self):
        model = CentralBankModel(
            central_bank=CentralBank.BOJ,
            current_stance=PolicyStance.DOVISH,
        )
        assert model.next_meeting_date is None


class TestIndicatorModel:
    def test_construction(self):
        model = IndicatorModel(
            indicator=EconomicIndicator.NFP,
            country_code="US",
            actual=225.0,
            forecast=200.0,
            previous=180.0,
        )
        assert model.indicator == EconomicIndicator.NFP
        assert model.actual == pytest.approx(225.0)

    def test_surprise_magnitude_beat(self):
        model = IndicatorModel(
            indicator=EconomicIndicator.NFP,
            country_code="US",
            actual=225.0,
            forecast=200.0,
        )
        assert model.surprise_magnitude == pytest.approx(25.0)

    def test_surprise_magnitude_miss(self):
        model = IndicatorModel(
            indicator=EconomicIndicator.CPI,
            country_code="US",
            actual=2.9,
            forecast=3.1,
        )
        assert model.surprise_magnitude == pytest.approx(-0.2)

    def test_surprise_magnitude_none_when_no_actual(self):
        model = IndicatorModel(
            indicator=EconomicIndicator.GDP,
            country_code="US",
        )
        assert model.surprise_magnitude is None

    def test_surprise_magnitude_none_when_no_forecast(self):
        model = IndicatorModel(
            indicator=EconomicIndicator.RETAIL_SALES,
            country_code="US",
            actual=0.5,
        )
        assert model.surprise_magnitude is None

    def test_country_code_must_be_2_chars(self):
        with pytest.raises(Exception):
            IndicatorModel(indicator=EconomicIndicator.CPI, country_code="USA")

    def test_is_immutable(self):
        model = IndicatorModel(
            indicator=EconomicIndicator.NFP,
            country_code="US",
        )
        with pytest.raises(Exception):
            model.indicator = EconomicIndicator.CPI

    def test_impact_default_medium(self):
        model = IndicatorModel(indicator=EconomicIndicator.HOUSING_STARTS, country_code="US")
        assert model.impact == MarketImpactLevel.MEDIUM


class TestCommodityModel:
    def test_construction_minimal(self):
        model = CommodityModel(commodity=Commodity.GOLD)
        assert model.commodity == Commodity.GOLD

    def test_with_price(self):
        model = CommodityModel(commodity=Commodity.GOLD, price=2350.50)
        assert model.price == pytest.approx(2350.50)

    def test_pricing_currency_default_usd(self):
        model = CommodityModel(commodity=Commodity.OIL_WTI)
        assert model.pricing_currency == Currency.USD

    def test_is_immutable(self):
        model = CommodityModel(commodity=Commodity.SILVER)
        with pytest.raises(Exception):
            model.commodity = Commodity.GOLD


class TestRiskEventInstanceModel:
    def test_construction(self):
        model = RiskEventInstanceModel(
            title="SVB Bank Failure",
            severity=RiskSeverityLevel.CRITICAL,
        )
        assert model.title == "SVB Bank Failure"
        assert model.severity == RiskSeverityLevel.CRITICAL

    def test_event_id_is_uuid(self):
        model = RiskEventInstanceModel(
            title="Test Event",
            severity=RiskSeverityLevel.LOW,
        )
        assert isinstance(model.event_id, UUID)

    def test_is_active_default_true(self):
        model = RiskEventInstanceModel(
            title="Active Event",
            severity=RiskSeverityLevel.HIGH,
        )
        assert model.is_active is True

    def test_is_resolved_when_resolved_at_set(self):
        model = RiskEventInstanceModel(
            title="Resolved Event",
            severity=RiskSeverityLevel.MEDIUM,
            resolved_at=datetime.now(timezone.utc),
        )
        assert model.is_resolved is True

    def test_is_not_resolved_when_resolved_at_none(self):
        model = RiskEventInstanceModel(
            title="Ongoing Event",
            severity=RiskSeverityLevel.HIGH,
        )
        assert model.is_resolved is False

    def test_created_at_is_utc(self):
        model = RiskEventInstanceModel(
            title="UTC Test",
            severity=RiskSeverityLevel.LOW,
        )
        assert model.created_at.tzinfo is not None

    def test_impacted_currencies_list(self):
        model = RiskEventInstanceModel(
            title="FX Event",
            severity=RiskSeverityLevel.HIGH,
            impacted_currencies=[Currency.USD, Currency.EUR],
        )
        assert Currency.USD in model.impacted_currencies

    def test_title_min_length_enforced(self):
        with pytest.raises(Exception):
            RiskEventInstanceModel(title="AB", severity=RiskSeverityLevel.LOW)
