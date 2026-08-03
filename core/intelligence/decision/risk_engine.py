"""Decision Risk Engine — identifies and scores systemic macro risks."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.decision.models import DecisionRisk


class DecisionRiskEngine:
    """Identifies and scores macro systemic risks from department decisions and regime."""

    @staticmethod
    def identify_risks(
        decisions: list[DepartmentDecision],
        regime: str,
        conflict_level: str,
    ) -> list[DecisionRisk]:
        risks: list[DecisionRisk] = []
        bearish_depts = [d for d in decisions if d.market_bias == SignalDirection.BEARISH]
        bearish_count = len(bearish_depts)

        # Policy Error Risk
        if conflict_level in ["High", "Extreme"]:
            risks.append(DecisionRisk(
                risk_name="Central Bank Policy Error",
                risk_category="Policy",
                severity="High",
                probability_pct=45.0,
                expected_impact="Premature tightening or easing causing either inflation reacceleration or hard landing.",
                mitigation="Maintain optionality; avoid max exposure before Fed clarity.",
            ))

        # Liquidity Risk
        if regime in ["Late Expansion", "Slowdown"]:
            risks.append(DecisionRisk(
                risk_name="Liquidity Crisis",
                risk_category="Liquidity",
                severity="Moderate",
                probability_pct=20.0,
                expected_impact="Credit market freeze causing forced asset liquidations.",
                mitigation="Maintain cash buffer; reduce credit exposure.",
            ))

        # Inflation Reacceleration
        infl_dept = next((d for d in decisions if d.department_id == "macro_inflation"), None)
        if infl_dept and infl_dept.market_bias == SignalDirection.BULLISH:
            risks.append(DecisionRisk(
                risk_name="Inflation Reacceleration",
                risk_category="Inflation",
                severity="High",
                probability_pct=35.0,
                expected_impact="Forces Fed to resume hiking cycle, crushing duration and equity multiples.",
                mitigation="Underweight duration; overweight real assets and short-end.",
            ))

        # Hard Landing
        if bearish_count >= 3:
            risks.append(DecisionRisk(
                risk_name="Hard Landing",
                risk_category="Growth",
                severity="High",
                probability_pct=min(75.0, bearish_count * 15.0),
                expected_impact="GDP contracts sharply, unemployment rises, earnings collapse.",
                mitigation="Reduce equity beta, increase defensive allocation, long Treasuries.",
            ))

        # Housing Collapse
        housing = next((d for d in decisions if d.department_id == "macro_housing"), None)
        if housing and housing.market_bias == SignalDirection.BEARISH:
            risks.append(DecisionRisk(
                risk_name="Housing Market Collapse",
                risk_category="Credit",
                severity="High",
                probability_pct=30.0,
                expected_impact="Wealth effect collapse, banking stress, consumer spending contraction.",
                mitigation="Underweight financials, real estate; overweight Treasuries.",
            ))

        # Soft Landing Failure
        risks.append(DecisionRisk(
            risk_name="Soft Landing Failure",
            risk_category="Growth",
            severity="Moderate",
            probability_pct=25.0,
            expected_impact="Consensus soft landing narrative breaks, triggering rapid repricing.",
            mitigation="Hold defensive exposure until narrative validates.",
        ))

        # Political Risk (always present)
        risks.append(DecisionRisk(
            risk_name="Geopolitical Shock",
            risk_category="Geopolitical",
            severity="Moderate",
            probability_pct=15.0,
            expected_impact="Supply chain disruption, energy shock, safe haven bid.",
            mitigation="Long Gold, long JPY as geopolitical hedges.",
        ))

        # Sort by severity
        severity_order = {"Critical": 0, "High": 1, "Moderate": 2, "Low": 3}
        return sorted(risks, key=lambda r: severity_order.get(r.severity, 3))
