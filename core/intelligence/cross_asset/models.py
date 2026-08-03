"""Domain models for the Cross-Asset Intelligence Engine (Sprint 20)."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------
# Enumerations
# ------------------------------------------------------------------

class AssetClass(str, Enum):
    FX = "FX"
    RATES = "Rates"
    BONDS = "Bonds"
    EQUITIES = "Equities"
    COMMODITIES = "Commodities"
    CREDIT = "Credit"
    VOLATILITY = "Volatility"
    LIQUIDITY = "Liquidity"


class TransmissionOrder(str, Enum):
    FIRST_ORDER = "FirstOrder"
    SECOND_ORDER = "SecondOrder"
    THIRD_ORDER = "ThirdOrder"


class YieldCurveState(str, Enum):
    BULL_STEEPENING = "BullSteepening"
    BEAR_STEEPENING = "BearSteepening"
    BULL_FLATTENING = "BullFlattening"
    BEAR_FLATTENING = "BearFlattening"
    INVERTED = "Inverted"
    NORMAL = "Normal"


class LiquidityState(str, Enum):
    ABUNDANT = "Abundant"
    NEUTRAL = "Neutral"
    TIGHT = "Tight"
    CRISIS = "Crisis"


class CapitalFlowState(str, Enum):
    RISK_ON = "RiskOn"
    RISK_OFF = "RiskOff"
    FLIGHT_TO_SAFETY = "FlightToSafety"
    CARRY_TRADE = "CarryTrade"
    REPATRIATION = "Repatriation"


class SectorState(str, Enum):
    LEADING = "Leading"
    IMPROVING = "Improving"
    NEUTRAL = "Neutral"
    WEAKENING = "Weakening"
    LAGGING = "Lagging"


class CorrelationState(str, Enum):
    POSITIVE = "Positive"
    NEGATIVE = "Negative"
    BROKEN = "Broken"
    REGIME_SHIFT = "RegimeShift"


class VolatilityState(str, Enum):
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    EXTREME = "Extreme"


# ------------------------------------------------------------------
# Transmission Graph & Reasoning Models
# ------------------------------------------------------------------

class TransmissionNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    node_id: str
    asset_class: AssetClass
    asset_symbol: str
    description: str
    impact_direction: str  # e.g., "Bullish", "Bearish", "Neutral"
    impact_magnitude: float  # 0.0 to 100.0


class TransmissionEdge(BaseModel):
    model_config = ConfigDict(frozen=True)

    source_id: str
    target_id: str
    order: TransmissionOrder
    mechanism: str
    strength: float  # 0.0 to 100.0
    explanation: str


class TransmissionGraph(BaseModel):
    model_config = ConfigDict(frozen=True)

    nodes: list[TransmissionNode]
    edges: list[TransmissionEdge]
    primary_driver: str


class ReasoningNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    step_number: int
    trigger: str
    affected_asset: str
    order: TransmissionOrder
    rationale: str


class ReasoningGraph(BaseModel):
    model_config = ConfigDict(frozen=True)

    nodes: list[ReasoningNode]
    summary_chain: str


# ------------------------------------------------------------------
# Asset Class Specific & Engine Models
# ------------------------------------------------------------------

class AssetTransmission(BaseModel):
    model_config = ConfigDict(frozen=True)

    asset: str
    asset_class: AssetClass
    expected_direction: str
    first_order_effect: str
    second_order_effect: str
    third_order_effect: str
    confidence: float


class CapitalFlow(BaseModel):
    model_config = ConfigDict(frozen=True)

    state: CapitalFlowState
    drivers: list[str]
    destinations: list[str]
    source_regions: list[str]
    strength: float  # 0 to 100
    confidence: float


class LiquidityFlow(BaseModel):
    model_config = ConfigDict(frozen=True)

    state: LiquidityState
    dollar_liquidity_score: float
    fed_balance_sheet_trend: str
    funding_market_stress: str
    repo_rate_spread_bps: float
    reserves_level: str
    explanation: str


class CorrelationPair(BaseModel):
    model_config = ConfigDict(frozen=True)

    pair_name: str  # e.g., "USD_vs_Gold"
    asset_a: str
    asset_b: str
    correlation_coefficient: float  # -1.0 to 1.0
    state: CorrelationState
    historical_baseline: float
    is_anomaly: bool


class CorrelationMatrix(BaseModel):
    model_config = ConfigDict(frozen=True)

    pairs: list[CorrelationPair]
    regime_shift_detected: bool
    broken_correlations: list[str]


class YieldCurveStateReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    state: YieldCurveState
    spread_2y10y_bps: float
    spread_3m10y_bps: float
    bank_margin_impact: str
    utility_impact: str
    growth_equity_impact: str
    housing_impact: str
    dollar_impact: str
    gold_impact: str
    summary: str


class SectorRotation(BaseModel):
    model_config = ConfigDict(frozen=True)

    sector_states: dict[str, SectorState]  # GICS sectors -> SectorState
    market_cap_leadership: dict[str, str]  # Mega/Large/Mid/Small -> State
    leading_sectors: list[str]
    lagging_sectors: list[str]
    rotation_theme: str


class CommodityState(BaseModel):
    model_config = ConfigDict(frozen=True)

    gold_bias: str
    silver_bias: str
    oil_bias: str
    natgas_bias: str
    copper_bias: str
    agriculture_bias: str
    inflation_sensitivity: float
    growth_sensitivity: float
    dollar_sensitivity: float
    safe_haven_score: float


class CurrencyState(BaseModel):
    model_config = ConfigDict(frozen=True)

    usd_bias: str
    eur_bias: str
    gbp_bias: str
    jpy_bias: str
    chf_bias: str
    cad_bias: str
    aud_bias: str
    nzd_bias: str
    cnh_bias: str
    safe_haven_currency: str
    carry_currency: str
    funding_currency: str
    growth_currency: str
    commodity_currency: str


class EquityState(BaseModel):
    model_config = ConfigDict(frozen=True)

    sp500_bias: str
    nasdaq_bias: str
    dow_bias: str
    russell2000_bias: str
    factor_growth_bias: str
    factor_value_bias: str
    factor_quality_bias: str
    factor_momentum_bias: str
    factor_defensive_bias: str
    factor_cyclical_bias: str
    summary: str


class BondState(BaseModel):
    model_config = ConfigDict(frozen=True)

    yield_2y_bias: str
    yield_5y_bias: str
    yield_10y_bias: str
    yield_30y_bias: str
    credit_ig_spread_bias: str
    credit_hy_spread_bias: str
    duration_risk: str
    summary: str


class VolatilityStateReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    vix_state: VolatilityState
    move_state: VolatilityState
    fx_vol_state: VolatilityState
    commodity_vol_state: VolatilityState
    rates_vol_state: VolatilityState
    overall_volatility_regime: VolatilityState
    stress_level_pct: float


class RelativeValueReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    gold_vs_silver: str  # Cheap / Fair / Expensive
    growth_vs_value: str
    usd_vs_eur: str
    oil_vs_copper: str
    yield_10y_vs_2y: str
    hy_vs_ig_spread: str
    top_relative_trade_idea: str


class CrossAssetScore(BaseModel):
    model_config = ConfigDict(frozen=True)

    composite_score: float  # 0 to 100
    market_health_score: float
    liquidity_score: float
    capital_flow_score: float
    risk_score: float
    transmission_strength: float
    correlation_stability: float
    grade: str


# ------------------------------------------------------------------
# Report & Dashboard Models
# ------------------------------------------------------------------

class CrossAssetDashboard(BaseModel):
    model_config = ConfigDict(frozen=True)

    timestamp: datetime = Field(default_factory=utc_now)
    executive_summary: str
    top_risks: list[str]
    top_opportunities: list[str]
    current_liquidity: LiquidityState
    current_yield_curve: YieldCurveState
    capital_flow_state: CapitalFlowState
    sector_rotation_summary: str
    fx_bias: str
    commodity_bias: str
    bond_bias: str
    equity_bias: str
    cross_asset_health: str


class CrossAssetReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    report_id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(default_factory=utc_now)
    transmissions: list[AssetTransmission]
    transmission_graph: TransmissionGraph
    reasoning_graph: ReasoningGraph
    correlation_matrix: CorrelationMatrix
    capital_flow: CapitalFlow
    liquidity: LiquidityFlow
    yield_curve: YieldCurveStateReport
    sector_rotation: SectorRotation
    commodity_state: CommodityState
    currency_state: CurrencyState
    equity_state: EquityState
    bond_state: BondState
    volatility: VolatilityStateReport
    relative_value: RelativeValueReport
    score: CrossAssetScore
    dashboard: CrossAssetDashboard
