"""Scorecard Engine — generates institutional macro scorecards."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.decision.models import DecisionScorecard
from core.intelligence.decision.quality_engine import DecisionQualityEngine


class ScorecardEngine:
    """Generates the institutional macro scorecard for Mission Control."""

    @staticmethod
    def generate_scorecard(
        decisions: list[DepartmentDecision],
        grade: str
    ) -> DecisionScorecard:
        
        # Helper to convert bias/confidence to a 0-100 score where >50 is bullish
        def get_score(dept_id: str) -> float:
            dept = next((d for d in decisions if d.department_id == dept_id), None)
            if not dept:
                return 50.0
            if dept.market_bias == SignalDirection.BULLISH:
                return 50.0 + (dept.confidence / 2.0)
            elif dept.market_bias == SignalDirection.BEARISH:
                return 50.0 - (dept.confidence / 2.0)
            return 50.0

        macro = get_score("macro_central_bank")
        inflation = get_score("macro_inflation")
        growth = get_score("macro_gdp")
        employment = get_score("macro_employment")
        liquidity = 50.0 # Placeholder unless liquidity dept exists
        risk = 50.0 # Derived from risk engine typically

        # Overall average score (simple avg for scorecard display, not for actual decision)
        overall = sum([macro, inflation, growth, employment, liquidity]) / 5.0

        return DecisionScorecard(
            macro_score=round(macro, 1),
            inflation_score=round(inflation, 1),
            growth_score=round(growth, 1),
            employment_score=round(employment, 1),
            liquidity_score=round(liquidity, 1),
            risk_score=round(risk, 1),
            overall_score=round(overall, 1),
            grade=grade,
        )
