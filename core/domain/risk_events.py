"""Macro risk events domain — typed tail-risk event definitions."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from core.domain.enums import AssetClass, ExpectedDuration, MarketImpactLevel, RiskEventType, RiskSeverityLevel


class RiskEventModel(BaseModel):
    """Typed model for a macro tail-risk or geopolitical event.

    This model describes the *class* of risk event, not a specific
    live occurrence.  For live events, use the risk event tracking
    system (Sprint 5+).
    """

    model_config = ConfigDict(frozen=True)

    event_type: RiskEventType
    display_name: str
    severity: RiskSeverityLevel
    expected_duration: ExpectedDuration
    typical_market_impact: MarketImpactLevel
    affected_asset_classes: list[AssetClass] = Field(default_factory=list)
    primary_affected_currencies: list[str] = Field(
        default_factory=list,
        description="Currency ISO codes most directly affected.",
    )
    bullish_assets: list[str] = Field(
        default_factory=list,
        description="Assets that typically rally during this event type.",
    )
    bearish_assets: list[str] = Field(
        default_factory=list,
        description="Assets that typically fall during this event type.",
    )
    historical_examples: list[str] = Field(default_factory=list)
    description: str = Field(default="", max_length=2000)


RISK_EVENT_REGISTRY: dict[RiskEventType, RiskEventModel] = {
    RiskEventType.ELECTION: RiskEventModel(
        event_type=RiskEventType.ELECTION,
        display_name="National Election",
        severity=RiskSeverityLevel.HIGH,
        expected_duration=ExpectedDuration.MEDIUM_TERM,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES, AssetClass.BONDS],
        primary_affected_currencies=["USD", "EUR", "GBP"],
        bullish_assets=["VIX", "Safe havens during uncertainty"],
        bearish_assets=["Domestic equity if surprise result"],
        historical_examples=["Trump 2016", "Brexit 2016", "French 2022"],
        description="Political elections create policy uncertainty. FX vol typically rises 2 weeks before.",
    ),
    RiskEventType.WAR: RiskEventModel(
        event_type=RiskEventType.WAR,
        display_name="Armed Conflict / War",
        severity=RiskSeverityLevel.SYSTEMIC,
        expected_duration=ExpectedDuration.LONG_TERM,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.COMMODITIES, AssetClass.BONDS, AssetClass.EQUITIES],
        primary_affected_currencies=["USD", "RUB", "UAH"],
        bullish_assets=["Gold", "Oil", "USD", "CHF", "JPY", "Defense stocks"],
        bearish_assets=["EUR", "Risk assets", "Regional equities"],
        historical_examples=["Ukraine invasion Feb 2022", "Gulf War 1990"],
        description="Wars trigger risk-off; oil and defense stocks benefit; affected regional currencies collapse.",
    ),
    RiskEventType.SANCTIONS: RiskEventModel(
        event_type=RiskEventType.SANCTIONS,
        display_name="Economic Sanctions",
        severity=RiskSeverityLevel.HIGH,
        expected_duration=ExpectedDuration.LONG_TERM,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.COMMODITIES],
        primary_affected_currencies=["RUB", "IRR", "CNY"],
        bullish_assets=["Commodities if supply disrupted", "USD"],
        bearish_assets=["Sanctioned currency", "Domestic assets"],
        historical_examples=["Russia 2022 SWIFT ban", "Iran oil sanctions"],
        description="Sanctions restrict trade and FX access; commodity supply disruptions common.",
    ),
    RiskEventType.PANDEMIC: RiskEventModel(
        event_type=RiskEventType.PANDEMIC,
        display_name="Pandemic",
        severity=RiskSeverityLevel.SYSTEMIC,
        expected_duration=ExpectedDuration.LONG_TERM,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES, AssetClass.BONDS, AssetClass.COMMODITIES],
        primary_affected_currencies=["USD", "JPY", "CHF"],
        bullish_assets=["USD (initially)", "Bonds", "Tech", "Healthcare", "Gold"],
        bearish_assets=["Oil", "Travel/Leisure equities", "EM FX", "Risk assets"],
        historical_examples=["COVID-19 2020"],
        description="Global supply chains disrupted; massive CB easing follows; initial deflationary shock.",
    ),
    RiskEventType.BANK_FAILURE: RiskEventModel(
        event_type=RiskEventType.BANK_FAILURE,
        display_name="Bank Failure / Banking Crisis",
        severity=RiskSeverityLevel.CRITICAL,
        expected_duration=ExpectedDuration.MEDIUM_TERM,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=[AssetClass.EQUITIES, AssetClass.BONDS, AssetClass.FOREX],
        primary_affected_currencies=["USD", "EUR"],
        bullish_assets=["USD", "JPY", "CHF", "Gold", "Short-term Treasuries"],
        bearish_assets=["Bank stocks", "EUR", "Risk assets", "High yield"],
        historical_examples=["Lehman Brothers 2008", "SVB March 2023", "Credit Suisse 2023"],
        description="Contagion risk triggers bank runs; CB emergency lending programs follow.",
    ),
    RiskEventType.DEBT_CRISIS: RiskEventModel(
        event_type=RiskEventType.DEBT_CRISIS,
        display_name="Sovereign Debt Crisis",
        severity=RiskSeverityLevel.SYSTEMIC,
        expected_duration=ExpectedDuration.LONG_TERM,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.FOREX, AssetClass.EQUITIES],
        primary_affected_currencies=["EUR", "GBP", "EM FX"],
        bullish_assets=["USD", "German Bunds", "JPY", "Gold"],
        bearish_assets=["Peripheral bonds (Italy, Spain)", "EUR", "EM FX"],
        historical_examples=["Eurozone crisis 2010–2012", "Greece 2015", "UK LDI crisis 2022"],
        description="Rising borrowing costs; yield spread blowouts; ECB/IMF intervention.",
    ),
    RiskEventType.TRADE_WAR: RiskEventModel(
        event_type=RiskEventType.TRADE_WAR,
        display_name="Trade War / Tariff Escalation",
        severity=RiskSeverityLevel.HIGH,
        expected_duration=ExpectedDuration.LONG_TERM,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES, AssetClass.COMMODITIES],
        primary_affected_currencies=["CNY", "USD", "CAD", "MXN"],
        bullish_assets=["Domestic producers", "Defense", "Gold"],
        bearish_assets=["Export-driven equities", "Global trade currencies"],
        historical_examples=["US-China trade war 2018–2019", "US tariffs 2025"],
        description="Tariffs raise costs; disrupt supply chains; inflationary; CNY devaluation risk.",
    ),
    RiskEventType.NATURAL_DISASTER: RiskEventModel(
        event_type=RiskEventType.NATURAL_DISASTER,
        display_name="Natural Disaster",
        severity=RiskSeverityLevel.MEDIUM,
        expected_duration=ExpectedDuration.SHORT_TERM,
        typical_market_impact=MarketImpactLevel.MEDIUM,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES, AssetClass.COMMODITIES],
        primary_affected_currencies=["JPY", "AUD", "NZD"],
        bullish_assets=["Reconstruction stocks", "Agriculture (if crop damage)"],
        bearish_assets=["Regional equities", "Domestic currency"],
        historical_examples=["Japan Tohoku 2011", "Hurricane Katrina 2005"],
    ),
    RiskEventType.POLITICAL_CRISIS: RiskEventModel(
        event_type=RiskEventType.POLITICAL_CRISIS,
        display_name="Political Crisis",
        severity=RiskSeverityLevel.HIGH,
        expected_duration=ExpectedDuration.MEDIUM_TERM,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=[AssetClass.FOREX, AssetClass.EQUITIES, AssetClass.BONDS],
        primary_affected_currencies=["GBP", "TRY", "BRL"],
        bullish_assets=["Safe havens", "VIX"],
        bearish_assets=["Domestic currency", "Sovereign bonds"],
        historical_examples=["Brexit chaos 2019", "Turkey coup 2016", "Brazil impeachment 2016"],
    ),
    RiskEventType.CYBER_ATTACK: RiskEventModel(
        event_type=RiskEventType.CYBER_ATTACK,
        display_name="Major Cyber Attack",
        severity=RiskSeverityLevel.HIGH,
        expected_duration=ExpectedDuration.SHORT_TERM,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=[AssetClass.EQUITIES, AssetClass.FOREX],
        primary_affected_currencies=["USD"],
        bullish_assets=["Cybersecurity stocks"],
        bearish_assets=["Affected sector equities"],
        historical_examples=["Colonial Pipeline 2021", "SolarWinds 2020"],
    ),
    RiskEventType.CREDIT_DOWNGRADE: RiskEventModel(
        event_type=RiskEventType.CREDIT_DOWNGRADE,
        display_name="Sovereign Credit Rating Downgrade",
        severity=RiskSeverityLevel.HIGH,
        expected_duration=ExpectedDuration.MEDIUM_TERM,
        typical_market_impact=MarketImpactLevel.HIGH,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.FOREX, AssetClass.EQUITIES],
        primary_affected_currencies=["USD", "GBP"],
        bullish_assets=["Gold", "Safe-haven currencies"],
        bearish_assets=["Downgraded nation's bonds", "Domestic currency"],
        historical_examples=["US Fitch downgrade Aug 2023", "UK mini-budget Gilt crisis 2022"],
    ),
    RiskEventType.SOVEREIGN_DEFAULT: RiskEventModel(
        event_type=RiskEventType.SOVEREIGN_DEFAULT,
        display_name="Sovereign Default",
        severity=RiskSeverityLevel.SYSTEMIC,
        expected_duration=ExpectedDuration.STRUCTURAL,
        typical_market_impact=MarketImpactLevel.CRITICAL,
        affected_asset_classes=[AssetClass.BONDS, AssetClass.FOREX, AssetClass.EQUITIES],
        primary_affected_currencies=["USD", "EUR", "EM FX"],
        bullish_assets=["USD", "Gold", "Core Treasuries"],
        bearish_assets=["EM bonds", "Local currency", "Regional banks"],
        historical_examples=["Greece 2012 PSI", "Argentina 2001", "Sri Lanka 2022"],
        description="Nation unable to service debt; IMF intervention typical; contagion risk.",
    ),
}


def get_risk_event_metadata(event_type: RiskEventType) -> RiskEventModel:
    """Return metadata for a :class:`RiskEventType`."""
    if event_type not in RISK_EVENT_REGISTRY:
        raise KeyError(f"Unknown risk event type: {event_type!r}")
    return RISK_EVENT_REGISTRY[event_type]


def get_systemic_risk_events() -> list[RiskEventType]:
    """Return event types classified as systemic severity."""
    return [t for t, m in RISK_EVENT_REGISTRY.items()
            if m.severity == RiskSeverityLevel.SYSTEMIC]
