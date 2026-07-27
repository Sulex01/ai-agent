"""Asset relationship domain — structural inter-market correlations.

These relationships define the canonical cross-asset dependencies that
power the FIOS Correlation Engine.

Every relationship is structural (regime-based) — not statistical.
Statistical correlations are computed dynamically by the Correlation Department.

Usage::

    from core.domain.relationships import RELATIONSHIP_REGISTRY, RelationshipKey

    rel = RELATIONSHIP_REGISTRY[RelationshipKey("GOLD", "USD")]
    print(rel.direction)           # CorrelationDirection.INVERSE
    print(rel.correlation_strength) # CorrelationStrength.STRONG
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from core.domain.enums import (
    AssetClass,
    CorrelationDirection,
    CorrelationStrength,
    MarketRegime,
    SentimentBias,
)


# ---------------------------------------------------------------------------
# RelationshipModel
# ---------------------------------------------------------------------------


class RelationshipModel(BaseModel):
    """Typed model for a structural inter-market relationship.

    Relationships are directional: source → target.
    """

    model_config = ConfigDict(frozen=True)

    source_asset: str = Field(..., description="Source asset (ticker, enum name, or pair).")
    source_class: AssetClass
    target_asset: str = Field(..., description="Target asset.")
    target_class: AssetClass
    direction: CorrelationDirection
    correlation_strength: CorrelationStrength
    sentiment_context: SentimentBias = SentimentBias.NEUTRAL
    active_regimes: list[MarketRegime] = Field(
        default_factory=list,
        description="Regimes where this relationship is most reliable.",
    )
    breaks_in_regimes: list[MarketRegime] = Field(
        default_factory=list,
        description="Regimes where this correlation historically breaks down.",
    )
    mechanism: str = Field(
        default="",
        description="Plain-English explanation of the causal mechanism.",
        max_length=1000,
    )
    historical_reliability: str = Field(
        default="",
        description="Narrative reliability description (e.g. 'Highly reliable pre-2022').",
    )
    notes: str = Field(default="")


# ---------------------------------------------------------------------------
# RelationshipKey — hashable tuple for dict key
# ---------------------------------------------------------------------------


class RelationshipKey:
    """Ordered (source, target) pair used as registry key."""

    def __init__(self, source: str, target: str) -> None:
        self.source = source
        self.target = target

    def __hash__(self) -> int:
        return hash((self.source, self.target))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, RelationshipKey):
            return NotImplemented
        return self.source == other.source and self.target == other.target

    def __repr__(self) -> str:
        return f"RelationshipKey({self.source!r} → {self.target!r})"


# ---------------------------------------------------------------------------
# Relationship Registry — canonical FIOS inter-market map
# ---------------------------------------------------------------------------

RELATIONSHIP_REGISTRY: dict[RelationshipKey, RelationshipModel] = {

    # ── USD relationships ─────────────────────────────────────────────────────

    RelationshipKey("GOLD", "USD"): RelationshipModel(
        source_asset="GOLD", source_class=AssetClass.COMMODITIES,
        target_asset="USD", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.INVERSE,
        correlation_strength=CorrelationStrength.STRONG,
        sentiment_context=SentimentBias.RISK_OFF,
        active_regimes=[MarketRegime.RISK_OFF, MarketRegime.INFLATIONARY, MarketRegime.CRISIS],
        breaks_in_regimes=[MarketRegime.CRISIS],
        mechanism="Gold is priced in USD. A stronger USD raises the opportunity cost of holding "
                  "non-yielding gold, reducing demand.",
        historical_reliability="Highly reliable; breaks temporarily during crisis USD demand.",
    ),

    RelationshipKey("US_10Y_YIELD", "USD"): RelationshipModel(
        source_asset="US_10Y_YIELD", source_class=AssetClass.BONDS,
        target_asset="USD", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        active_regimes=[MarketRegime.EXPANSION, MarketRegime.INFLATIONARY],
        mechanism="Higher US yields attract capital inflows, increasing USD demand.",
        historical_reliability="Strong in normal policy cycles; weaker when safe-haven demand dominates.",
    ),

    RelationshipKey("REAL_YIELD", "GOLD"): RelationshipModel(
        source_asset="REAL_YIELD", source_class=AssetClass.BONDS,
        target_asset="GOLD", target_class=AssetClass.COMMODITIES,
        direction=CorrelationDirection.INVERSE,
        correlation_strength=CorrelationStrength.VERY_STRONG,
        active_regimes=[MarketRegime.INFLATIONARY, MarketRegime.EXPANSION, MarketRegime.RECESSION],
        mechanism="Gold has no yield. When real yields (TIPS) rise, the opportunity cost of holding gold "
                  "increases — capital flows from gold to TIPS.",
        historical_reliability="Most reliable structural relationship in precious metals.",
        notes="TIPS 10Y real yield is the primary driver. Nominal yields matter less.",
    ),

    # ── Oil / Petrocurrency relationships ────────────────────────────────────

    RelationshipKey("OIL_WTI", "CAD"): RelationshipModel(
        source_asset="OIL_WTI", source_class=AssetClass.COMMODITIES,
        target_asset="CAD", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        active_regimes=[MarketRegime.EXPANSION, MarketRegime.INFLATIONARY],
        mechanism="Canada is a major oil exporter. Rising oil prices increase CAD revenue, "
                  "strengthening the Loonie.",
        historical_reliability="Very reliable long-term; noise in short-term.",
    ),

    RelationshipKey("OIL_BRENT", "NOK"): RelationshipModel(
        source_asset="OIL_BRENT", source_class=AssetClass.COMMODITIES,
        target_asset="NOK", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        active_regimes=[MarketRegime.EXPANSION, MarketRegime.INFLATIONARY],
        mechanism="Norway is a major oil exporter. NOK moves with Brent crude prices.",
        historical_reliability="High reliability.",
    ),

    RelationshipKey("OIL_WTI", "USD"): RelationshipModel(
        source_asset="OIL_WTI", source_class=AssetClass.COMMODITIES,
        target_asset="USD", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.INVERSE,
        correlation_strength=CorrelationStrength.MODERATE,
        active_regimes=[MarketRegime.EXPANSION],
        mechanism="Oil priced in USD. Weaker USD makes oil cheaper globally, boosting demand.",
        historical_reliability="Moderate; can reverse in supply-driven oil shocks.",
    ),

    # ── Safe-haven / Risk-off relationships ───────────────────────────────────

    RelationshipKey("RISK_OFF", "JPY"): RelationshipModel(
        source_asset="RISK_OFF", source_class=AssetClass.FOREX,
        target_asset="JPY", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        sentiment_context=SentimentBias.RISK_OFF,
        active_regimes=[MarketRegime.RISK_OFF, MarketRegime.CRISIS, MarketRegime.RECESSION],
        mechanism="Japan is the world's largest creditor. In risk-off, carry trades unwind — "
                  "borrowed JPY is bought back, causing JPY appreciation.",
        historical_reliability="Highly reliable. Weakened 2022–2024 due to BOJ divergence.",
    ),

    RelationshipKey("RISK_OFF", "CHF"): RelationshipModel(
        source_asset="RISK_OFF", source_class=AssetClass.FOREX,
        target_asset="CHF", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        sentiment_context=SentimentBias.RISK_OFF,
        active_regimes=[MarketRegime.RISK_OFF, MarketRegime.CRISIS],
        mechanism="Switzerland's political neutrality, current account surplus, and banking secrecy "
                  "attract safe-haven capital flows.",
        historical_reliability="Very reliable. SNB floor (1.20 EUR/CHF) removal 2015 showed extreme strength.",
    ),

    RelationshipKey("RISK_OFF", "GOLD"): RelationshipModel(
        source_asset="RISK_OFF", source_class=AssetClass.COMMODITIES,
        target_asset="GOLD", target_class=AssetClass.COMMODITIES,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        sentiment_context=SentimentBias.RISK_OFF,
        active_regimes=[MarketRegime.RISK_OFF, MarketRegime.CRISIS, MarketRegime.INFLATIONARY],
        mechanism="Gold is the oldest safe-haven asset. Investors buy gold during uncertainty "
                  "as a store of value and inflation hedge.",
        historical_reliability="Strong but can temporarily fail in acute liquidity crises (2008, 2020).",
    ),

    # ── Yield / Equity relationships ──────────────────────────────────────────

    RelationshipKey("US_10Y_YIELD", "SP500"): RelationshipModel(
        source_asset="US_10Y_YIELD", source_class=AssetClass.BONDS,
        target_asset="SP500", target_class=AssetClass.EQUITIES,
        direction=CorrelationDirection.VARIABLE,
        correlation_strength=CorrelationStrength.MODERATE,
        active_regimes=[MarketRegime.EXPANSION],
        breaks_in_regimes=[MarketRegime.RECESSION, MarketRegime.CRISIS],
        mechanism="In expansion: yields rise with growth — positive for stocks. "
                  "In contraction: rising yields mean tightening — negative for stocks.",
        historical_reliability="Regime-dependent; not a reliable structural relationship.",
    ),

    RelationshipKey("VIX", "SP500"): RelationshipModel(
        source_asset="VIX", source_class=AssetClass.INDICES,
        target_asset="SP500", target_class=AssetClass.EQUITIES,
        direction=CorrelationDirection.INVERSE,
        correlation_strength=CorrelationStrength.VERY_STRONG,
        active_regimes=[MarketRegime.RISK_OFF, MarketRegime.CRISIS, MarketRegime.RECESSION],
        mechanism="VIX measures implied S&P 500 volatility. Rising fear = higher VIX = falling S&P 500.",
        historical_reliability="Most reliable mechanical relationship in equities.",
    ),

    # ── Copper / Growth relationships ─────────────────────────────────────────

    RelationshipKey("COPPER", "GLOBAL_GROWTH"): RelationshipModel(
        source_asset="COPPER", source_class=AssetClass.COMMODITIES,
        target_asset="GLOBAL_GROWTH", target_class=AssetClass.EQUITIES,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        active_regimes=[MarketRegime.EXPANSION, MarketRegime.RECOVERY],
        mechanism="Copper is used in construction, electronics, and manufacturing. "
                  "Rising copper prices signal accelerating global industrial demand.",
        historical_reliability="Strong leading indicator; earned 'Dr. Copper' title.",
    ),

    RelationshipKey("COPPER", "AUD"): RelationshipModel(
        source_asset="COPPER", source_class=AssetClass.COMMODITIES,
        target_asset="AUD", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        active_regimes=[MarketRegime.EXPANSION, MarketRegime.RISK_ON],
        mechanism="Australia is a major copper and iron ore exporter to China. "
                  "Rising commodity demand strengthens AUD.",
        historical_reliability="Strong for commodity-driven cycles.",
    ),

    # ── AUD / China relationship ───────────────────────────────────────────────

    RelationshipKey("CHINA_GROWTH", "AUD"): RelationshipModel(
        source_asset="CHINA_GROWTH", source_class=AssetClass.EQUITIES,
        target_asset="AUD", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.STRONG,
        active_regimes=[MarketRegime.EXPANSION, MarketRegime.RISK_ON],
        mechanism="Australia's largest trading partner is China. Strong Chinese growth "
                  "drives commodity demand and AUD appreciation.",
        historical_reliability="Highly reliable; weakened somewhat post-COVID trade tensions.",
    ),

    # ── Carry trade relationships ─────────────────────────────────────────────

    RelationshipKey("RATE_DIFFERENTIAL_USD_JPY", "USDJPY"): RelationshipModel(
        source_asset="RATE_DIFFERENTIAL_USD_JPY", source_class=AssetClass.BONDS,
        target_asset="USDJPY", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.VERY_STRONG,
        active_regimes=[MarketRegime.EXPANSION, MarketRegime.INFLATIONARY],
        mechanism="Wider US-Japan rate differential makes USD-JPY carry trade more attractive. "
                  "Capital flows into USD, weakening JPY.",
        historical_reliability="Very strong 2022–2024 during Fed hike / BOJ hold divergence.",
    ),

    # ── Inflation / Gold relationship ─────────────────────────────────────────

    RelationshipKey("CPI_INFLATION", "GOLD"): RelationshipModel(
        source_asset="CPI_INFLATION", source_class=AssetClass.COMMODITIES,
        target_asset="GOLD", target_class=AssetClass.COMMODITIES,
        direction=CorrelationDirection.POSITIVE,
        correlation_strength=CorrelationStrength.MODERATE,
        active_regimes=[MarketRegime.INFLATIONARY, MarketRegime.STAGFLATION],
        mechanism="Gold is the classic inflation hedge. Rising CPI increases gold's "
                  "appeal as a store of purchasing power.",
        historical_reliability="Mixed short-term; strong long-term (10Y+ horizon).",
        notes="Real yields (TIPS) are a stronger short-term driver than nominal CPI.",
    ),

    # ── BTP-Bund spread ───────────────────────────────────────────────────────

    RelationshipKey("BTP_BUND_SPREAD", "EUR"): RelationshipModel(
        source_asset="BTP_BUND_SPREAD", source_class=AssetClass.BONDS,
        target_asset="EUR", target_class=AssetClass.FOREX,
        direction=CorrelationDirection.INVERSE,
        correlation_strength=CorrelationStrength.MODERATE,
        active_regimes=[MarketRegime.RISK_OFF, MarketRegime.CRISIS],
        mechanism="Widening Italian-German spreads signal Eurozone fragmentation risk. "
                  "Capital flees EUR when peripheral sovereign risk rises.",
        historical_reliability="Reliable during Eurozone stress events.",
    ),
}


def get_relationship(source: str, target: str) -> RelationshipModel | None:
    """Return the structural relationship between two assets, if known."""
    return RELATIONSHIP_REGISTRY.get(RelationshipKey(source, target))


def get_relationships_for_asset(asset: str) -> list[RelationshipModel]:
    """Return all relationships where asset is the source."""
    return [
        rel for key, rel in RELATIONSHIP_REGISTRY.items()
        if key.source == asset
    ]


def get_safe_haven_relationships() -> list[RelationshipModel]:
    """Return all safe-haven (risk-off positive) structural relationships."""
    return [
        rel for rel in RELATIONSHIP_REGISTRY.values()
        if rel.sentiment_context == SentimentBias.RISK_OFF
    ]


def get_inverse_relationships() -> list[RelationshipModel]:
    """Return all structurally inverse relationships."""
    return [
        rel for rel in RELATIONSHIP_REGISTRY.values()
        if rel.direction == CorrelationDirection.INVERSE
    ]
