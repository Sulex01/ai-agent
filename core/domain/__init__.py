"""FIOS Financial Domain — Public API.

This package provides the canonical financial ontology for the entire FIOS platform.

Every intelligence department, service, and API should import from
``core.domain`` instead of using hardcoded strings.

Quick start::

    from core.domain import Currency, CentralBank, EconomicIndicator
    from core.domain import CURRENCY_REGISTRY, CENTRAL_BANK_REGISTRY, INDICATOR_REGISTRY
    from core.domain import Country, MarketRegime, PolicyStance

    # Enum access
    Currency.USD
    CentralBank.FED
    EconomicIndicator.NFP

    # Registry lookup
    meta = CURRENCY_REGISTRY[Currency.USD]
    print(meta.display_name, meta.symbol, meta.is_reserve)

    # Relationships
    from core.domain import RELATIONSHIP_REGISTRY, RelationshipKey
    rel = RELATIONSHIP_REGISTRY[RelationshipKey("GOLD", "USD")]
    print(rel.direction)  # INVERSE

Package structure
-----------------
enums.py              — All foundational enums (Region, AssetClass, PolicyStance …)
exceptions.py         — Typed exceptions (UnknownCurrencyError, DomainValidationError …)
currencies.py         — Currency enum + CurrencyMetadata + CURRENCY_REGISTRY
central_banks.py      — CentralBank enum + CentralBankMetadata + CENTRAL_BANK_REGISTRY
countries.py          — Country enum + CountryMetadata + COUNTRY_REGISTRY
economic_indicators.py— EconomicIndicator enum + IndicatorMetadata + INDICATOR_REGISTRY
asset_classes.py      — Commodity / EquityIndex / CryptoAsset + registries
bond_markets.py       — GovernmentBond enum + GovernmentBondMetadata + BOND_REGISTRY
market_sessions.py    — TradingSession + MarketSessionMetadata + SESSION_REGISTRY
market_regimes.py     — MarketRegime + EconomicCycle + MonetaryPolicy models
risk_events.py        — RiskEventModel + RISK_EVENT_REGISTRY
relationships.py      — RelationshipModel + RELATIONSHIP_REGISTRY
calendar.py           — CalendarEvent + CalendarWindow
models.py             — Composite aggregate models (CurrencyModel, CentralBankModel …)
monetary_policy.py    — Re-exports monetary policy enums and models
"""

from __future__ import annotations

# ── Enums ──────────────────────────────────────────────────────────────────
from core.domain.enums import (
    AssetClass,
    BondRating,
    BondType,
    CommodityCategory,
    CorrelationDirection,
    CorrelationStrength,
    CryptoCategory,
    CurrencyClassification,
    EconomicCyclePhase,
    EconomicTier,
    ExpectedDuration,
    IndicatorCategory,
    IndicatorFrequency,
    IndicatorImportance,
    ImpactDirection,
    LeadLagClassification,
    LiquidityTier,
    MarketImpactLevel,
    MarketRegime,
    PolicyFrequency,
    PolicyStance,
    PolicyTool,
    Region,
    RiskEventType,
    RiskSeverityLevel,
    SentimentBias,
    SignalStrength,
    TradingSession,
)

# ── Exceptions ─────────────────────────────────────────────────────────────
from core.domain.exceptions import (
    DomainError,
    DomainValidationError,
    InvalidRelationshipError,
    UnknownAssetError,
    UnknownCentralBankError,
    UnknownCountryError,
    UnknownCurrencyError,
    UnknownIndicatorError,
)

# ── Currencies ─────────────────────────────────────────────────────────────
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

# ── Central Banks ──────────────────────────────────────────────────────────
from core.domain.central_banks import (
    CentralBank,
    CentralBankMetadata,
    CENTRAL_BANK_REGISTRY,
    get_central_bank_for_currency,
    get_central_bank_metadata,
    get_g10_central_banks,
)

# ── Countries ──────────────────────────────────────────────────────────────
from core.domain.countries import (
    Country,
    CountryMetadata,
    COUNTRY_REGISTRY,
    get_countries_by_central_bank,
    get_countries_by_currency,
    get_country_metadata,
    get_g10_countries,
)

# ── Economic Indicators ────────────────────────────────────────────────────
from core.domain.economic_indicators import (
    EconomicIndicator,
    IndicatorMetadata,
    INDICATOR_REGISTRY,
    get_indicator_metadata,
    get_indicators_by_category,
    get_indicators_by_currency,
    get_tier1_indicators,
)

# ── Assets ─────────────────────────────────────────────────────────────────
from core.domain.asset_classes import (
    Commodity,
    CommodityMetadata,
    COMMODITY_REGISTRY,
    CryptoAsset,
    CryptoAssetMetadata,
    CRYPTO_REGISTRY,
    EquityIndex,
    EquityIndexMetadata,
    EQUITY_INDEX_REGISTRY,
)

# ── Bond Markets ───────────────────────────────────────────────────────────
from core.domain.bond_markets import (
    BondTenor,
    GovernmentBond,
    GovernmentBondMetadata,
    BOND_REGISTRY,
    get_benchmark_bonds,
    get_bond_metadata,
    get_safe_haven_bonds,
)

# ── Market Sessions ────────────────────────────────────────────────────────
from core.domain.market_sessions import (
    MarketSessionMetadata,
    SESSION_REGISTRY,
    get_peak_sessions,
    get_session_metadata,
)

# ── Market Regimes & Cycles ────────────────────────────────────────────────
from core.domain.market_regimes import (
    CYCLE_REGISTRY,
    EconomicCycleMetadata,
    MarketRegimeMetadata,
    MonetaryPolicyStanceModel,
    POLICY_STANCE_DESCRIPTIONS,
    REGIME_REGISTRY,
)

# ── Risk Events ────────────────────────────────────────────────────────────
from core.domain.risk_events import (
    RISK_EVENT_REGISTRY,
    RiskEventModel,
    get_risk_event_metadata,
    get_systemic_risk_events,
)

# ── Relationships ──────────────────────────────────────────────────────────
from core.domain.relationships import (
    RELATIONSHIP_REGISTRY,
    RelationshipKey,
    RelationshipModel,
    get_inverse_relationships,
    get_relationship,
    get_relationships_for_asset,
    get_safe_haven_relationships,
)

# ── Calendar ───────────────────────────────────────────────────────────────
from core.domain.calendar import (
    CalendarEvent,
    CalendarEventStatus,
    CalendarWindow,
)

# ── Composite Models ───────────────────────────────────────────────────────
from core.domain.models import (
    CentralBankModel,
    CommodityModel,
    CountryModel,
    CurrencyModel,
    IndicatorModel,
    RiskEventInstanceModel,
)


__all__ = [
    # Enums
    "AssetClass", "BondRating", "BondType", "CommodityCategory",
    "CorrelationDirection", "CorrelationStrength", "CryptoCategory",
    "CurrencyClassification", "EconomicCyclePhase", "EconomicTier",
    "ExpectedDuration", "IndicatorCategory", "IndicatorFrequency",
    "IndicatorImportance", "ImpactDirection", "LeadLagClassification",
    "LiquidityTier", "MarketImpactLevel", "MarketRegime",
    "PolicyFrequency", "PolicyStance", "PolicyTool", "Region",
    "RiskEventType", "RiskSeverityLevel", "SentimentBias", "SignalStrength",
    "TradingSession",
    # Exceptions
    "DomainError", "DomainValidationError", "InvalidRelationshipError",
    "UnknownAssetError", "UnknownCentralBankError", "UnknownCountryError",
    "UnknownCurrencyError", "UnknownIndicatorError",
    # Currencies
    "Currency", "CurrencyMetadata", "CURRENCY_REGISTRY",
    "get_currency_metadata", "get_major_currencies", "get_petrocurrencies",
    "get_reserve_currencies", "get_safe_haven_currencies",
    # Central Banks
    "CentralBank", "CentralBankMetadata", "CENTRAL_BANK_REGISTRY",
    "get_central_bank_for_currency", "get_central_bank_metadata", "get_g10_central_banks",
    # Countries
    "Country", "CountryMetadata", "COUNTRY_REGISTRY",
    "get_countries_by_central_bank", "get_countries_by_currency",
    "get_country_metadata", "get_g10_countries",
    # Indicators
    "EconomicIndicator", "IndicatorMetadata", "INDICATOR_REGISTRY",
    "get_indicator_metadata", "get_indicators_by_category",
    "get_indicators_by_currency", "get_tier1_indicators",
    # Assets
    "Commodity", "CommodityMetadata", "COMMODITY_REGISTRY",
    "CryptoAsset", "CryptoAssetMetadata", "CRYPTO_REGISTRY",
    "EquityIndex", "EquityIndexMetadata", "EQUITY_INDEX_REGISTRY",
    # Bonds
    "BondTenor", "GovernmentBond", "GovernmentBondMetadata", "BOND_REGISTRY",
    "get_benchmark_bonds", "get_bond_metadata", "get_safe_haven_bonds",
    # Sessions
    "MarketSessionMetadata", "SESSION_REGISTRY",
    "get_peak_sessions", "get_session_metadata",
    # Regimes
    "CYCLE_REGISTRY", "EconomicCycleMetadata", "MarketRegimeMetadata",
    "MonetaryPolicyStanceModel", "POLICY_STANCE_DESCRIPTIONS", "REGIME_REGISTRY",
    # Risk
    "RISK_EVENT_REGISTRY", "RiskEventModel",
    "get_risk_event_metadata", "get_systemic_risk_events",
    # Relationships
    "RELATIONSHIP_REGISTRY", "RelationshipKey", "RelationshipModel",
    "get_inverse_relationships", "get_relationship",
    "get_relationships_for_asset", "get_safe_haven_relationships",
    # Calendar
    "CalendarEvent", "CalendarEventStatus", "CalendarWindow",
    # Composite Models
    "CentralBankModel", "CommodityModel", "CountryModel",
    "CurrencyModel", "IndicatorModel", "RiskEventInstanceModel",
]
