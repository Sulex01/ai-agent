"""Regime classifiers for the Market Regime Intelligence Engine."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.regime.models import MarketRegimeSnapshot


class BaseRegimeClassifier(ABC):
    """Abstract base class for all domain-specific regime classifiers (Macro, FX, Crypto, etc.)."""

    @abstractmethod
    def classify(self, decisions: list[DepartmentDecision]) -> Any:
        """Classify inputs into a domain regime snapshot or classification result."""
        pass


class MacroRegimeClassifier(BaseRegimeClassifier):
    """Deterministic Macro Regime Classifier."""

    def classify(self, decisions: list[DepartmentDecision]) -> MarketRegimeSnapshot:
        """Classifies macroeconomic decisions into a 7-dimensional regime snapshot."""
        dept_map = {d.department_id: d for d in decisions}

        # 1. Economic Regime
        economic = self._classify_economic_regime(dept_map)

        # 2. Inflation Regime
        inflation = self._classify_inflation_regime(dept_map)

        # 3. Monetary Regime
        monetary = self._classify_monetary_regime(dept_map)

        # 4. Liquidity Regime
        liquidity = self._classify_liquidity_regime(monetary, economic)

        # 5. Risk Appetite Regime
        risk_appetite = self._classify_risk_appetite(economic, monetary, dept_map)

        # 6. Credit Regime
        credit = self._classify_credit_regime(monetary, dept_map)

        # 7. Volatility Regime
        volatility = self._classify_volatility_regime(risk_appetite, monetary)

        return MarketRegimeSnapshot(
            economic_regime=economic,
            inflation_regime=inflation,
            monetary_regime=monetary,
            liquidity_regime=liquidity,
            risk_appetite_regime=risk_appetite,
            credit_regime=credit,
            volatility_regime=volatility,
        )

    def _classify_economic_regime(self, dept_map: dict[str, DepartmentDecision]) -> str:
        gdp = dept_map.get("macro_gdp")
        pmi = dept_map.get("macro_pmi")
        employ = dept_map.get("macro_employment")
        retail = dept_map.get("macro_retail_sales")
        housing = dept_map.get("macro_housing")

        bullish_count = sum(
            1 for d in [gdp, pmi, employ, retail, housing] if d and d.market_bias == SignalDirection.BULLISH
        )
        bearish_count = sum(
            1 for d in [gdp, pmi, employ, retail, housing] if d and d.market_bias == SignalDirection.BEARISH
        )

        if bullish_count >= 4:
            return "Expansion"
        elif bullish_count >= 2 and bearish_count <= 1:
            return "Late Expansion"
        elif bearish_count >= 4:
            return "Recession"
        elif bearish_count >= 2:
            return "Slowdown"
        return "Recovery"

    def _classify_inflation_regime(self, dept_map: dict[str, DepartmentDecision]) -> str:
        infl = dept_map.get("macro_inflation")
        if not infl:
            return "Moderate Inflation"

        narrative = infl.narrative.lower() if infl.narrative else ""
        if infl.market_bias == SignalDirection.BULLISH and ("high" in narrative or "hot" in narrative):
            return "High Inflation"
        elif "stagflation" in narrative:
            return "Stagflation"
        elif infl.market_bias == SignalDirection.BEARISH and ("deflation" in narrative or "cool" in narrative):
            return "Disinflation"
        elif infl.market_bias == SignalDirection.BEARISH:
            return "Deflation"
        return "Moderate Inflation"

    def _classify_monetary_regime(self, dept_map: dict[str, DepartmentDecision]) -> str:
        cb = dept_map.get("macro_central_bank")
        if not cb:
            return "Neutral"

        narrative = cb.narrative.lower() if cb.narrative else ""
        if "hawkish" in narrative or "hike" in narrative or "tighten" in narrative or cb.market_bias == SignalDirection.BULLISH:
            if "aggressive" in narrative or "hike" in narrative:
                return "Aggressive Tightening"
            return "Restrictive"
        elif "dovish" in narrative or "cut" in narrative or "ease" in narrative or cb.market_bias == SignalDirection.BEARISH:
            if "cut" in narrative or "easing" in narrative:
                return "Aggressive Easing"
            return "Easing"
        return "Neutral"

    def _classify_liquidity_regime(self, monetary: str, economic: str) -> str:
        if monetary in ["Aggressive Tightening", "Restrictive"]:
            return "Tight"
        elif monetary in ["Aggressive Easing", "Easing"] and economic == "Expansion":
            return "Abundant"
        elif monetary == "Aggressive Tightening" and economic in ["Recession", "Slowdown"]:
            return "Liquidity Crisis"
        return "Normal"

    def _classify_risk_appetite(
        self, economic: str, monetary: str, dept_map: dict[str, DepartmentDecision]
    ) -> str:
        if economic in ["Expansion", "Late Expansion"] and monetary not in ["Aggressive Tightening"]:
            return "Risk On"
        elif economic == "Recession" and monetary in ["Aggressive Tightening", "Restrictive"]:
            return "Panic"
        elif economic == "Recession":
            return "Flight To Safety"
        elif economic == "Slowdown" or monetary in ["Restrictive"]:
            return "Risk Off"
        return "Neutral"

    def _classify_credit_regime(self, monetary: str, dept_map: dict[str, DepartmentDecision]) -> str:
        housing = dept_map.get("macro_housing")
        stress = ""
        if housing and "housing_research_report" in housing.metadata:
            report = housing.metadata["housing_research_report"]
            stress = report.get("financial_stress", "")

        if stress == "Systemic":
            return "Credit Crisis"
        elif monetary in ["Aggressive Tightening", "Restrictive"]:
            return "Tight Credit"
        elif monetary in ["Easing", "Aggressive Easing"]:
            return "Easy Credit"
        return "Normal Credit"

    def _classify_volatility_regime(self, risk_appetite: str, monetary: str) -> str:
        if risk_appetite in ["Panic", "Flight To Safety"]:
            return "Extreme"
        elif risk_appetite == "Risk Off" or monetary == "Aggressive Tightening":
            return "Elevated"
        elif risk_appetite == "Risk On":
            return "Low"
        return "Normal"
