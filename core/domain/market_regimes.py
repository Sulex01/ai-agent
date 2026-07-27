"""Market regimes, economic cycles, and monetary policy domain."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from core.domain.currencies import Currency
from core.domain.enums import (
    AssetClass,
    EconomicCyclePhase,
    MarketRegime,
    PolicyStance,
    PolicyTool,
    SentimentBias,
)


# ===========================================================================
# MARKET REGIME METADATA
# ===========================================================================


class MarketRegimeMetadata(BaseModel):
    """Describes the characteristics of a macro market regime."""

    model_config = ConfigDict(frozen=True)

    regime: MarketRegime
    display_name: str
    sentiment: SentimentBias
    description: str
    bullish_assets: list[str] = Field(default_factory=list)
    bearish_assets: list[str] = Field(default_factory=list)
    typical_duration_months: str = Field(default="")
    historical_examples: list[str] = Field(default_factory=list)


REGIME_REGISTRY: dict[MarketRegime, MarketRegimeMetadata] = {
    MarketRegime.RISK_ON: MarketRegimeMetadata(
        regime=MarketRegime.RISK_ON, display_name="Risk-On",
        sentiment=SentimentBias.RISK_ON,
        description="Investors are confident; capital flows into high-beta assets.",
        bullish_assets=["Equities", "AUD", "NZD", "EM FX", "Copper", "Oil"],
        bearish_assets=["USD", "JPY", "CHF", "Gold", "US Treasuries"],
        typical_duration_months="6–24",
        historical_examples=["2009–2011 post-GFC recovery", "2020–2021 COVID stimulus rally"],
    ),
    MarketRegime.RISK_OFF: MarketRegimeMetadata(
        regime=MarketRegime.RISK_OFF, display_name="Risk-Off",
        sentiment=SentimentBias.RISK_OFF,
        description="Investors seek safety; capital flows into defensive assets.",
        bullish_assets=["JPY", "CHF", "USD", "Gold", "US Treasuries", "VIX"],
        bearish_assets=["AUD", "NZD", "EM FX", "Equities", "Oil", "Copper"],
        typical_duration_months="1–6",
        historical_examples=["2008 GFC", "COVID March 2020 crash", "2022 Ukraine invasion"],
    ),
    MarketRegime.INFLATIONARY: MarketRegimeMetadata(
        regime=MarketRegime.INFLATIONARY, display_name="Inflationary",
        sentiment=SentimentBias.NEUTRAL,
        description="Rising prices lead central banks to tighten monetary policy.",
        bullish_assets=["Commodities", "Gold", "TIPS", "Real assets", "Energy stocks"],
        bearish_assets=["Long-duration bonds", "Growth stocks", "Rate-sensitive FX"],
        historical_examples=["1970s oil shock", "2021–2022 post-COVID inflation"],
    ),
    MarketRegime.DEFLATIONARY: MarketRegimeMetadata(
        regime=MarketRegime.DEFLATIONARY, display_name="Deflationary",
        sentiment=SentimentBias.RISK_OFF,
        description="Falling prices; central banks ease aggressively.",
        bullish_assets=["Long-duration bonds", "JPY", "CHF"],
        bearish_assets=["Commodities", "EM FX", "Bank stocks"],
        historical_examples=["Japan 1990s", "2008–2009 GFC deflation fear"],
    ),
    MarketRegime.EXPANSION: MarketRegimeMetadata(
        regime=MarketRegime.EXPANSION, display_name="Expansion",
        sentiment=SentimentBias.RISK_ON,
        description="Economy growing above trend; employment rising; earnings accelerating.",
        bullish_assets=["Equities", "Cyclicals", "EM FX", "Commodities"],
        bearish_assets=["Bonds (rising rates)", "Defensive sectors"],
        historical_examples=["2016–2019 Goldilocks", "2010–2015 post-GFC expansion"],
    ),
    MarketRegime.RECESSION: MarketRegimeMetadata(
        regime=MarketRegime.RECESSION, display_name="Recession",
        sentiment=SentimentBias.RISK_OFF,
        description="Two consecutive quarters of negative GDP growth.",
        bullish_assets=["Bonds", "USD", "Defensives", "Gold"],
        bearish_assets=["Cyclicals", "EM", "Commodities", "High yield"],
        historical_examples=["2001 dot-com bust", "2008 GFC", "2020 COVID"],
    ),
    MarketRegime.STAGFLATION: MarketRegimeMetadata(
        regime=MarketRegime.STAGFLATION, display_name="Stagflation",
        sentiment=SentimentBias.RISK_OFF,
        description="High inflation + low/negative growth — worst of both worlds for CB.",
        bullish_assets=["Commodities", "Gold", "TIPS", "Energy"],
        bearish_assets=["Equities", "Long bonds", "EM FX", "Discretionary"],
        historical_examples=["1970s US stagflation", "UK 2022–2023"],
    ),
    MarketRegime.RECOVERY: MarketRegimeMetadata(
        regime=MarketRegime.RECOVERY, display_name="Recovery",
        sentiment=SentimentBias.RISK_ON,
        description="Economy rebounding from trough; early-cycle dynamics.",
        bullish_assets=["Small caps", "Cyclicals", "EM", "Commodities"],
        bearish_assets=["Defensives", "USD (if Fed easing)"],
        historical_examples=["2009 H2 recovery", "2020 Q2–Q4 V-shape recovery"],
    ),
    MarketRegime.CRISIS: MarketRegimeMetadata(
        regime=MarketRegime.CRISIS, display_name="Crisis",
        sentiment=SentimentBias.RISK_OFF,
        description="Acute systemic stress; liquidity drying up; forced selling.",
        bullish_assets=["USD (initially)", "US Treasuries", "Cash"],
        bearish_assets=["All risk assets", "EM FX", "Crypto", "Commodities"],
        historical_examples=["2008 Lehman collapse", "COVID March 2020", "SVB March 2023"],
    ),
    MarketRegime.LIQUIDITY_DRIVEN: MarketRegimeMetadata(
        regime=MarketRegime.LIQUIDITY_DRIVEN, display_name="Liquidity-Driven",
        sentiment=SentimentBias.RISK_ON,
        description="Central bank balance sheet expansion drives asset prices higher.",
        bullish_assets=["All risk assets", "Gold", "Crypto", "Real estate"],
        bearish_assets=["Cash", "Short-duration bonds"],
        historical_examples=["2009–2014 QE era", "2020–2021 pandemic QE"],
    ),
}


# ===========================================================================
# ECONOMIC CYCLE
# ===========================================================================


class EconomicCycleMetadata(BaseModel):
    """Describes a phase of the economic cycle."""

    model_config = ConfigDict(frozen=True)

    phase: EconomicCyclePhase
    display_name: str
    description: str
    typical_gdp_growth: str
    typical_inflation: str
    typical_unemployment: str
    cb_policy_bias: PolicyStance
    leading_indicators: list[str] = Field(default_factory=list)
    duration_range_months: str = Field(default="")


CYCLE_REGISTRY: dict[EconomicCyclePhase, EconomicCycleMetadata] = {
    EconomicCyclePhase.EXPANSION: EconomicCycleMetadata(
        phase=EconomicCyclePhase.EXPANSION, display_name="Expansion",
        description="Economy growing, employment rising, consumer spending healthy.",
        typical_gdp_growth="+2% to +4%", typical_inflation="2%–3%",
        typical_unemployment="3.5%–5%", cb_policy_bias=PolicyStance.NEUTRAL,
        leading_indicators=["Rising PMI", "Increasing building permits", "Consumer confidence up"],
        duration_range_months="24–84",
    ),
    EconomicCyclePhase.PEAK: EconomicCycleMetadata(
        phase=EconomicCyclePhase.PEAK, display_name="Peak",
        description="Growth at maximum rate; inflation rising; CB tightening aggressively.",
        typical_gdp_growth="+3% to +5%", typical_inflation=">3%",
        typical_unemployment="<4%", cb_policy_bias=PolicyStance.HAWKISH,
        leading_indicators=["PMI at highs", "Yield curve flattening", "Credit spreads tightening"],
        duration_range_months="3–12",
    ),
    EconomicCyclePhase.CONTRACTION: EconomicCycleMetadata(
        phase=EconomicCyclePhase.CONTRACTION, display_name="Contraction",
        description="GDP declining; unemployment rising; corporate earnings falling.",
        typical_gdp_growth="-1% to +1%", typical_inflation="Falling",
        typical_unemployment="5%–8%", cb_policy_bias=PolicyStance.DOVISH,
        leading_indicators=["PMI < 50", "Inverted yield curve", "Rising jobless claims"],
        duration_range_months="6–18",
    ),
    EconomicCyclePhase.TROUGH: EconomicCycleMetadata(
        phase=EconomicCyclePhase.TROUGH, display_name="Trough",
        description="Economic bottom; GDP at lowest point; CB at maximum easing.",
        typical_gdp_growth="< 0%", typical_inflation="Very low",
        typical_unemployment="High (7%+)", cb_policy_bias=PolicyStance.EMERGENCY_EASING,
        leading_indicators=["PMI bottoming", "Central bank stimulus", "Equity markets stabilizing"],
        duration_range_months="1–6",
    ),
    EconomicCyclePhase.RECOVERY: EconomicCycleMetadata(
        phase=EconomicCyclePhase.RECOVERY, display_name="Recovery",
        description="Economy turning upward from trough; CB still accommodative.",
        typical_gdp_growth="0% to +3%", typical_inflation="Low but rising",
        typical_unemployment="Falling from highs", cb_policy_bias=PolicyStance.MILDLY_DOVISH,
        leading_indicators=["PMI rising above 50", "Housing starts improving", "Credit expansion"],
        duration_range_months="6–24",
    ),
}


# ===========================================================================
# MONETARY POLICY
# ===========================================================================


class MonetaryPolicyStanceModel(BaseModel):
    """Captures a central bank's current policy stance at a point in time.

    This model is NOT frozen — it represents current state, not structural metadata.
    """

    stance: PolicyStance
    primary_tool: PolicyTool
    rate_bias: str = Field(
        default="",
        description="Direction of rate expectations: 'hiking', 'cutting', 'pausing', 'neutral'.",
    )
    qe_active: bool = False
    qt_active: bool = False
    negative_rates_active: bool = False
    ycc_active: bool = False
    description: str = Field(default="", max_length=1000)
    effective_rate: float | None = Field(
        default=None,
        description="Current policy rate in percentage (e.g. 5.25 for 5.25%).",
    )


# Stance display names for UI
POLICY_STANCE_DESCRIPTIONS: dict[PolicyStance, str] = {
    PolicyStance.HAWKISH: "Hawkish — biased toward rate hikes; fighting inflation.",
    PolicyStance.MILDLY_HAWKISH: "Mildly Hawkish — lean toward tightening but cautious.",
    PolicyStance.NEUTRAL: "Neutral — data dependent; no clear directional bias.",
    PolicyStance.MILDLY_DOVISH: "Mildly Dovish — lean toward easing but cautious.",
    PolicyStance.DOVISH: "Dovish — biased toward rate cuts; supporting growth.",
    PolicyStance.EMERGENCY_EASING: "Emergency Easing — crisis response; rates cut aggressively.",
    PolicyStance.EMERGENCY_TIGHTENING: "Emergency Tightening — crisis hike; currency defense.",
}
