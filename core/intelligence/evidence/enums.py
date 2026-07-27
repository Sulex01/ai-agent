"""Enumerations for the Evidence Engine domain layer."""

from enum import Enum


class EvidenceType(str, Enum):
    """Canonical classification of evidence provenance and subject matter."""

    ECONOMIC_RELEASE = "ECONOMIC_RELEASE"
    NEWS = "NEWS"
    MARKET_PRICE = "MARKET_PRICE"
    CENTRAL_BANK = "CENTRAL_BANK"
    MARKET_SENTIMENT = "MARKET_SENTIMENT"
    TECHNICAL_SIGNAL = "TECHNICAL_SIGNAL"
    CORRELATION = "CORRELATION"
    VOLATILITY = "VOLATILITY"
    COMMODITY = "COMMODITY"
    EARNINGS = "EARNINGS"
    MANUAL = "MANUAL"


class ImportanceLevel(str, Enum):
    """Relative market impact tier assigned to a piece of evidence."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class SourceReliability(str, Enum):
    """Trust tier of the originating data provider or publisher."""

    UNKNOWN = "UNKNOWN"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    VERIFIED = "VERIFIED"


class EvidenceStatus(str, Enum):
    """Lifecycle state of an evidence record within the platform."""

    NEW = "NEW"
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    ARCHIVED = "ARCHIVED"


class AssetClass(str, Enum):
    """Financial asset classes that evidence may relate to."""

    FOREX = "FOREX"
    STOCKS = "STOCKS"
    CRYPTO = "CRYPTO"
    BONDS = "BONDS"
    COMMODITIES = "COMMODITIES"
    INDICES = "INDICES"
