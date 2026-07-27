"""Foundational enums shared across the entire FIOS Financial Domain.

These enums are the lowest-level building blocks — they carry no models or
business logic, only the canonical vocabulary the system speaks.

Import order
------------
All other domain modules import from this file.
This file imports NOTHING from within the domain package (no circular deps).
"""

from __future__ import annotations

from enum import Enum


# ---------------------------------------------------------------------------
# Geographic / Classification
# ---------------------------------------------------------------------------


class Region(str, Enum):
    """Broad geographic / economic region."""

    NORTH_AMERICA  = "NORTH_AMERICA"
    SOUTH_AMERICA  = "SOUTH_AMERICA"
    EUROPE         = "EUROPE"
    ASIA_PACIFIC   = "ASIA_PACIFIC"
    MIDDLE_EAST    = "MIDDLE_EAST"
    AFRICA         = "AFRICA"
    OCEANIA        = "OCEANIA"
    GLOBAL         = "GLOBAL"


class EconomicTier(str, Enum):
    """World Bank-style economic development tier."""

    DEVELOPED   = "DEVELOPED"    # G7 + major developed economies
    EMERGING    = "EMERGING"     # BRICS, EMs with significant growth
    FRONTIER    = "FRONTIER"     # Pre-emerging, limited market access
    DEVELOPING  = "DEVELOPING"   # Aid-dependent or structurally challenged


class CurrencyClassification(str, Enum):
    """Market convention currency classification."""

    MAJOR   = "MAJOR"    # USD, EUR, GBP, JPY, CHF, CAD, AUD, NZD
    MINOR   = "MINOR"    # Crosses between majors without USD
    EXOTIC  = "EXOTIC"   # EM / frontier currencies
    CRYPTO  = "CRYPTO"   # Digital assets (separate classification)


class TradingSession(str, Enum):
    """Primary trading session a country's market belongs to."""

    SYDNEY    = "SYDNEY"
    TOKYO     = "TOKYO"
    LONDON    = "LONDON"
    NEW_YORK  = "NEW_YORK"
    OVERLAP   = "OVERLAP"  # London/New York overlap


# ---------------------------------------------------------------------------
# Signal & Sentiment
# ---------------------------------------------------------------------------


class SignalStrength(str, Enum):
    """Conviction level of a directional signal."""

    STRONG   = "STRONG"
    MODERATE = "MODERATE"
    WEAK     = "WEAK"
    NEUTRAL  = "NEUTRAL"


class SentimentBias(str, Enum):
    """Broad market sentiment direction."""

    RISK_ON  = "RISK_ON"
    RISK_OFF = "RISK_OFF"
    NEUTRAL  = "NEUTRAL"


class CorrelationDirection(str, Enum):
    """Direction of a statistical or structural correlation."""

    POSITIVE  = "POSITIVE"   # Assets move together
    INVERSE   = "INVERSE"    # Assets move opposite
    NEUTRAL   = "NEUTRAL"    # No meaningful correlation
    VARIABLE  = "VARIABLE"   # Correlation shifts with regime


class CorrelationStrength(str, Enum):
    """Conventional strength bands for Pearson r correlations."""

    VERY_STRONG  = "VERY_STRONG"   # |r| ≥ 0.90
    STRONG       = "STRONG"        # |r| ≥ 0.70
    MODERATE     = "MODERATE"      # |r| ≥ 0.50
    WEAK         = "WEAK"          # |r| ≥ 0.30
    NEGLIGIBLE   = "NEGLIGIBLE"    # |r| < 0.30


# ---------------------------------------------------------------------------
# Indicator Classification
# ---------------------------------------------------------------------------


class IndicatorCategory(str, Enum):
    """High-level category of an economic indicator."""

    INFLATION      = "INFLATION"
    GROWTH         = "GROWTH"
    EMPLOYMENT     = "EMPLOYMENT"
    TRADE          = "TRADE"
    MONETARY       = "MONETARY"
    CONFIDENCE     = "CONFIDENCE"
    HOUSING        = "HOUSING"
    MANUFACTURING  = "MANUFACTURING"
    SERVICES       = "SERVICES"
    ENERGY         = "ENERGY"


class IndicatorImportance(str, Enum):
    """Institutional market-moving importance tier."""

    TIER_1  = "TIER_1"   # Market-moving (NFP, CPI, Fed decision)
    TIER_2  = "TIER_2"   # High-impact (PMI, Retail Sales, GDP)
    TIER_3  = "TIER_3"   # Moderate (Housing Starts, Industrial Production)
    TIER_4  = "TIER_4"   # Low-impact (regional, obscure releases)


class IndicatorFrequency(str, Enum):
    """Release cadence of an economic indicator."""

    DAILY    = "DAILY"
    WEEKLY   = "WEEKLY"
    MONTHLY  = "MONTHLY"
    QUARTERLY = "QUARTERLY"
    ANNUALLY = "ANNUALLY"
    AD_HOC   = "AD_HOC"


class LeadLagClassification(str, Enum):
    """Whether an indicator leads, lags, or coincides with the economic cycle."""

    LEADING     = "LEADING"     # Turns before the economy (PMI, building permits)
    COINCIDENT  = "COINCIDENT"  # Turns with the economy (employment, production)
    LAGGING     = "LAGGING"     # Turns after the economy (CPI, interest rates)


# ---------------------------------------------------------------------------
# Market Impact
# ---------------------------------------------------------------------------


class MarketImpactLevel(str, Enum):
    """Expected market impact level of an event or indicator release."""

    CRITICAL = "CRITICAL"   # Immediate large moves, trading halts possible
    HIGH     = "HIGH"       # Significant move; desks go on alert
    MEDIUM   = "MEDIUM"     # Notable but contained move
    LOW      = "LOW"        # Minimal immediate market reaction


class ImpactDirection(str, Enum):
    """Typical directional impact of a surprise vs consensus."""

    BULLISH_SURPRISE  = "BULLISH_SURPRISE"   # Beat = asset goes up
    BEARISH_SURPRISE  = "BEARISH_SURPRISE"   # Beat = asset goes down
    BIDIRECTIONAL     = "BIDIRECTIONAL"      # Direction depends on magnitude


# ---------------------------------------------------------------------------
# Policy
# ---------------------------------------------------------------------------


class PolicyStance(str, Enum):
    """Central bank policy stance."""

    HAWKISH            = "HAWKISH"
    MILDLY_HAWKISH     = "MILDLY_HAWKISH"
    NEUTRAL            = "NEUTRAL"
    MILDLY_DOVISH      = "MILDLY_DOVISH"
    DOVISH             = "DOVISH"
    EMERGENCY_EASING   = "EMERGENCY_EASING"
    EMERGENCY_TIGHTENING = "EMERGENCY_TIGHTENING"


class PolicyTool(str, Enum):
    """Monetary policy instrument."""

    INTEREST_RATE_DECISION  = "INTEREST_RATE_DECISION"
    QUANTITATIVE_EASING     = "QUANTITATIVE_EASING"
    QUANTITATIVE_TIGHTENING = "QUANTITATIVE_TIGHTENING"
    FORWARD_GUIDANCE        = "FORWARD_GUIDANCE"
    YIELD_CURVE_CONTROL     = "YIELD_CURVE_CONTROL"
    NEGATIVE_RATES          = "NEGATIVE_RATES"
    FX_INTERVENTION         = "FX_INTERVENTION"
    REPO_OPERATIONS         = "REPO_OPERATIONS"
    EMERGENCY_LIQUIDITY     = "EMERGENCY_LIQUIDITY"


class PolicyFrequency(str, Enum):
    """How often a central bank holds scheduled rate-decision meetings."""

    MONTHLY    = "MONTHLY"   # 12 per year
    BIMONTHLY  = "BIMONTHLY" # Every 6–8 weeks (~8 per year) — most common
    QUARTERLY  = "QUARTERLY" # 4 per year
    AD_HOC     = "AD_HOC"    # Emergency / unscheduled


# ---------------------------------------------------------------------------
# Regime & Cycle
# ---------------------------------------------------------------------------


class MarketRegime(str, Enum):
    """Macro market regime classification."""

    RISK_ON          = "RISK_ON"
    RISK_OFF         = "RISK_OFF"
    INFLATIONARY     = "INFLATIONARY"
    DEFLATIONARY     = "DEFLATIONARY"
    EXPANSION        = "EXPANSION"
    RECESSION        = "RECESSION"
    STAGFLATION      = "STAGFLATION"
    RECOVERY         = "RECOVERY"
    CRISIS           = "CRISIS"
    LIQUIDITY_DRIVEN = "LIQUIDITY_DRIVEN"


class EconomicCyclePhase(str, Enum):
    """Phase of the business / economic cycle."""

    EXPANSION   = "EXPANSION"
    PEAK        = "PEAK"
    CONTRACTION = "CONTRACTION"
    TROUGH      = "TROUGH"
    RECOVERY    = "RECOVERY"


# ---------------------------------------------------------------------------
# Risk
# ---------------------------------------------------------------------------


class RiskEventType(str, Enum):
    """Category of tail-risk or macro-risk event."""

    ELECTION           = "ELECTION"
    WAR                = "WAR"
    SANCTIONS          = "SANCTIONS"
    PANDEMIC           = "PANDEMIC"
    BANK_FAILURE       = "BANK_FAILURE"
    DEBT_CRISIS        = "DEBT_CRISIS"
    TRADE_WAR          = "TRADE_WAR"
    NATURAL_DISASTER   = "NATURAL_DISASTER"
    POLITICAL_CRISIS   = "POLITICAL_CRISIS"
    CYBER_ATTACK       = "CYBER_ATTACK"
    CREDIT_DOWNGRADE   = "CREDIT_DOWNGRADE"
    SOVEREIGN_DEFAULT  = "SOVEREIGN_DEFAULT"


class RiskSeverityLevel(str, Enum):
    """Severity of a macro risk event."""

    SYSTEMIC   = "SYSTEMIC"   # Global contagion risk
    CRITICAL   = "CRITICAL"   # Severe regional impact
    HIGH       = "HIGH"       # Significant market disruption
    MEDIUM     = "MEDIUM"     # Contained but notable
    LOW        = "LOW"        # Minimal systemic concern


class ExpectedDuration(str, Enum):
    """Typical time horizon over which a risk event plays out."""

    INTRADAY    = "INTRADAY"    # < 24 hours
    SHORT_TERM  = "SHORT_TERM"  # Days to 2 weeks
    MEDIUM_TERM = "MEDIUM_TERM" # 2 weeks to 3 months
    LONG_TERM   = "LONG_TERM"   # 3 months to 2 years
    STRUCTURAL  = "STRUCTURAL"  # Multi-year / permanent shift


# ---------------------------------------------------------------------------
# Asset Classification
# ---------------------------------------------------------------------------


class AssetClass(str, Enum):
    """Top-level asset class classification."""

    FOREX       = "FOREX"
    BONDS       = "BONDS"
    EQUITIES    = "EQUITIES"
    COMMODITIES = "COMMODITIES"
    CRYPTO      = "CRYPTO"
    INDICES     = "INDICES"
    OPTIONS     = "OPTIONS"
    FUTURES     = "FUTURES"
    ETF         = "ETF"
    REAL_ESTATE = "REAL_ESTATE"
    ALTERNATIVES= "ALTERNATIVES"


class CommodityCategory(str, Enum):
    """Broad commodity sector classification."""

    PRECIOUS_METALS  = "PRECIOUS_METALS"
    BASE_METALS      = "BASE_METALS"
    ENERGY           = "ENERGY"
    AGRICULTURE      = "AGRICULTURE"
    LIVESTOCK        = "LIVESTOCK"
    SOFTS            = "SOFTS"     # Coffee, sugar, cotton, cocoa


class BondType(str, Enum):
    """Type of fixed income instrument."""

    GOVERNMENT      = "GOVERNMENT"
    CORPORATE       = "CORPORATE"
    MUNICIPAL       = "MUNICIPAL"
    INFLATION_LINKED = "INFLATION_LINKED"
    HIGH_YIELD      = "HIGH_YIELD"
    INVESTMENT_GRADE = "INVESTMENT_GRADE"
    SUPRANATIONAL   = "SUPRANATIONAL"


class BondRating(str, Enum):
    """S&P-style credit rating band."""

    AAA  = "AAA"
    AA   = "AA"
    A    = "A"
    BBB  = "BBB"
    BB   = "BB"
    B    = "B"
    CCC  = "CCC"
    D    = "D"


class CryptoCategory(str, Enum):
    """Broad crypto asset category."""

    LAYER_1    = "LAYER_1"     # BTC, ETH, SOL
    LAYER_2    = "LAYER_2"     # ARB, OP, MATIC
    DEFI       = "DEFI"        # UNI, AAVE, COMP
    STABLECOIN = "STABLECOIN"  # USDT, USDC, DAI
    MEME       = "MEME"        # DOGE, SHIB
    NFT        = "NFT"         # Tokenized assets
    EXCHANGE   = "EXCHANGE"    # BNB, CRO, OKB


class LiquidityTier(str, Enum):
    """Market liquidity classification by daily volume."""

    ULTRA_LIQUID  = "ULTRA_LIQUID"   # > $50B/day
    HIGHLY_LIQUID = "HIGHLY_LIQUID"  # $10B–$50B/day
    LIQUID        = "LIQUID"         # $1B–$10B/day
    SEMI_LIQUID   = "SEMI_LIQUID"    # $100M–$1B/day
    ILLIQUID      = "ILLIQUID"       # < $100M/day
