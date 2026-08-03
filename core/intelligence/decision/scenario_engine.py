"""Scenario Engine — generates Base, Bull, Bear, Tail Risk, and Black Swan scenarios."""

from __future__ import annotations

from core.intelligence.analysis.result import SignalDirection
from core.intelligence.decision.models import DecisionScenario


class ScenarioEngine:
    """Generates deterministic macro scenarios from institutional bias and regime context."""

    @staticmethod
    def generate_scenarios(
        bias: SignalDirection,
        regime: str,
        confidence: float,
    ) -> list[DecisionScenario]:
        is_bullish = bias == SignalDirection.BULLISH

        if regime in ["Expansion", "Late Expansion"]:
            base = DecisionScenario(
                scenario_type="Base Case",
                probability_pct=55.0,
                catalysts=["Persistent strong labor market", "Inflation gradually cooling", "Fed data-dependent pause"],
                expected_timeline="3-6 Months",
                asset_winners=["USD", "Financials", "Energy"],
                asset_losers=["Long Duration Bonds", "Gold", "Tech Growth"],
                narrative=f"{'Strong' if is_bullish else 'Moderate'} growth continues with manageable inflation. Markets price controlled soft landing.",
            )
            bull = DecisionScenario(
                scenario_type="Bull Case",
                probability_pct=25.0,
                catalysts=["Productivity boom", "Inflation undershoots sharply", "Fed cuts earlier than expected"],
                expected_timeline="2-4 Months",
                asset_winners=["Equities broad", "Credit spreads tighten", "Copper"],
                asset_losers=["USD", "Short-Vol positioning"],
                narrative="Goldilocks reacceleration — growth stays hot but inflation collapses, forcing dovish pivot.",
            )
            bear = DecisionScenario(
                scenario_type="Bear Case",
                probability_pct=15.0,
                catalysts=["Inflation reaccelerates", "Housing collapse accelerates", "Consumer stops spending"],
                expected_timeline="2-6 Months",
                asset_winners=["Defensive equities", "Gold", "Short Duration"],
                asset_losers=["Cyclical equities", "EM", "Credit"],
                narrative="Stagflationary slowdown — high rates finally bite consumer and corporate cash flows.",
            )
            tail = DecisionScenario(
                scenario_type="Tail Risk",
                probability_pct=4.0,
                catalysts=["Banking system stress", "Liquidity event", "Geopolitical shock"],
                expected_timeline="1-3 Months",
                asset_winners=["Treasuries", "Gold", "USD"],
                asset_losers=["All risk assets", "EM", "High Yield"],
                narrative="Credit crunch materializes — systemic financial stress forces emergency Fed response.",
            )
            black_swan = DecisionScenario(
                scenario_type="Black Swan",
                probability_pct=1.0,
                catalysts=["Global sovereign debt crisis", "Major military escalation", "Pandemic-level shock"],
                expected_timeline="Immediate",
                asset_winners=["Gold", "JPY", "Treasuries", "USD"],
                asset_losers=["Everything else"],
                narrative="Catastrophic risk event triggers global flight to safety and systemic freeze.",
            )
        else:  # Slowdown / Recession / Recovery
            base = DecisionScenario(
                scenario_type="Base Case",
                probability_pct=50.0,
                catalysts=["Gradual growth deceleration", "Fed begins easing cycle", "Corporate earnings compress"],
                expected_timeline="6-12 Months",
                asset_winners=["Treasuries", "Defensive equities", "Gold"],
                asset_losers=["Cyclical equities", "High Yield", "EM"],
                narrative="Managed deceleration — growth slows but deep recession avoided as policy pivots.",
            )
            bull = DecisionScenario(
                scenario_type="Bull Case",
                probability_pct=20.0,
                catalysts=["Fed cuts aggressively", "China stimulus", "Strong earnings resilience"],
                expected_timeline="3-6 Months",
                asset_winners=["Equities recovery", "Credit", "EM"],
                asset_losers=["USD", "Short-duration positioning"],
                narrative="V-shaped recovery led by aggressive policy stimulus before recession fully develops.",
            )
            bear = DecisionScenario(
                scenario_type="Bear Case",
                probability_pct=22.0,
                catalysts=["Credit event", "Labor market deterioration accelerates", "Policy mistake"],
                expected_timeline="3-9 Months",
                asset_winners=["Treasuries", "Gold", "JPY"],
                asset_losers=["All equities", "High Yield", "EM", "Real Estate"],
                narrative="Hard landing materializes — recession deeper than consensus expects.",
            )
            tail = DecisionScenario(
                scenario_type="Tail Risk",
                probability_pct=7.0,
                catalysts=["Debt spiral in major economy", "Banking system failure"],
                expected_timeline="1-6 Months",
                asset_winners=["Gold", "Treasuries"],
                asset_losers=["Everything else"],
                narrative="Systemic credit cascade — policy credibility challenged.",
            )
            black_swan = DecisionScenario(
                scenario_type="Black Swan",
                probability_pct=1.0,
                catalysts=["Full global recession", "Currency collapse", "Sovereign default chain"],
                expected_timeline="Immediate",
                asset_winners=["Gold", "CHF", "JPY"],
                asset_losers=["All financial assets"],
                narrative="Global financial system reset event.",
            )

        return [base, bull, bear, tail, black_swan]
