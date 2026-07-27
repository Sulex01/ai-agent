"""Market Intelligence Council — reviews department evidence before final output."""

from typing import List


def run_council(department_reports: List[dict]) -> dict:
    confidences = [r.get("confidence", 50) for r in department_reports]
    avg_confidence = round(sum(confidences) / len(confidences)) if confidences else 50

    departments = [r.get("department", "Unknown") for r in department_reports]
    conflicts = _detect_conflicts(department_reports)

    return {
        "council_verdict": "APPROVED" if avg_confidence >= 60 else "LOW_CONFIDENCE",
        "supporting_departments": departments,
        "consensus_confidence": avg_confidence,
        "conflicts_detected": conflicts,
        "review_notes": (
            "All relevant departments contributed evidence."
            if not conflicts
            else f"Conflicting views detected: {', '.join(conflicts)}"
        ),
    }


def _detect_conflicts(reports: List[dict]) -> List[str]:
    conflicts = []
    bullish = sum(1 for r in reports if "bullish" in r.get("report", "").lower())
    bearish = sum(1 for r in reports if "bearish" in r.get("report", "").lower())
    if bullish > 0 and bearish > 0:
        conflicts.append("bullish_vs_bearish")
    return conflicts
