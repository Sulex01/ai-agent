"""Event Importance Engine — scores every economic release 0–100."""

from __future__ import annotations

from core.intelligence.calendar.models import EventImportance, EventImportanceLevel


# Canonical institutional importance scores (deterministic)
_IMPORTANCE_REGISTRY: dict[str, tuple[float, EventImportanceLevel, str]] = {
    "FOMC":          (100.0, EventImportanceLevel.CRITICAL, "Determines the global risk-free rate and shapes monetary policy expectations worldwide."),
    "CPI":           (98.0,  EventImportanceLevel.CRITICAL, "Primary inflation benchmark influencing Federal Reserve decisions and bond yields."),
    "NFP":           (96.0,  EventImportanceLevel.CRITICAL, "Primary labor market health indicator and key Fed mandate metric."),
    "PCE":           (94.0,  EventImportanceLevel.CRITICAL, "Fed's preferred inflation measure directly referenced in policy statements."),
    "GDP":           (92.0,  EventImportanceLevel.HIGH,     "Broadest measure of economic output; drives regime classification."),
    "Retail_Sales":  (85.0,  EventImportanceLevel.HIGH,     "Consumer spending is 70% of GDP; high sensitivity to growth narrative."),
    "PPI":           (82.0,  EventImportanceLevel.HIGH,     "Leading indicator for CPI inflation pipeline."),
    "PMI":           (80.0,  EventImportanceLevel.MEDIUM,   "Forward-looking business conditions survey; often moves markets pre-release."),
    "ISM":           (79.0,  EventImportanceLevel.MEDIUM,   "Institute for Supply Management indices proxy real economic activity."),
    "Housing_Starts":(70.0,  EventImportanceLevel.MEDIUM,   "Leading indicator for construction sector and consumer wealth."),
    "JOLTS":         (68.0,  EventImportanceLevel.MEDIUM,   "Job openings measure; bellwether for labor market tightness."),
    "Durable_Goods": (65.0,  EventImportanceLevel.MEDIUM,   "Business investment leading indicator."),
    "Consumer_Confidence": (60.0, EventImportanceLevel.MEDIUM, "Sentiment surveys that reflect future spending intentions."),
    "ECB_Rate":      (90.0,  EventImportanceLevel.HIGH,     "European Central Bank rate decision; major driver of EURUSD."),
    "BOE_Rate":      (88.0,  EventImportanceLevel.HIGH,     "Bank of England rate decision; drives GBPUSD and Gilts."),
    "BOJ_Rate":      (86.0,  EventImportanceLevel.HIGH,     "Bank of Japan decision; most important driver of USDJPY and carry trades."),
}

_DEFAULT_SCORE = 50.0
_DEFAULT_LEVEL = EventImportanceLevel.LOW
_DEFAULT_RATIONALE = "Regional or lower-tier release with limited macro significance."


class EventImportanceEngine:
    """Scores every economic release deterministically."""

    @staticmethod
    def score(indicator: str) -> EventImportance:
        entry = _IMPORTANCE_REGISTRY.get(indicator)
        if entry:
            score, level, rationale = entry
        else:
            score, level, rationale = _DEFAULT_SCORE, _DEFAULT_LEVEL, _DEFAULT_RATIONALE

        return EventImportance(
            indicator=indicator,
            score=score,
            level=level,
            rationale=rationale,
        )
