"""Asset classes, commodities, equity indices, and crypto assets domain."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from core.domain.currencies import Currency
from core.domain.enums import AssetClass, CommodityCategory, CryptoCategory, LiquidityTier


# ===========================================================================
# COMMODITIES
# ===========================================================================


class Commodity(str, Enum):
    """Canonical commodity identifiers."""

    # Precious Metals
    GOLD         = "GOLD"
    SILVER       = "SILVER"
    PLATINUM     = "PLATINUM"
    PALLADIUM    = "PALLADIUM"

    # Base Metals
    COPPER       = "COPPER"
    ALUMINUM     = "ALUMINUM"
    NICKEL       = "NICKEL"
    ZINC         = "ZINC"

    # Energy
    OIL_WTI      = "OIL_WTI"
    OIL_BRENT    = "OIL_BRENT"
    NATURAL_GAS  = "NATURAL_GAS"
    COAL         = "COAL"
    URANIUM      = "URANIUM"

    # Agriculture
    WHEAT        = "WHEAT"
    CORN         = "CORN"
    SOYBEANS     = "SOYBEANS"
    RICE         = "RICE"

    # Softs
    COFFEE       = "COFFEE"
    SUGAR        = "SUGAR"
    COTTON       = "COTTON"
    COCOA        = "COCOA"


class CommodityMetadata(BaseModel):
    """Rich metadata for a commodity asset."""

    model_config = ConfigDict(frozen=True)

    commodity: Commodity
    display_name: str
    ticker: str = Field(..., description="CME/ICE/LME futures ticker.")
    category: CommodityCategory
    pricing_currency: Currency
    primary_exchange: str
    liquidity_tier: LiquidityTier
    asset_class: AssetClass = AssetClass.COMMODITIES
    safe_haven: bool = False
    petro_linked: bool = False
    description: str = Field(default="")


COMMODITY_REGISTRY: dict[Commodity, CommodityMetadata] = {
    Commodity.GOLD: CommodityMetadata(
        commodity=Commodity.GOLD, display_name="Gold",
        ticker="GC", category=CommodityCategory.PRECIOUS_METALS,
        pricing_currency=Currency.USD, primary_exchange="COMEX",
        liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        safe_haven=True,
        description="Primary safe-haven commodity; inversely correlated with USD and real yields.",
    ),
    Commodity.SILVER: CommodityMetadata(
        commodity=Commodity.SILVER, display_name="Silver",
        ticker="SI", category=CommodityCategory.PRECIOUS_METALS,
        pricing_currency=Currency.USD, primary_exchange="COMEX",
        liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        description="Hybrid monetary/industrial metal; higher beta than gold.",
    ),
    Commodity.PLATINUM: CommodityMetadata(
        commodity=Commodity.PLATINUM, display_name="Platinum",
        ticker="PL", category=CommodityCategory.PRECIOUS_METALS,
        pricing_currency=Currency.USD, primary_exchange="NYMEX",
        liquidity_tier=LiquidityTier.LIQUID,
    ),
    Commodity.PALLADIUM: CommodityMetadata(
        commodity=Commodity.PALLADIUM, display_name="Palladium",
        ticker="PA", category=CommodityCategory.PRECIOUS_METALS,
        pricing_currency=Currency.USD, primary_exchange="NYMEX",
        liquidity_tier=LiquidityTier.SEMI_LIQUID,
    ),
    Commodity.COPPER: CommodityMetadata(
        commodity=Commodity.COPPER, display_name="Copper",
        ticker="HG", category=CommodityCategory.BASE_METALS,
        pricing_currency=Currency.USD, primary_exchange="COMEX",
        liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        description="'Dr. Copper' — barometer of global economic health.",
    ),
    Commodity.ALUMINUM: CommodityMetadata(
        commodity=Commodity.ALUMINUM, display_name="Aluminum",
        ticker="ALI", category=CommodityCategory.BASE_METALS,
        pricing_currency=Currency.USD, primary_exchange="LME",
        liquidity_tier=LiquidityTier.LIQUID,
    ),
    Commodity.NICKEL: CommodityMetadata(
        commodity=Commodity.NICKEL, display_name="Nickel",
        ticker="NIK", category=CommodityCategory.BASE_METALS,
        pricing_currency=Currency.USD, primary_exchange="LME",
        liquidity_tier=LiquidityTier.LIQUID,
    ),
    Commodity.ZINC: CommodityMetadata(
        commodity=Commodity.ZINC, display_name="Zinc",
        ticker="ZNC", category=CommodityCategory.BASE_METALS,
        pricing_currency=Currency.USD, primary_exchange="LME",
        liquidity_tier=LiquidityTier.SEMI_LIQUID,
    ),
    Commodity.OIL_WTI: CommodityMetadata(
        commodity=Commodity.OIL_WTI, display_name="Crude Oil WTI",
        ticker="CL", category=CommodityCategory.ENERGY,
        pricing_currency=Currency.USD, primary_exchange="NYMEX",
        liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        petro_linked=True,
        description="West Texas Intermediate — US benchmark crude.",
    ),
    Commodity.OIL_BRENT: CommodityMetadata(
        commodity=Commodity.OIL_BRENT, display_name="Crude Oil Brent",
        ticker="BZ", category=CommodityCategory.ENERGY,
        pricing_currency=Currency.USD, primary_exchange="ICE",
        liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        petro_linked=True,
        description="Brent — global benchmark crude; typically $2–5 premium to WTI.",
    ),
    Commodity.NATURAL_GAS: CommodityMetadata(
        commodity=Commodity.NATURAL_GAS, display_name="Natural Gas",
        ticker="NG", category=CommodityCategory.ENERGY,
        pricing_currency=Currency.USD, primary_exchange="NYMEX",
        liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    Commodity.COAL: CommodityMetadata(
        commodity=Commodity.COAL, display_name="Coal",
        ticker="MTF", category=CommodityCategory.ENERGY,
        pricing_currency=Currency.USD, primary_exchange="ICE",
        liquidity_tier=LiquidityTier.SEMI_LIQUID,
    ),
    Commodity.URANIUM: CommodityMetadata(
        commodity=Commodity.URANIUM, display_name="Uranium",
        ticker="UX", category=CommodityCategory.ENERGY,
        pricing_currency=Currency.USD, primary_exchange="NYMEX",
        liquidity_tier=LiquidityTier.ILLIQUID,
    ),
    Commodity.WHEAT: CommodityMetadata(
        commodity=Commodity.WHEAT, display_name="Wheat",
        ticker="ZW", category=CommodityCategory.AGRICULTURE,
        pricing_currency=Currency.USD, primary_exchange="CBOT",
        liquidity_tier=LiquidityTier.LIQUID,
    ),
    Commodity.CORN: CommodityMetadata(
        commodity=Commodity.CORN, display_name="Corn",
        ticker="ZC", category=CommodityCategory.AGRICULTURE,
        pricing_currency=Currency.USD, primary_exchange="CBOT",
        liquidity_tier=LiquidityTier.LIQUID,
    ),
    Commodity.SOYBEANS: CommodityMetadata(
        commodity=Commodity.SOYBEANS, display_name="Soybeans",
        ticker="ZS", category=CommodityCategory.AGRICULTURE,
        pricing_currency=Currency.USD, primary_exchange="CBOT",
        liquidity_tier=LiquidityTier.LIQUID,
    ),
    Commodity.RICE: CommodityMetadata(
        commodity=Commodity.RICE, display_name="Rice",
        ticker="ZR", category=CommodityCategory.AGRICULTURE,
        pricing_currency=Currency.USD, primary_exchange="CBOT",
        liquidity_tier=LiquidityTier.SEMI_LIQUID,
    ),
    Commodity.COFFEE: CommodityMetadata(
        commodity=Commodity.COFFEE, display_name="Coffee (Arabica)",
        ticker="KC", category=CommodityCategory.SOFTS,
        pricing_currency=Currency.USD, primary_exchange="ICE",
        liquidity_tier=LiquidityTier.LIQUID,
    ),
    Commodity.SUGAR: CommodityMetadata(
        commodity=Commodity.SUGAR, display_name="Sugar #11",
        ticker="SB", category=CommodityCategory.SOFTS,
        pricing_currency=Currency.USD, primary_exchange="ICE",
        liquidity_tier=LiquidityTier.LIQUID,
    ),
    Commodity.COTTON: CommodityMetadata(
        commodity=Commodity.COTTON, display_name="Cotton #2",
        ticker="CT", category=CommodityCategory.SOFTS,
        pricing_currency=Currency.USD, primary_exchange="ICE",
        liquidity_tier=LiquidityTier.SEMI_LIQUID,
    ),
    Commodity.COCOA: CommodityMetadata(
        commodity=Commodity.COCOA, display_name="Cocoa",
        ticker="CC", category=CommodityCategory.SOFTS,
        pricing_currency=Currency.USD, primary_exchange="ICE",
        liquidity_tier=LiquidityTier.SEMI_LIQUID,
    ),
}


# ===========================================================================
# EQUITY INDICES
# ===========================================================================


class EquityIndex(str, Enum):
    """Canonical equity index identifiers."""

    SP500         = "SP500"
    NASDAQ100     = "NASDAQ100"
    DOW_JONES     = "DOW_JONES"
    RUSSELL2000   = "RUSSELL2000"
    FTSE100       = "FTSE100"
    DAX           = "DAX"
    CAC40         = "CAC40"
    NIKKEI225     = "NIKKEI225"
    HANG_SENG     = "HANG_SENG"
    SHANGHAI_COMP = "SHANGHAI_COMP"
    ASX200        = "ASX200"
    EURO_STOXX50  = "EURO_STOXX50"
    SMI           = "SMI"           # Swiss Market Index
    SENSEX        = "SENSEX"        # India
    KOSPI         = "KOSPI"         # South Korea
    VIX           = "VIX"           # Volatility index (special)


class EquityIndexMetadata(BaseModel):
    """Rich metadata for an equity index."""

    model_config = ConfigDict(frozen=True)

    index: EquityIndex
    display_name: str
    ticker: str
    country_code: str = Field(..., min_length=2, max_length=2)
    region: str
    pricing_currency: Currency
    exchange: str
    constituent_count: int = Field(default=0)
    liquidity_tier: LiquidityTier
    is_volatility_index: bool = False
    description: str = Field(default="")


EQUITY_INDEX_REGISTRY: dict[EquityIndex, EquityIndexMetadata] = {
    EquityIndex.SP500: EquityIndexMetadata(
        index=EquityIndex.SP500, display_name="S&P 500",
        ticker="SPX", country_code="US", region="North America",
        pricing_currency=Currency.USD, exchange="NYSE/NASDAQ",
        constituent_count=500, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        description="Market-cap weighted index of 500 largest US companies.",
    ),
    EquityIndex.NASDAQ100: EquityIndexMetadata(
        index=EquityIndex.NASDAQ100, display_name="NASDAQ 100",
        ticker="NDX", country_code="US", region="North America",
        pricing_currency=Currency.USD, exchange="NASDAQ",
        constituent_count=100, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        description="Tech-heavy index of 100 largest non-financial NASDAQ stocks.",
    ),
    EquityIndex.DOW_JONES: EquityIndexMetadata(
        index=EquityIndex.DOW_JONES, display_name="Dow Jones Industrial Average",
        ticker="DJI", country_code="US", region="North America",
        pricing_currency=Currency.USD, exchange="NYSE",
        constituent_count=30, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        description="Price-weighted index of 30 blue-chip US companies.",
    ),
    EquityIndex.RUSSELL2000: EquityIndexMetadata(
        index=EquityIndex.RUSSELL2000, display_name="Russell 2000",
        ticker="RUT", country_code="US", region="North America",
        pricing_currency=Currency.USD, exchange="NYSE",
        constituent_count=2000, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        description="Small-cap US index; domestic economy barometer.",
    ),
    EquityIndex.FTSE100: EquityIndexMetadata(
        index=EquityIndex.FTSE100, display_name="FTSE 100",
        ticker="UKX", country_code="GB", region="Europe",
        pricing_currency=Currency.GBP, exchange="London Stock Exchange",
        constituent_count=100, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    EquityIndex.DAX: EquityIndexMetadata(
        index=EquityIndex.DAX, display_name="DAX",
        ticker="DAX", country_code="DE", region="Europe",
        pricing_currency=Currency.EUR, exchange="Frankfurt Stock Exchange",
        constituent_count=40, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        description="Germany's benchmark index; bellwether for European equities.",
    ),
    EquityIndex.CAC40: EquityIndexMetadata(
        index=EquityIndex.CAC40, display_name="CAC 40",
        ticker="CAC", country_code="FR", region="Europe",
        pricing_currency=Currency.EUR, exchange="Euronext Paris",
        constituent_count=40, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    EquityIndex.NIKKEI225: EquityIndexMetadata(
        index=EquityIndex.NIKKEI225, display_name="Nikkei 225",
        ticker="NI225", country_code="JP", region="Asia-Pacific",
        pricing_currency=Currency.JPY, exchange="Tokyo Stock Exchange",
        constituent_count=225, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    EquityIndex.HANG_SENG: EquityIndexMetadata(
        index=EquityIndex.HANG_SENG, display_name="Hang Seng Index",
        ticker="HSI", country_code="HK", region="Asia-Pacific",
        pricing_currency=Currency.HKD, exchange="Hong Kong Stock Exchange",
        constituent_count=82, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    EquityIndex.SHANGHAI_COMP: EquityIndexMetadata(
        index=EquityIndex.SHANGHAI_COMP, display_name="Shanghai Composite",
        ticker="SHCOMP", country_code="CN", region="Asia-Pacific",
        pricing_currency=Currency.CNY, exchange="Shanghai Stock Exchange",
        constituent_count=1600, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    EquityIndex.ASX200: EquityIndexMetadata(
        index=EquityIndex.ASX200, display_name="ASX 200",
        ticker="AS51", country_code="AU", region="Oceania",
        pricing_currency=Currency.AUD, exchange="Australian Securities Exchange",
        constituent_count=200, liquidity_tier=LiquidityTier.LIQUID,
    ),
    EquityIndex.EURO_STOXX50: EquityIndexMetadata(
        index=EquityIndex.EURO_STOXX50, display_name="Euro Stoxx 50",
        ticker="SX5E", country_code="EU", region="Europe",
        pricing_currency=Currency.EUR, exchange="Euronext",
        constituent_count=50, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
        description="Eurozone blue-chip index across 11 countries.",
    ),
    EquityIndex.SMI: EquityIndexMetadata(
        index=EquityIndex.SMI, display_name="Swiss Market Index",
        ticker="SMI", country_code="CH", region="Europe",
        pricing_currency=Currency.CHF, exchange="SIX Swiss Exchange",
        constituent_count=20, liquidity_tier=LiquidityTier.LIQUID,
    ),
    EquityIndex.SENSEX: EquityIndexMetadata(
        index=EquityIndex.SENSEX, display_name="BSE Sensex",
        ticker="SENSEX", country_code="IN", region="Asia-Pacific",
        pricing_currency=Currency.INR, exchange="Bombay Stock Exchange",
        constituent_count=30, liquidity_tier=LiquidityTier.LIQUID,
    ),
    EquityIndex.KOSPI: EquityIndexMetadata(
        index=EquityIndex.KOSPI, display_name="KOSPI",
        ticker="KOSPI", country_code="KR", region="Asia-Pacific",
        pricing_currency=Currency.USD, exchange="Korea Exchange",
        constituent_count=800, liquidity_tier=LiquidityTier.LIQUID,
    ),
    EquityIndex.VIX: EquityIndexMetadata(
        index=EquityIndex.VIX, display_name="CBOE Volatility Index",
        ticker="VIX", country_code="US", region="Global",
        pricing_currency=Currency.USD, exchange="CBOE",
        constituent_count=0, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        is_volatility_index=True,
        description="'Fear gauge' — measures implied 30-day volatility of S&P 500 options.",
    ),
}


# ===========================================================================
# CRYPTO ASSETS
# ===========================================================================


class CryptoAsset(str, Enum):
    """Canonical crypto asset identifiers."""

    BTC    = "BTC"
    ETH    = "ETH"
    SOL    = "SOL"
    BNB    = "BNB"
    XRP    = "XRP"
    ADA    = "ADA"
    AVAX   = "AVAX"
    MATIC  = "MATIC"
    DOT    = "DOT"
    LINK   = "LINK"
    UNI    = "UNI"
    DOGE   = "DOGE"
    SHIB   = "SHIB"
    USDT   = "USDT"
    USDC   = "USDC"


class CryptoAssetMetadata(BaseModel):
    """Rich metadata for a crypto asset."""

    model_config = ConfigDict(frozen=True)

    asset: CryptoAsset
    display_name: str
    symbol: str
    category: CryptoCategory
    pricing_currency: Currency = Currency.USD
    liquidity_tier: LiquidityTier
    is_stablecoin: bool = False
    is_store_of_value: bool = False
    description: str = Field(default="")


CRYPTO_REGISTRY: dict[CryptoAsset, CryptoAssetMetadata] = {
    CryptoAsset.BTC: CryptoAssetMetadata(
        asset=CryptoAsset.BTC, display_name="Bitcoin", symbol="₿",
        category=CryptoCategory.LAYER_1, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        is_store_of_value=True,
        description="First and largest cryptocurrency by market cap; digital gold narrative.",
    ),
    CryptoAsset.ETH: CryptoAssetMetadata(
        asset=CryptoAsset.ETH, display_name="Ethereum", symbol="Ξ",
        category=CryptoCategory.LAYER_1, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        description="Largest smart contract platform; DeFi and NFT backbone.",
    ),
    CryptoAsset.SOL: CryptoAssetMetadata(
        asset=CryptoAsset.SOL, display_name="Solana", symbol="◎",
        category=CryptoCategory.LAYER_1, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    CryptoAsset.BNB: CryptoAssetMetadata(
        asset=CryptoAsset.BNB, display_name="BNB", symbol="BNB",
        category=CryptoCategory.EXCHANGE, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    CryptoAsset.XRP: CryptoAssetMetadata(
        asset=CryptoAsset.XRP, display_name="XRP", symbol="✕",
        category=CryptoCategory.LAYER_1, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    CryptoAsset.ADA: CryptoAssetMetadata(
        asset=CryptoAsset.ADA, display_name="Cardano", symbol="₳",
        category=CryptoCategory.LAYER_1, liquidity_tier=LiquidityTier.LIQUID,
    ),
    CryptoAsset.AVAX: CryptoAssetMetadata(
        asset=CryptoAsset.AVAX, display_name="Avalanche", symbol="AVAX",
        category=CryptoCategory.LAYER_1, liquidity_tier=LiquidityTier.LIQUID,
    ),
    CryptoAsset.MATIC: CryptoAssetMetadata(
        asset=CryptoAsset.MATIC, display_name="Polygon", symbol="MATIC",
        category=CryptoCategory.LAYER_2, liquidity_tier=LiquidityTier.LIQUID,
    ),
    CryptoAsset.DOT: CryptoAssetMetadata(
        asset=CryptoAsset.DOT, display_name="Polkadot", symbol="●",
        category=CryptoCategory.LAYER_1, liquidity_tier=LiquidityTier.LIQUID,
    ),
    CryptoAsset.LINK: CryptoAssetMetadata(
        asset=CryptoAsset.LINK, display_name="Chainlink", symbol="⬡",
        category=CryptoCategory.DEFI, liquidity_tier=LiquidityTier.LIQUID,
    ),
    CryptoAsset.UNI: CryptoAssetMetadata(
        asset=CryptoAsset.UNI, display_name="Uniswap", symbol="🦄",
        category=CryptoCategory.DEFI, liquidity_tier=LiquidityTier.LIQUID,
    ),
    CryptoAsset.DOGE: CryptoAssetMetadata(
        asset=CryptoAsset.DOGE, display_name="Dogecoin", symbol="Ð",
        category=CryptoCategory.MEME, liquidity_tier=LiquidityTier.HIGHLY_LIQUID,
    ),
    CryptoAsset.SHIB: CryptoAssetMetadata(
        asset=CryptoAsset.SHIB, display_name="Shiba Inu", symbol="SHIB",
        category=CryptoCategory.MEME, liquidity_tier=LiquidityTier.LIQUID,
    ),
    CryptoAsset.USDT: CryptoAssetMetadata(
        asset=CryptoAsset.USDT, display_name="Tether", symbol="₮",
        category=CryptoCategory.STABLECOIN, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        is_stablecoin=True,
        description="Largest stablecoin by market cap; USD-pegged.",
    ),
    CryptoAsset.USDC: CryptoAssetMetadata(
        asset=CryptoAsset.USDC, display_name="USD Coin", symbol="$",
        category=CryptoCategory.STABLECOIN, liquidity_tier=LiquidityTier.ULTRA_LIQUID,
        is_stablecoin=True,
        description="Regulated stablecoin; Circle-issued; USD-pegged.",
    ),
}
