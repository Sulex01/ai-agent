"""Tests for relationships.py — RelationshipModel, RelationshipKey, registry, helpers."""

from __future__ import annotations

import pytest

from core.domain.enums import (
    AssetClass,
    CorrelationDirection,
    CorrelationStrength,
    SentimentBias,
)
from core.domain.relationships import (
    RELATIONSHIP_REGISTRY,
    RelationshipKey,
    RelationshipModel,
    get_inverse_relationships,
    get_relationship,
    get_relationships_for_asset,
    get_safe_haven_relationships,
)


class TestRelationshipKey:
    def test_key_hash_equality(self):
        k1 = RelationshipKey("GOLD", "USD")
        k2 = RelationshipKey("GOLD", "USD")
        assert k1 == k2
        assert hash(k1) == hash(k2)

    def test_key_is_ordered(self):
        k1 = RelationshipKey("A", "B")
        k2 = RelationshipKey("B", "A")
        assert k1 != k2

    def test_key_usable_as_dict_key(self):
        d: dict[RelationshipKey, str] = {}
        k = RelationshipKey("X", "Y")
        d[k] = "value"
        assert d[RelationshipKey("X", "Y")] == "value"

    def test_key_repr(self):
        k = RelationshipKey("GOLD", "USD")
        assert "GOLD" in repr(k)
        assert "USD" in repr(k)

    def test_key_not_equal_to_non_key(self):
        k = RelationshipKey("GOLD", "USD")
        assert k != ("GOLD", "USD")


class TestRelationshipRegistry:
    def test_registry_non_empty(self):
        assert len(RELATIONSHIP_REGISTRY) >= 15

    def test_gold_usd_in_registry(self):
        assert RelationshipKey("GOLD", "USD") in RELATIONSHIP_REGISTRY

    def test_real_yield_gold_in_registry(self):
        assert RelationshipKey("REAL_YIELD", "GOLD") in RELATIONSHIP_REGISTRY

    def test_oil_wti_cad_in_registry(self):
        assert RelationshipKey("OIL_WTI", "CAD") in RELATIONSHIP_REGISTRY

    def test_vix_sp500_in_registry(self):
        assert RelationshipKey("VIX", "SP500") in RELATIONSHIP_REGISTRY

    def test_risk_off_jpy_in_registry(self):
        assert RelationshipKey("RISK_OFF", "JPY") in RELATIONSHIP_REGISTRY

    def test_risk_off_chf_in_registry(self):
        assert RelationshipKey("RISK_OFF", "CHF") in RELATIONSHIP_REGISTRY

    def test_risk_off_gold_in_registry(self):
        assert RelationshipKey("RISK_OFF", "GOLD") in RELATIONSHIP_REGISTRY

    def test_carry_trade_in_registry(self):
        assert RelationshipKey("RATE_DIFFERENTIAL_USD_JPY", "USDJPY") in RELATIONSHIP_REGISTRY


class TestRelationshipModel:
    def test_gold_usd_is_inverse(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("GOLD", "USD")]
        assert rel.direction == CorrelationDirection.INVERSE

    def test_gold_usd_is_strong(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("GOLD", "USD")]
        assert rel.correlation_strength == CorrelationStrength.STRONG

    def test_real_yield_gold_is_very_strong(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("REAL_YIELD", "GOLD")]
        assert rel.correlation_strength == CorrelationStrength.VERY_STRONG

    def test_real_yield_gold_is_inverse(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("REAL_YIELD", "GOLD")]
        assert rel.direction == CorrelationDirection.INVERSE

    def test_oil_wti_cad_is_positive(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("OIL_WTI", "CAD")]
        assert rel.direction == CorrelationDirection.POSITIVE

    def test_oil_brent_nok_is_positive(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("OIL_BRENT", "NOK")]
        assert rel.direction == CorrelationDirection.POSITIVE

    def test_vix_sp500_is_inverse(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("VIX", "SP500")]
        assert rel.direction == CorrelationDirection.INVERSE

    def test_vix_sp500_is_very_strong(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("VIX", "SP500")]
        assert rel.correlation_strength == CorrelationStrength.VERY_STRONG

    def test_risk_off_jpy_sentiment(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("RISK_OFF", "JPY")]
        assert rel.sentiment_context == SentimentBias.RISK_OFF

    def test_risk_off_chf_sentiment(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("RISK_OFF", "CHF")]
        assert rel.sentiment_context == SentimentBias.RISK_OFF

    def test_all_relationships_have_non_empty_mechanism(self):
        for key, rel in RELATIONSHIP_REGISTRY.items():
            assert rel.mechanism, f"Empty mechanism for {key}"

    def test_relationship_is_immutable(self):
        rel = RELATIONSHIP_REGISTRY[RelationshipKey("GOLD", "USD")]
        with pytest.raises(Exception):
            rel.direction = CorrelationDirection.POSITIVE

    def test_all_source_asset_classes_set(self):
        for key, rel in RELATIONSHIP_REGISTRY.items():
            assert rel.source_class in AssetClass

    def test_all_target_asset_classes_set(self):
        for key, rel in RELATIONSHIP_REGISTRY.items():
            assert rel.target_class in AssetClass


class TestRelationshipHelpers:
    def test_get_relationship_gold_usd(self):
        rel = get_relationship("GOLD", "USD")
        assert rel is not None
        assert rel.direction == CorrelationDirection.INVERSE

    def test_get_relationship_returns_none_for_unknown(self):
        rel = get_relationship("FAKE_ASSET", "ANOTHER_FAKE")
        assert rel is None

    def test_get_relationships_for_asset_gold(self):
        gold_rels = get_relationships_for_asset("GOLD")
        assert len(gold_rels) >= 1  # GOLD→USD is a source relationship

    def test_get_relationships_for_asset_oil_wti(self):
        oil_rels = get_relationships_for_asset("OIL_WTI")
        assert len(oil_rels) >= 2  # OIL_WTI → CAD and OIL_WTI → USD

    def test_get_relationships_for_asset_risk_off(self):
        risk_off_rels = get_relationships_for_asset("RISK_OFF")
        assert len(risk_off_rels) >= 3  # JPY, CHF, GOLD

    def test_get_safe_haven_relationships_non_empty(self):
        havens = get_safe_haven_relationships()
        assert len(havens) >= 3

    def test_get_safe_haven_relationships_all_risk_off(self):
        for rel in get_safe_haven_relationships():
            assert rel.sentiment_context == SentimentBias.RISK_OFF

    def test_get_inverse_relationships_non_empty(self):
        inverse = get_inverse_relationships()
        assert len(inverse) >= 3

    def test_get_inverse_relationships_all_inverse(self):
        for rel in get_inverse_relationships():
            assert rel.direction == CorrelationDirection.INVERSE

    def test_gold_usd_in_inverse_relationships(self):
        inverse = get_inverse_relationships()
        sources = [r.source_asset for r in inverse]
        assert "GOLD" in sources

    def test_vix_in_inverse_relationships(self):
        inverse = get_inverse_relationships()
        sources = [r.source_asset for r in inverse]
        assert "VIX" in sources
