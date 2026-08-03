"""Event Scenario Engine — generates deterministic institutional scenarios."""

from __future__ import annotations

from core.intelligence.calendar.models import EventScenario, ScenarioType


# Scenario templates keyed by indicator
_SCENARIO_TEMPLATES: dict[str, list[dict]] = {
    "CPI": [
        {
            "type": ScenarioType.BASE_CASE,
            "condition": "CPI inline with consensus (±0.1%)",
            "probability": 40.0,
            "reaction": "USD mildly bid; Bonds unchanged; Gold flat.",
            "assets": ["USD", "Bonds", "Gold"],
            "narrative": "Disinflation trend intact. Fed on hold.",
            "policy": "No change to rate expectations.",
        },
        {
            "type": ScenarioType.BULL_CASE,
            "condition": "CPI misses consensus by >0.2% (cooler than expected)",
            "probability": 25.0,
            "reaction": "USD sells off; Gold rallies; Bonds rally; Nasdaq surges.",
            "assets": ["USD", "Gold", "Nasdaq", "Bonds"],
            "narrative": "Disinflation accelerates. Market prices first rate cut forward.",
            "policy": "Fed cut probability for next meeting rises sharply.",
        },
        {
            "type": ScenarioType.BEAR_CASE,
            "condition": "CPI beats consensus by >0.2% (hotter than expected)",
            "probability": 25.0,
            "reaction": "USD rallies; Gold sells off; Bonds sell off; Nasdaq drops.",
            "assets": ["USD", "Gold", "Nasdaq", "Bonds"],
            "narrative": "Inflation reaccelerates. Rate cut expectations pushed back.",
            "policy": "Fed hike back on the table.",
        },
        {
            "type": ScenarioType.TAIL_RISK,
            "condition": "CPI beats by >0.5% (severe inflation resurgence)",
            "probability": 8.0,
            "reaction": "Extreme USD rally; Gold crash; Equities down 2%+; Bond yields spike.",
            "assets": ["USD", "Gold", "Equities", "Bonds"],
            "narrative": "Inflation shock. Fed forced into emergency response.",
            "policy": "Emergency hike or hawkish statement becomes plausible.",
        },
        {
            "type": ScenarioType.BLACK_SWAN,
            "condition": "CPI misses by >1.0% or data error / large revision",
            "probability": 2.0,
            "reaction": "Violent whipsaw; circuit breakers activated; USD collapses.",
            "assets": ["All assets"],
            "narrative": "Complete repricing of macro expectations.",
            "policy": "Emergency FOMC meeting considered.",
        },
    ],
    "NFP": [
        {
            "type": ScenarioType.BASE_CASE,
            "condition": "NFP within ±25k of consensus",
            "probability": 40.0,
            "reaction": "USD holds; Equities stable; Bonds unchanged.",
            "assets": ["USD", "Equities"],
            "narrative": "Labour market cooling as expected; soft landing narrative intact.",
            "policy": "No change to rate path.",
        },
        {
            "type": ScenarioType.BULL_CASE,
            "condition": "NFP beats consensus by >50k",
            "probability": 25.0,
            "reaction": "USD rallies; Equities mixed; Bonds sell off.",
            "assets": ["USD", "Bonds"],
            "narrative": "Labour market remains robust; growth resilience confirmed.",
            "policy": "Rate cut probability declines; Fed remains patient.",
        },
        {
            "type": ScenarioType.BEAR_CASE,
            "condition": "NFP misses consensus by >50k",
            "probability": 25.0,
            "reaction": "USD sells off; Gold rallies; Bonds rally; Equities fall.",
            "assets": ["USD", "Gold", "Bonds", "Equities"],
            "narrative": "Labour market cracks; recession concerns resurface.",
            "policy": "Rate cut expectations accelerate significantly.",
        },
        {
            "type": ScenarioType.TAIL_RISK,
            "condition": "NFP misses by >150k or negative print",
            "probability": 7.0,
            "reaction": "USD crashes; Bonds surge; Equities down 2%+; Gold spikes.",
            "assets": ["USD", "Gold", "Bonds", "Equities"],
            "narrative": "Severe labour market deterioration triggers recession pricing.",
            "policy": "Emergency cut scenario possible.",
        },
        {
            "type": ScenarioType.BLACK_SWAN,
            "condition": "NFP > 500k or < -200k",
            "probability": 3.0,
            "reaction": "Extreme volatility; halt in correlated assets.",
            "assets": ["All risk assets"],
            "narrative": "Impossible to model; market halts.",
            "policy": "Extraordinary Fed response required.",
        },
    ],
}

_DEFAULT_SCENARIOS: list[dict] = [
    {
        "type": ScenarioType.BASE_CASE,
        "condition": "Data in line with consensus",
        "probability": 50.0,
        "reaction": "Muted market reaction.",
        "assets": ["USD"],
        "narrative": "No material narrative change.",
        "policy": "No policy implications.",
    },
    {
        "type": ScenarioType.BULL_CASE,
        "condition": "Data meaningfully beats consensus",
        "probability": 25.0,
        "reaction": "Risk-on reaction.",
        "assets": ["USD", "Equities"],
        "narrative": "Growth / disinflation surprise.",
        "policy": "Adjusts rate cut / hike probability.",
    },
    {
        "type": ScenarioType.BEAR_CASE,
        "condition": "Data meaningfully misses consensus",
        "probability": 20.0,
        "reaction": "Risk-off reaction.",
        "assets": ["Gold", "Bonds"],
        "narrative": "Disappointment challenges current regime.",
        "policy": "Increases uncertainty around next policy meeting.",
    },
    {
        "type": ScenarioType.TAIL_RISK,
        "condition": "Data wildly diverges from all expectations",
        "probability": 5.0,
        "reaction": "Extreme volatility.",
        "assets": ["All major assets"],
        "narrative": "Narrative disruption.",
        "policy": "Policy response required.",
    },
]


class EventScenarioEngine:
    """Generates institutional scenario analyses for economic releases."""

    @staticmethod
    def generate(indicator: str) -> list[EventScenario]:
        templates = _SCENARIO_TEMPLATES.get(indicator, _DEFAULT_SCENARIOS)
        return [
            EventScenario(
                scenario_type=t["type"],
                condition=t["condition"],
                probability_pct=t["probability"],
                expected_market_reaction=t["reaction"],
                affected_assets=t["assets"],
                narrative_shift=t["narrative"],
                policy_implication=t["policy"],
            )
            for t in templates
        ]
