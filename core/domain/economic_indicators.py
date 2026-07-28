"""Economic indicators domain — canonical indicator definitions for FIOS.

Usage::

    from core.domain.economic_indicators import EconomicIndicator, INDICATOR_REGISTRY

    meta = INDICATOR_REGISTRY[EconomicIndicator.NFP]
    print(meta.display_name)        # "Nonfarm Payrolls"
    print(meta.importance)          # IndicatorImportance.TIER_1
    print(meta.primary_currency)    # Currency.USD
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from core.domain.currencies import Currency
from core.domain.enums import (
    AssetClass,
    IndicatorCategory,
    IndicatorFrequency,
    IndicatorImportance,
    LeadLagClassification,
    MarketImpactLevel,
)


# ---------------------------------------------------------------------------
# EconomicIndicator Enum
# ---------------------------------------------------------------------------


class EconomicIndicator(str, Enum):
    """Canonical economic indicator identifiers used throughout FIOS.

    Each value maps to a rich :class:`IndicatorMetadata` record in
    :data:`INDICATOR_REGISTRY`.
    """

    # Inflation
    CPI                 = "CPI"
    CORE_CPI            = "CORE_CPI"
    PPI                 = "PPI"
    CORE_PPI            = "CORE_PPI"
    PCE                 = "PCE"
    CORE_PCE            = "CORE_PCE"

    # Growth
    GDP                 = "GDP"
    GDP_QOQ             = "GDP_QOQ"
    GDP_YOY             = "GDP_YOY"
    INDUSTRIAL_PRODUCTION = "INDUSTRIAL_PRODUCTION"
    RETAIL_SALES        = "RETAIL_SALES"
    TRADE_BALANCE       = "TRADE_BALANCE"
    CURRENT_ACCOUNT     = "CURRENT_ACCOUNT"

    # Employment
    NFP                 = "NFP"                   # Nonfarm Payrolls
    UNEMPLOYMENT_RATE   = "UNEMPLOYMENT_RATE"
    AHE                 = "AHE"                   # Average Hourly Earnings
    ECI                 = "ECI"                   # Employment Cost Index
    EMPLOYMENT_CHANGE   = "EMPLOYMENT_CHANGE"
    JOBLESS_CLAIMS      = "JOBLESS_CLAIMS"        # Initial Claims
    CONTINUING_CLAIMS   = "CONTINUING_CLAIMS"
    ADP_EMPLOYMENT      = "ADP_EMPLOYMENT"
    JOB_OPENINGS        = "JOB_OPENINGS"           # JOLTS
    JOLTS_QUITS         = "JOLTS_QUITS"
    JOLTS_HIRES         = "JOLTS_HIRES"
    CHALLENGER_JOB_CUTS = "CHALLENGER_JOB_CUTS"
    PRODUCTIVITY        = "PRODUCTIVITY"
    UNIT_LABOR_COSTS    = "UNIT_LABOR_COSTS"

    # Manufacturing / Services
    PMI_MANUFACTURING   = "PMI_MANUFACTURING"
    PMI_SERVICES        = "PMI_SERVICES"
    PMI_COMPOSITE       = "PMI_COMPOSITE"
    ISM_MANUFACTURING   = "ISM_MANUFACTURING"
    ISM_SERVICES        = "ISM_SERVICES"
    DURABLE_GOODS       = "DURABLE_GOODS"

    # Housing & Real Estate
    HOUSING_STARTS      = "HOUSING_STARTS"
    BUILDING_PERMITS    = "BUILDING_PERMITS"
    EXISTING_HOME_SALES = "EXISTING_HOME_SALES"
    PENDING_HOME_SALES  = "PENDING_HOME_SALES"
    NEW_HOME_SALES      = "NEW_HOME_SALES"
    CASE_SHILLER        = "CASE_SHILLER"
    FHFA_HOUSE_PRICE_INDEX = "FHFA_HOUSE_PRICE_INDEX"
    MEDIAN_HOME_PRICE   = "MEDIAN_HOME_PRICE"
    MORTGAGE_APPLICATIONS = "MORTGAGE_APPLICATIONS"
    MORTGAGE_REFINANCE_INDEX = "MORTGAGE_REFINANCE_INDEX"
    MORTGAGE_RATE_30Y   = "MORTGAGE_RATE_30Y"
    MORTGAGE_RATE_15Y   = "MORTGAGE_RATE_15Y"
    MORTGAGE_SPREAD     = "MORTGAGE_SPREAD"
    CONSTRUCTION_SPENDING = "CONSTRUCTION_SPENDING"
    MONTHS_OF_SUPPLY    = "MONTHS_OF_SUPPLY"
    HOME_INVENTORY      = "HOME_INVENTORY"
    HOUSING_AFFORDABILITY_INDEX = "HOUSING_AFFORDABILITY_INDEX"
    RESIDENTIAL_INVESTMENT = "RESIDENTIAL_INVESTMENT"

    # Confidence
    CONSUMER_CONFIDENCE = "CONSUMER_CONFIDENCE"
    MICHIGAN_SENTIMENT  = "MICHIGAN_SENTIMENT"
    ZEW_SURVEY          = "ZEW_SURVEY"
    IFO_BUSINESS_CLIMATE = "IFO_BUSINESS_CLIMATE"

    # Monetary / Central Bank
    INTEREST_RATE_DECISION = "INTEREST_RATE_DECISION"
    FOMC_MINUTES        = "FOMC_MINUTES"
    PRESS_CONFERENCE    = "PRESS_CONFERENCE"
    SPEECH              = "SPEECH"
    FORWARD_GUIDANCE    = "FORWARD_GUIDANCE"
    BEIGE_BOOK          = "BEIGE_BOOK"

    # Energy
    CRUDE_INVENTORIES   = "CRUDE_INVENTORIES"
    EIA_REPORT          = "EIA_REPORT"


# ---------------------------------------------------------------------------
# IndicatorMetadata
# ---------------------------------------------------------------------------


class IndicatorMetadata(BaseModel):
    """Rich metadata for an economic indicator.

    Describes structural properties: category, importance, frequency,
    market impact, and affected assets.
    """

    model_config = ConfigDict(frozen=True)

    indicator: EconomicIndicator
    display_name: str = Field(..., description="Full display name, e.g. 'Nonfarm Payrolls'.")
    short_name: str = Field(default="", description="Market shorthand, e.g. 'NFP'.")
    category: IndicatorCategory
    importance: IndicatorImportance
    frequency: IndicatorFrequency
    primary_currency: Currency = Field(
        ...,
        description="The currency most directly affected by this indicator.",
    )
    lead_lag: LeadLagClassification
    typical_market_impact: MarketImpactLevel
    affected_asset_classes: list[AssetClass] = Field(default_factory=list)
    description: str = Field(default="", max_length=1000)
    release_source: str = Field(default="", description="Publishing agency/bureau.")
    notes: str = Field(default="")


# ---------------------------------------------------------------------------
# Indicator Registry
# ---------------------------------------------------------------------------

_FOREX_BONDS = [AssetClass.FOREX, AssetClass.BONDS]
_FOREX_BONDS_EQ = [AssetClass.FOREX, AssetClass.BONDS, AssetClass.EQUITIES]
_ALL_CLASSES = [AssetClass.FOREX, AssetClass.BONDS, AssetClass.EQUITIES, AssetClass.COMMODITIES]

INDICATOR_REGISTRY: dict[EconomicIndicator, IndicatorMetadata] = {
    # ── Inflation ─────────────────────────────────────────────────────────────
    EconomicIndicator.CPI: IndicatorMetadata(
        indicator=EconomicIndicator.CPI,
        display_name="Consumer Price Index",
        short_name="CPI",
        category=IndicatorCategory.INFLATION,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=_ALL_CLASSES,
        description="Measures the change in the price level of a basket of consumer goods and services.",
        release_source="Bureau of Labor Statistics (BLS)",
    ),
    EconomicIndicator.CORE_CPI: IndicatorMetadata(
        indicator=EconomicIndicator.CORE_CPI,
        display_name="Core Consumer Price Index (ex. Food & Energy)",
        short_name="Core CPI",
        category=IndicatorCategory.INFLATION,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=_ALL_CLASSES,
        description="CPI excluding volatile food and energy components; Fed's preferred near-term inflation signal.",
        release_source="BLS",
    ),
    EconomicIndicator.PPI: IndicatorMetadata(
        indicator=EconomicIndicator.PPI,
        display_name="Producer Price Index",
        short_name="PPI",
        category=IndicatorCategory.INFLATION,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS,
        description="Measures average change in selling prices received by domestic producers.",
        release_source="BLS",
    ),
    EconomicIndicator.CORE_PPI: IndicatorMetadata(
        indicator=EconomicIndicator.CORE_PPI,
        display_name="Core Producer Price Index (ex. Food & Energy)",
        short_name="Core PPI",
        category=IndicatorCategory.INFLATION,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS,
        release_source="BLS",
    ),
    EconomicIndicator.PCE: IndicatorMetadata(
        indicator=EconomicIndicator.PCE,
        display_name="Personal Consumption Expenditures",
        short_name="PCE",
        category=IndicatorCategory.INFLATION,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_ALL_CLASSES,
        description="The Fed's preferred inflation measure.",
        release_source="Bureau of Economic Analysis (BEA)",
    ),
    EconomicIndicator.CORE_PCE: IndicatorMetadata(
        indicator=EconomicIndicator.CORE_PCE,
        display_name="Core Personal Consumption Expenditures (ex. Food & Energy)",
        short_name="Core PCE",
        category=IndicatorCategory.INFLATION,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=_ALL_CLASSES,
        description="Fed's primary inflation target measure. 2% is the explicit Fed target.",
        release_source="BEA",
    ),

    # ── Growth ────────────────────────────────────────────────────────────────
    EconomicIndicator.GDP: IndicatorMetadata(
        indicator=EconomicIndicator.GDP,
        display_name="Gross Domestic Product",
        short_name="GDP",
        category=IndicatorCategory.GROWTH,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.QUARTERLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_ALL_CLASSES,
        description="Total monetary value of all goods and services produced within a country.",
        release_source="BEA",
    ),
    EconomicIndicator.GDP_QOQ: IndicatorMetadata(
        indicator=EconomicIndicator.GDP_QOQ,
        display_name="GDP Quarter-over-Quarter (Annualized)",
        short_name="GDP QoQ",
        category=IndicatorCategory.GROWTH,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.QUARTERLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_ALL_CLASSES,
        release_source="BEA",
    ),
    EconomicIndicator.GDP_YOY: IndicatorMetadata(
        indicator=EconomicIndicator.GDP_YOY,
        display_name="GDP Year-over-Year",
        short_name="GDP YoY",
        category=IndicatorCategory.GROWTH,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.QUARTERLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="BEA",
    ),
    EconomicIndicator.INDUSTRIAL_PRODUCTION: IndicatorMetadata(
        indicator=EconomicIndicator.INDUSTRIAL_PRODUCTION,
        display_name="Industrial Production",
        short_name="IP",
        category=IndicatorCategory.MANUFACTURING,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS_EQ,
        description="Output of industrial sector (manufacturing, mining, utilities).",
        release_source="Federal Reserve",
    ),
    EconomicIndicator.RETAIL_SALES: IndicatorMetadata(
        indicator=EconomicIndicator.RETAIL_SALES,
        display_name="Retail Sales",
        short_name="Retail Sales",
        category=IndicatorCategory.GROWTH,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS_EQ,
        description="Measures consumer spending — 70% of US GDP.",
        release_source="US Census Bureau",
    ),
    EconomicIndicator.TRADE_BALANCE: IndicatorMetadata(
        indicator=EconomicIndicator.TRADE_BALANCE,
        display_name="Trade Balance",
        short_name="Trade Balance",
        category=IndicatorCategory.TRADE,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.FOREX],
        release_source="US Census Bureau / BEA",
    ),
    EconomicIndicator.CURRENT_ACCOUNT: IndicatorMetadata(
        indicator=EconomicIndicator.CURRENT_ACCOUNT,
        display_name="Current Account Balance",
        short_name="Current Account",
        category=IndicatorCategory.TRADE,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.QUARTERLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.FOREX],
        release_source="BEA",
    ),

    # ── Employment ────────────────────────────────────────────────────────────
    EconomicIndicator.NFP: IndicatorMetadata(
        indicator=EconomicIndicator.NFP,
        display_name="Nonfarm Payrolls",
        short_name="NFP",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=_ALL_CLASSES,
        description="Monthly change in the number of employed persons (excl. farm workers). "
                    "Single most important US data release.",
        release_source="BLS",
        notes="FIOS weight: 95. Institutional tier: TIER_1.",
    ),
    EconomicIndicator.UNEMPLOYMENT_RATE: IndicatorMetadata(
        indicator=EconomicIndicator.UNEMPLOYMENT_RATE,
        display_name="Unemployment Rate",
        short_name="Unemployment",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="BLS",
    ),
    EconomicIndicator.AHE: IndicatorMetadata(
        indicator=EconomicIndicator.AHE,
        display_name="Average Hourly Earnings",
        short_name="AHE",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_ALL_CLASSES,
        description="Wage inflation proxy — critical for Fed's inflation outlook.",
        release_source="BLS",
    ),
    EconomicIndicator.ECI: IndicatorMetadata(
        indicator=EconomicIndicator.ECI,
        display_name="Employment Cost Index",
        short_name="ECI",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.QUARTERLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_ALL_CLASSES,
        description="Broadest measure of labor costs. Closely watched by the Fed.",
        release_source="BLS",
    ),
    EconomicIndicator.EMPLOYMENT_CHANGE: IndicatorMetadata(
        indicator=EconomicIndicator.EMPLOYMENT_CHANGE,
        display_name="Employment Change",
        short_name="Employment Change",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="Various (ADP, ABS, ONS, etc.)",
    ),
    EconomicIndicator.JOBLESS_CLAIMS: IndicatorMetadata(
        indicator=EconomicIndicator.JOBLESS_CLAIMS,
        display_name="Initial Jobless Claims",
        short_name="Jobless Claims",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS,
        release_source="US Department of Labor",
    ),
    EconomicIndicator.CONTINUING_CLAIMS: IndicatorMetadata(
        indicator=EconomicIndicator.CONTINUING_CLAIMS,
        display_name="Continuing Jobless Claims",
        short_name="Continuing Claims",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS,
        release_source="US Department of Labor",
    ),
    EconomicIndicator.ADP_EMPLOYMENT: IndicatorMetadata(
        indicator=EconomicIndicator.ADP_EMPLOYMENT,
        display_name="ADP Nonfarm Employment Change",
        short_name="ADP Employment",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="ADP",
    ),
    EconomicIndicator.JOB_OPENINGS: IndicatorMetadata(
        indicator=EconomicIndicator.JOB_OPENINGS,
        display_name="Job Openings and Labor Turnover Survey (JOLTS)",
        short_name="JOLTS",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS,
        release_source="BLS",
    ),
    EconomicIndicator.JOLTS_QUITS: IndicatorMetadata(
        indicator=EconomicIndicator.JOLTS_QUITS,
        display_name="JOLTS Quits Rate",
        short_name="JOLTS Quits",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=_FOREX_BONDS,
        description="Measures workers' willingness or ability to leave jobs.",
        release_source="BLS",
    ),
    EconomicIndicator.JOLTS_HIRES: IndicatorMetadata(
        indicator=EconomicIndicator.JOLTS_HIRES,
        display_name="JOLTS Hires Rate",
        short_name="JOLTS Hires",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=_FOREX_BONDS,
        release_source="BLS",
    ),
    EconomicIndicator.CHALLENGER_JOB_CUTS: IndicatorMetadata(
        indicator=EconomicIndicator.CHALLENGER_JOB_CUTS,
        display_name="Challenger Job Cuts",
        short_name="Challenger Job Cuts",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=_FOREX_BONDS,
        release_source="Challenger, Gray & Christmas",
    ),
    EconomicIndicator.PRODUCTIVITY: IndicatorMetadata(
        indicator=EconomicIndicator.PRODUCTIVITY,
        display_name="Nonfarm Productivity",
        short_name="Productivity",
        category=IndicatorCategory.EMPLOYMENT,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.QUARTERLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="BLS",
    ),
    EconomicIndicator.UNIT_LABOR_COSTS: IndicatorMetadata(
        indicator=EconomicIndicator.UNIT_LABOR_COSTS,
        display_name="Unit Labor Costs",
        short_name="Unit Labor Costs",
        category=IndicatorCategory.INFLATION,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.QUARTERLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS,
        description="Ratio of hourly compensation to labor productivity. Strong inflation signal.",
        release_source="BLS",
    ),

    # ── Manufacturing / Services ──────────────────────────────────────────────
    EconomicIndicator.PMI_MANUFACTURING: IndicatorMetadata(
        indicator=EconomicIndicator.PMI_MANUFACTURING,
        display_name="PMI Manufacturing",
        short_name="PMI Mfg",
        category=IndicatorCategory.MANUFACTURING,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS_EQ,
        description="Purchasing Managers' Index — above 50 = expansion, below 50 = contraction.",
        release_source="S&P Global / ISM",
    ),
    EconomicIndicator.PMI_SERVICES: IndicatorMetadata(
        indicator=EconomicIndicator.PMI_SERVICES,
        display_name="PMI Services",
        short_name="PMI Svcs",
        category=IndicatorCategory.SERVICES,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="S&P Global / ISM",
    ),
    EconomicIndicator.PMI_COMPOSITE: IndicatorMetadata(
        indicator=EconomicIndicator.PMI_COMPOSITE,
        display_name="PMI Composite",
        short_name="PMI Composite",
        category=IndicatorCategory.GROWTH,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="S&P Global",
    ),
    EconomicIndicator.ISM_MANUFACTURING: IndicatorMetadata(
        indicator=EconomicIndicator.ISM_MANUFACTURING,
        display_name="ISM Manufacturing PMI",
        short_name="ISM Mfg",
        category=IndicatorCategory.MANUFACTURING,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="Institute for Supply Management",
    ),
    EconomicIndicator.ISM_SERVICES: IndicatorMetadata(
        indicator=EconomicIndicator.ISM_SERVICES,
        display_name="ISM Services PMI",
        short_name="ISM Svcs",
        category=IndicatorCategory.SERVICES,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="ISM",
    ),
    EconomicIndicator.DURABLE_GOODS: IndicatorMetadata(
        indicator=EconomicIndicator.DURABLE_GOODS,
        display_name="Durable Goods Orders",
        short_name="Durable Goods",
        category=IndicatorCategory.MANUFACTURING,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="US Census Bureau",
    ),

    # ── Housing ───────────────────────────────────────────────────────────────
    EconomicIndicator.HOUSING_STARTS: IndicatorMetadata(
        indicator=EconomicIndicator.HOUSING_STARTS,
        display_name="Housing Starts",
        short_name="Housing Starts",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES],
        release_source="US Census Bureau",
    ),
    EconomicIndicator.BUILDING_PERMITS: IndicatorMetadata(
        indicator=EconomicIndicator.BUILDING_PERMITS,
        display_name="Building Permits",
        short_name="Building Permits",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES],
        release_source="US Census Bureau",
    ),
    EconomicIndicator.EXISTING_HOME_SALES: IndicatorMetadata(
        indicator=EconomicIndicator.EXISTING_HOME_SALES,
        display_name="Existing Home Sales",
        short_name="EHS",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES],
        release_source="National Association of Realtors",
    ),
    EconomicIndicator.PENDING_HOME_SALES: IndicatorMetadata(
        indicator=EconomicIndicator.PENDING_HOME_SALES,
        display_name="Pending Home Sales",
        short_name="PHS",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_4,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.FOREX],
        release_source="National Association of Realtors",
    ),
    EconomicIndicator.CASE_SHILLER: IndicatorMetadata(
        indicator=EconomicIndicator.CASE_SHILLER,
        display_name="Case-Shiller Home Price Index",
        short_name="Case-Shiller",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.EQUITIES],
        release_source="S&P / CoreLogic",
    ),
    EconomicIndicator.NEW_HOME_SALES: IndicatorMetadata(
        indicator=EconomicIndicator.NEW_HOME_SALES,
        display_name="New Home Sales",
        short_name="New Home Sales",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES],
        release_source="US Census Bureau",
    ),
    EconomicIndicator.FHFA_HOUSE_PRICE_INDEX: IndicatorMetadata(
        indicator=EconomicIndicator.FHFA_HOUSE_PRICE_INDEX,
        display_name="FHFA House Price Index",
        short_name="FHFA HPI",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.EQUITIES],
        release_source="Federal Housing Finance Agency",
    ),
    EconomicIndicator.MEDIAN_HOME_PRICE: IndicatorMetadata(
        indicator=EconomicIndicator.MEDIAN_HOME_PRICE,
        display_name="Median Home Price",
        short_name="Median Home Price",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.EQUITIES],
        release_source="National Association of Realtors",
    ),
    EconomicIndicator.MORTGAGE_APPLICATIONS: IndicatorMetadata(
        indicator=EconomicIndicator.MORTGAGE_APPLICATIONS,
        display_name="MBA Mortgage Applications",
        short_name="Mortgage Apps",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.EQUITIES],
        release_source="Mortgage Bankers Association",
    ),
    EconomicIndicator.MORTGAGE_REFINANCE_INDEX: IndicatorMetadata(
        indicator=EconomicIndicator.MORTGAGE_REFINANCE_INDEX,
        display_name="MBA Refinance Index",
        short_name="Refi Index",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.EQUITIES],
        release_source="Mortgage Bankers Association",
    ),
    EconomicIndicator.MORTGAGE_RATE_30Y: IndicatorMetadata(
        indicator=EconomicIndicator.MORTGAGE_RATE_30Y,
        display_name="30-Year Fixed Rate Mortgage Average",
        short_name="30Y Mortgage Rate",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.EQUITIES],
        release_source="Freddie Mac",
    ),
    EconomicIndicator.MORTGAGE_RATE_15Y: IndicatorMetadata(
        indicator=EconomicIndicator.MORTGAGE_RATE_15Y,
        display_name="15-Year Fixed Rate Mortgage Average",
        short_name="15Y Mortgage Rate",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.EQUITIES],
        release_source="Freddie Mac",
    ),
    EconomicIndicator.MORTGAGE_SPREAD: IndicatorMetadata(
        indicator=EconomicIndicator.MORTGAGE_SPREAD,
        display_name="Mortgage Spread (30Y - 10Y Treasury)",
        short_name="Mortgage Spread",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.BONDS],
        release_source="Federal Reserve / Freddie Mac",
    ),
    EconomicIndicator.CONSTRUCTION_SPENDING: IndicatorMetadata(
        indicator=EconomicIndicator.CONSTRUCTION_SPENDING,
        display_name="Construction Spending",
        short_name="Construction Spending",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.EQUITIES],
        release_source="US Census Bureau",
    ),
    EconomicIndicator.MONTHS_OF_SUPPLY: IndicatorMetadata(
        indicator=EconomicIndicator.MONTHS_OF_SUPPLY,
        display_name="Months of Housing Supply",
        short_name="Months of Supply",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.EQUITIES],
        release_source="National Association of Realtors / Census",
    ),
    EconomicIndicator.HOME_INVENTORY: IndicatorMetadata(
        indicator=EconomicIndicator.HOME_INVENTORY,
        display_name="Home Inventory",
        short_name="Housing Inventory",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.EQUITIES],
        release_source="National Association of Realtors / Census",
    ),
    EconomicIndicator.HOUSING_AFFORDABILITY_INDEX: IndicatorMetadata(
        indicator=EconomicIndicator.HOUSING_AFFORDABILITY_INDEX,
        display_name="Housing Affordability Index",
        short_name="Affordability Index",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_3,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.LOW,
        affected_asset_classes=[AssetClass.EQUITIES],
        release_source="National Association of Realtors",
    ),
    EconomicIndicator.RESIDENTIAL_INVESTMENT: IndicatorMetadata(
        indicator=EconomicIndicator.RESIDENTIAL_INVESTMENT,
        display_name="Residential Investment",
        short_name="Residential Investment",
        category=IndicatorCategory.HOUSING,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.QUARTERLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.EQUITIES, AssetClass.FOREX],
        release_source="BEA",
    ),

    # ── Confidence ────────────────────────────────────────────────────────────
    EconomicIndicator.CONSUMER_CONFIDENCE: IndicatorMetadata(
        indicator=EconomicIndicator.CONSUMER_CONFIDENCE,
        display_name="Consumer Confidence Index",
        short_name="Consumer Confidence",
        category=IndicatorCategory.CONFIDENCE,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="Conference Board",
    ),
    EconomicIndicator.MICHIGAN_SENTIMENT: IndicatorMetadata(
        indicator=EconomicIndicator.MICHIGAN_SENTIMENT,
        display_name="University of Michigan Consumer Sentiment",
        short_name="UoM Sentiment",
        category=IndicatorCategory.CONFIDENCE,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS_EQ,
        release_source="University of Michigan",
    ),
    EconomicIndicator.ZEW_SURVEY: IndicatorMetadata(
        indicator=EconomicIndicator.ZEW_SURVEY,
        display_name="ZEW Economic Sentiment Survey",
        short_name="ZEW",
        category=IndicatorCategory.CONFIDENCE,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.EUR,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES],
        release_source="ZEW (Centre for European Economic Research)",
    ),
    EconomicIndicator.IFO_BUSINESS_CLIMATE: IndicatorMetadata(
        indicator=EconomicIndicator.IFO_BUSINESS_CLIMATE,
        display_name="Ifo Business Climate Index",
        short_name="Ifo",
        category=IndicatorCategory.CONFIDENCE,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.EUR,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES],
        release_source="ifo Institute (Munich)",
    ),

    # ── Monetary / Central Bank ───────────────────────────────────────────────
    EconomicIndicator.INTEREST_RATE_DECISION: IndicatorMetadata(
        indicator=EconomicIndicator.INTEREST_RATE_DECISION,
        display_name="Interest Rate Decision",
        short_name="Rate Decision",
        category=IndicatorCategory.MONETARY,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=_ALL_CLASSES,
        description="Central bank benchmark rate announcement.",
        notes="FIOS weight: 100 (highest possible). Governs all other rate markets.",
    ),
    EconomicIndicator.FOMC_MINUTES: IndicatorMetadata(
        indicator=EconomicIndicator.FOMC_MINUTES,
        display_name="FOMC Meeting Minutes",
        short_name="FOMC Minutes",
        category=IndicatorCategory.MONETARY,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,   # 8x per year; closest to monthly
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LAGGING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_ALL_CLASSES,
        release_source="Federal Reserve",
    ),
    EconomicIndicator.PRESS_CONFERENCE: IndicatorMetadata(
        indicator=EconomicIndicator.PRESS_CONFERENCE,
        display_name="Central Bank Press Conference",
        short_name="Press Conference",
        category=IndicatorCategory.MONETARY,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.MONTHLY,   # Follows rate decision schedule
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=_ALL_CLASSES,
        description="Live Q&A after rate decision — often more impactful than the decision itself.",
    ),
    EconomicIndicator.SPEECH: IndicatorMetadata(
        indicator=EconomicIndicator.SPEECH,
        display_name="Central Bank Official Speech",
        short_name="CB Speech",
        category=IndicatorCategory.MONETARY,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.AD_HOC,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS,
        description="Speeches by central bank officials can signal future policy shifts.",
    ),
    EconomicIndicator.FORWARD_GUIDANCE: IndicatorMetadata(
        indicator=EconomicIndicator.FORWARD_GUIDANCE,
        display_name="Forward Guidance",
        short_name="Forward Guidance",
        category=IndicatorCategory.MONETARY,
        importance=IndicatorImportance.TIER_1,
        frequency=IndicatorFrequency.AD_HOC,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.LEADING,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=_ALL_CLASSES,
    ),
    EconomicIndicator.BEIGE_BOOK: IndicatorMetadata(
        indicator=EconomicIndicator.BEIGE_BOOK,
        display_name="Fed Beige Book",
        short_name="Beige Book",
        category=IndicatorCategory.MONETARY,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.MONTHLY,   # 8x per year before each FOMC
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=_FOREX_BONDS,
        description="Qualitative summary of US economic conditions from 12 Federal Reserve districts.",
        release_source="Federal Reserve",
    ),

    # ── Energy ────────────────────────────────────────────────────────────────
    EconomicIndicator.CRUDE_INVENTORIES: IndicatorMetadata(
        indicator=EconomicIndicator.CRUDE_INVENTORIES,
        display_name="Crude Oil Inventories",
        short_name="Crude Inventories",
        category=IndicatorCategory.ENERGY,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=[AssetClass.COMMODITIES, AssetClass.FOREX],
        release_source="EIA",
    ),
    EconomicIndicator.EIA_REPORT: IndicatorMetadata(
        indicator=EconomicIndicator.EIA_REPORT,
        display_name="EIA Petroleum Status Report",
        short_name="EIA Report",
        category=IndicatorCategory.ENERGY,
        importance=IndicatorImportance.TIER_2,
        frequency=IndicatorFrequency.WEEKLY,
        primary_currency=Currency.USD,
        lead_lag=LeadLagClassification.COINCIDENT,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=[AssetClass.COMMODITIES, AssetClass.FOREX],
        release_source="Energy Information Administration",
    ),
}


# ---------------------------------------------------------------------------
# Lookup helpers
# ---------------------------------------------------------------------------


def get_indicator_metadata(indicator: EconomicIndicator) -> IndicatorMetadata:
    """Return metadata for an :class:`EconomicIndicator`.

    Raises
    ------
    UnknownIndicatorError
    """
    from core.domain.exceptions import UnknownIndicatorError
    if indicator not in INDICATOR_REGISTRY:
        raise UnknownIndicatorError(indicator.value)
    return INDICATOR_REGISTRY[indicator]


def get_tier1_indicators() -> list[EconomicIndicator]:
    """Return all TIER_1 (market-moving) indicators."""
    return [
        ind for ind, meta in INDICATOR_REGISTRY.items()
        if meta.importance == IndicatorImportance.TIER_1
    ]


def get_indicators_by_currency(currency: Currency) -> list[EconomicIndicator]:
    """Return all indicators whose primary currency matches."""
    return [
        ind for ind, meta in INDICATOR_REGISTRY.items()
        if meta.primary_currency == currency
    ]


def get_indicators_by_category(category: IndicatorCategory) -> list[EconomicIndicator]:
    """Return all indicators in a given category."""
    return [
        ind for ind, meta in INDICATOR_REGISTRY.items()
        if meta.category == category
    ]
