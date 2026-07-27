"""Serializer utilities for ExecutiveBrief.

Provides format-agnostic serialization of :class:`~core.intelligence.briefing.models.ExecutiveBrief`
objects. Business logic is strictly prohibited here — serializers only transform
data between representations.

Supported formats
-----------------
- **JSON** — via :func:`to_json` / :func:`from_json`
- **Python dict** — via :func:`to_dict`
- **Markdown** — via :func:`to_markdown` (structured report format)

Planned (interfaces defined, not yet implemented)
-------------------------------------------------
- **PDF** — :func:`to_pdf` raises :class:`NotImplementedError`
- **API response** — :func:`to_api_response` returns dict ready for FastAPI

The serializers follow the Open/Closed Principle — new formats extend the
module without modifying existing serializers.
"""

from __future__ import annotations

import json
from typing import Any

from core.intelligence.briefing.exceptions import BriefingSerializationError
from core.intelligence.briefing.models import ExecutiveBrief


# ---------------------------------------------------------------------------
# JSON
# ---------------------------------------------------------------------------


def to_json(brief: ExecutiveBrief, *, indent: int | None = 2) -> str:
    """Serialize an :class:`ExecutiveBrief` to a JSON string.

    Parameters
    ----------
    brief:
        The brief to serialize.
    indent:
        JSON indentation level.  ``None`` for compact output.

    Returns
    -------
    str
        Valid JSON string.

    Raises
    ------
    BriefingSerializationError
        On unexpected serialization errors.
    """
    try:
        return brief.model_dump_json(indent=indent)
    except Exception as exc:
        raise BriefingSerializationError(
            f"Failed to serialize ExecutiveBrief to JSON: {exc}"
        ) from exc


def from_json(raw_json: str) -> ExecutiveBrief:
    """Deserialize a JSON string back to an :class:`ExecutiveBrief`.

    Parameters
    ----------
    raw_json:
        JSON string previously produced by :func:`to_json`.

    Returns
    -------
    ExecutiveBrief

    Raises
    ------
    BriefingSerializationError
        On JSON parse errors or Pydantic validation failures.
    """
    try:
        return ExecutiveBrief.model_validate_json(raw_json)
    except Exception as exc:
        raise BriefingSerializationError(
            f"Failed to deserialize ExecutiveBrief from JSON: {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# Python dict
# ---------------------------------------------------------------------------


def to_dict(brief: ExecutiveBrief) -> dict[str, Any]:
    """Serialize an :class:`ExecutiveBrief` to a plain Python dict.

    Safe for further JSON encoding, logging, or API consumption.

    Raises
    ------
    BriefingSerializationError
        On unexpected serialization errors.
    """
    try:
        return brief.model_dump(mode="json")
    except Exception as exc:
        raise BriefingSerializationError(
            f"Failed to serialize ExecutiveBrief to dict: {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# Markdown
# ---------------------------------------------------------------------------


def to_markdown(brief: ExecutiveBrief) -> str:
    """Render an :class:`ExecutiveBrief` as a structured Markdown report.

    Suitable for:
    - AI Journal entries
    - Report generation pipelines
    - Email / Slack notifications
    - Terminal display

    No business logic — pure formatting.

    Raises
    ------
    BriefingSerializationError
        On unexpected rendering errors.
    """
    try:
        lines: list[str] = [
            f"# {brief.headline}",
            "",
            f"**Generated:** {brief.generated_at.strftime('%Y-%m-%d %H:%M UTC')}  ",
            f"**Query:** {brief.query}  ",
            f"**Version:** {brief.version}",
            "",
            "---",
            "",
            "## Executive Summary",
            "",
            brief.executive_summary,
            "",
            "---",
            "",
            "## Institutional Decision",
            "",
            f"| Field | Value |",
            f"|---|---|",
            f"| Market Bias | **{brief.market_bias.value}** |",
            f"| Bias Target | {brief.bias_target or 'General Market'} |",
            f"| Weighted Confidence | {brief.confidence:.1f} / 100 |",
            f"| Departments | {brief.department_count} ({"partial" if brief.is_partial else "full"}) |",
            f"| Conflicts Detected | {brief.conflict_count} |",
            "",
            f"**Confidence Basis:** {brief.confidence_explanation}",
            "",
        ]

        if brief.supporting_evidence:
            lines += [
                "---",
                "",
                "## Supporting Evidence",
                "",
            ]
            for item in brief.supporting_evidence:
                lines.append(
                    f"- **[{item.source_department}]** (weight={item.weight:.2f}) "
                    f"{item.headline}"
                )
            lines.append("")

        if brief.conflicting_evidence:
            lines += [
                "---",
                "",
                "## Conflicting Evidence",
                "",
            ]
            for item in brief.conflicting_evidence:
                lines.append(
                    f"- **[{item.source_department}]** (weight={item.weight:.2f}) "
                    f"{item.headline} ⚠️"
                )
            lines.append("")

        if brief.major_risks:
            lines += [
                "---",
                "",
                "## Major Risks",
                "",
            ]
            for risk in brief.major_risks:
                lines.append(
                    f"- **[{risk.severity.value}]** {risk.description} "
                    f"(p={risk.probability:.0%})"
                )
            lines.append("")

        if brief.trade_implications:
            lines += [
                "---",
                "",
                "## Trade Implications",
                "",
                "| Asset/Pair | Direction | Conviction | Horizon |",
                "|---|---|---|---|",
            ]
            for impl in brief.trade_implications:
                lines.append(
                    f"| {impl.asset_or_pair} | {impl.direction.value} "
                    f"| {impl.conviction:.0f}% | {impl.time_horizon} |"
                )
            lines.append("")

        if brief.alternative_scenarios:
            lines += [
                "---",
                "",
                "## Alternative Scenarios",
                "",
            ]
            for scenario in brief.alternative_scenarios:
                lines.append(f"- {scenario}")
            lines.append("")

        if brief.key_events_to_watch:
            lines += [
                "---",
                "",
                "## Key Events to Watch",
                "",
            ]
            for event in brief.key_events_to_watch:
                lines.append(f"- {event}")
            lines.append("")

        if brief.recommended_focus:
            lines += [
                "---",
                "",
                "## Recommended Focus",
                "",
                brief.recommended_focus,
                "",
            ]

        if brief.department_contributions:
            lines += [
                "---",
                "",
                "## Department Contributions",
                "",
                "| Department | Weight | Bias | Confidence | Weighted Score |",
                "|---|---|---|---|---|",
            ]
            for contrib in brief.department_contributions:
                lines.append(
                    f"| {contrib.department_name} | {contrib.department_weight:.2f} "
                    f"| {contrib.market_bias.value} | {contrib.confidence:.1f} "
                    f"| {contrib.weighted_score:.4f} |"
                )
            lines.append("")

        lines += [
            "---",
            "",
            f"*Brief ID: {brief.brief_id} | FIOS v{brief.version}*",
            "",
        ]

        return "\n".join(lines)

    except Exception as exc:
        raise BriefingSerializationError(
            f"Failed to render ExecutiveBrief as Markdown: {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# API response
# ---------------------------------------------------------------------------


def to_api_response(brief: ExecutiveBrief) -> dict[str, Any]:
    """Produce a flat, API-friendly dict from an :class:`ExecutiveBrief`.

    This is the format returned by ``/v1/chat``, ``/v1/brief``, and similar
    endpoints.  It flattens nested objects to a single level for easy JSON
    serialization and client consumption.

    Raises
    ------
    BriefingSerializationError
        On unexpected serialization errors.
    """
    try:
        return {
            "brief_id": str(brief.brief_id),
            "version": brief.version,
            "generated_at": brief.generated_at.isoformat(),
            "query": brief.query,
            "headline": brief.headline,
            "executive_summary": brief.executive_summary,
            "market_bias": brief.market_bias.value,
            "bias_target": brief.bias_target,
            "confidence": brief.confidence,
            "confidence_explanation": brief.confidence_explanation,
            "supporting_evidence": [
                {
                    "source_department": e.source_department,
                    "headline": e.headline,
                    "weight": e.weight,
                    "supports_consensus": e.supports_consensus,
                }
                for e in brief.supporting_evidence
            ],
            "conflicting_evidence": [
                {
                    "source_department": e.source_department,
                    "headline": e.headline,
                    "weight": e.weight,
                }
                for e in brief.conflicting_evidence
            ],
            "major_risks": [
                {
                    "severity": r.severity.value,
                    "description": r.description,
                    "probability": r.probability,
                }
                for r in brief.major_risks
            ],
            "trade_implications": [
                {
                    "asset_or_pair": t.asset_or_pair,
                    "direction": t.direction.value,
                    "conviction": t.conviction,
                    "time_horizon": t.time_horizon,
                    "rationale": t.rationale,
                }
                for t in brief.trade_implications
            ],
            "alternative_scenarios": brief.alternative_scenarios,
            "key_events_to_watch": brief.key_events_to_watch,
            "recommended_focus": brief.recommended_focus,
            "department_count": brief.department_count,
            "failed_department_count": brief.failed_department_count,
            "conflict_count": brief.conflict_count,
            "is_partial": brief.is_partial,
            "department_contributions": [
                {
                    "department_id": c.department_id,
                    "department_name": c.department_name,
                    "department_weight": c.department_weight,
                    "market_bias": c.market_bias.value,
                    "confidence": c.confidence,
                    "weighted_score": c.weighted_score,
                }
                for c in brief.department_contributions
            ],
        }
    except Exception as exc:
        raise BriefingSerializationError(
            f"Failed to serialize ExecutiveBrief to API response: {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# PDF (interface stub — not yet implemented)
# ---------------------------------------------------------------------------


def to_pdf(brief: ExecutiveBrief) -> bytes:  # pragma: no cover
    """Render an :class:`ExecutiveBrief` as a PDF document.

    .. note::
        **Not yet implemented.**

        This interface is defined so that dependent modules can reference it
        without modification when PDF generation is introduced.
        A future implementation will use ``weasyprint`` or ``reportlab``.

    Raises
    ------
    NotImplementedError
        Always — until the PDF renderer is implemented.
    """
    raise NotImplementedError(
        "PDF generation is not yet implemented. "
        "Use to_markdown() and convert with an external tool, "
        "or wait for the PDF renderer in a future sprint."
    )
