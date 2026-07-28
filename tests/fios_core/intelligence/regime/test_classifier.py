import pytest
from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.regime.classifier import MacroRegimeClassifier


def create_mock_decision(dept_id: str, name: str, bias: SignalDirection, narrative: str = "") -> DepartmentDecision:
    return DepartmentDecision(
        department_id=dept_id,
        department_name=name,
        department_weight=1.0,
        market_bias=bias,
        confidence=85.0,
        priority=80,
        narrative=narrative,
        metadata={"housing_research_report": {"financial_stress": "Low"}} if dept_id == "macro_housing" else {},
    )


def test_macro_regime_classifier():
    classifier = MacroRegimeClassifier()

    decisions = [
        create_mock_decision("macro_gdp", "GDP Department", SignalDirection.BULLISH),
        create_mock_decision("macro_pmi", "PMI Department", SignalDirection.BULLISH),
        create_mock_decision("macro_employment", "Employment Department", SignalDirection.BULLISH),
        create_mock_decision("macro_retail_sales", "Retail Sales Department", SignalDirection.BULLISH),
        create_mock_decision("macro_housing", "Housing Department", SignalDirection.NEUTRAL),
        create_mock_decision("macro_inflation", "Inflation Department", SignalDirection.BULLISH, narrative="High inflation reading"),
        create_mock_decision("macro_central_bank", "Central Bank Department", SignalDirection.BULLISH, narrative="Aggressive rate hike expected hawkish"),
    ]

    snapshot = classifier.classify(decisions)

    assert snapshot.economic_regime == "Expansion"
    assert snapshot.inflation_regime == "High Inflation"
    assert snapshot.monetary_regime == "Aggressive Tightening"
    assert snapshot.liquidity_regime == "Tight"
    assert snapshot.risk_appetite_regime == "Neutral"
    assert snapshot.credit_regime == "Tight Credit"
    assert snapshot.volatility_regime == "Elevated"
