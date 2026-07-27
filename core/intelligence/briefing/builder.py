"""ExecutiveBriefBuilder — pure deterministic transformation.

Receives structured intelligence from the Institutional Decision Engine and
the Analysis Executor, and produces a fully-typed :class:`ExecutiveBrief`.

This builder contains ZERO LLM calls.
Every field is derived from the typed inputs via deterministic logic.

Architecture position::

    InstitutionalDecisionEngine → ExecutiveDecision
                                         │
                                         ▼
    AnalysisExecutor → ExecutionReport
                              │
                              ▼
                   ExecutiveBriefBuilder.build()
                              │
                              ▼
                       ExecutiveBrief   ← canonical Research Pipeline output
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from core.intelligence.analysis.result import (
    AnalysisSignal,
    DepartmentDecision,
    ExecutionReport,
    ExecutiveDecision,
    RiskSeverity,
    SignalDirection,
)
from core.intelligence.briefing.exceptions import (
    BriefingBuildError,
    InsufficientIntelligenceError,
)
from core.intelligence.briefing.models import (
    DepartmentContribution,
    EvidenceItem,
    ExecutiveBrief,
    TradeImplication,
)
from core.intelligence.context.models import IntelligenceContext

logger = logging.getLogger(__name__)

_ESCALATED = frozenset({RiskSeverity.CRITICAL, RiskSeverity.HIGH})

# Time horizon mapping: confidence → horizon label
_HORIZON_MAP = [
    (85.0, "SHORT_TERM"),
    (70.0, "MEDIUM_TERM"),
    (0.0,  "WATCH"),
]


class ExecutiveBriefBuilder:
    """Deterministic builder that transforms intelligence into an ExecutiveBrief.

    Parameters
    ----------
    max_evidence_items:
        Maximum supporting + conflicting evidence items to include.
        Default: ``10``.
    max_trade_implications:
        Maximum trade implication entries to include.
        Default: ``5``.
    max_alternative_scenarios:
        Maximum alternative scenario strings to include.
        Default: ``3``.
    max_key_events:
        Maximum key events to include.
        Default: ``5``.
    """

    def __init__(
        self,
        max_evidence_items: int = 10,
        max_trade_implications: int = 5,
        max_alternative_scenarios: int = 3,
        max_key_events: int = 5,
    ) -> None:
        self._max_evidence = max_evidence_items
        self._max_implications = max_trade_implications
        self._max_scenarios = max_alternative_scenarios
        self._max_events = max_key_events

    # ------------------------------------------------------------------
    # Primary entry point
    # ------------------------------------------------------------------

    def build(
        self,
        executive_decision: ExecutiveDecision,
        execution_report: ExecutionReport,
        context: IntelligenceContext,
    ) -> ExecutiveBrief:
        """Build an :class:`ExecutiveBrief` from structured intelligence.

        Parameters
        ----------
        executive_decision:
            Output of the :class:`~core.intelligence.analysis.institutional_decision_engine.InstitutionalDecisionEngine`.
        execution_report:
            Full executor telemetry including all successful
            :class:`~core.intelligence.analysis.result.DepartmentDecision` objects.
        context:
            The :class:`~core.intelligence.context.models.IntelligenceContext`
            assembled by the Context Engine.

        Returns
        -------
        ExecutiveBrief
            Fully populated, immutable executive brief.

        Raises
        ------
        InsufficientIntelligenceError
            If no departments succeeded and no decision can be formed.
        BriefingBuildError
            On unexpected construction errors.
        """
        if not execution_report.decisions and executive_decision.weighted_confidence == 0.0:
            raise InsufficientIntelligenceError(
                "All departments failed and confidence is zero — "
                "cannot produce a meaningful Executive Brief."
            )

        try:
            headline = self._build_headline(executive_decision, execution_report)
            executive_summary = self._build_executive_summary(executive_decision, execution_report)
            confidence_explanation = self._build_confidence_explanation(
                executive_decision, execution_report
            )
            supporting, conflicting = self._partition_evidence(
                executive_decision, execution_report
            )
            trade_implications = self._derive_trade_implications(executive_decision)
            alternative_scenarios = self._derive_alternative_scenarios(
                executive_decision, execution_report
            )
            key_events = self._extract_key_events(context)
            recommended_focus = self._derive_recommended_focus(executive_decision)
            contributions = self._build_contributions(execution_report.decisions, executive_decision)

            brief = ExecutiveBrief(
                query=context.query,
                headline=headline,
                executive_summary=executive_summary,
                market_bias=executive_decision.market_bias,
                bias_target=executive_decision.bias_target,
                confidence=executive_decision.weighted_confidence,
                confidence_explanation=confidence_explanation,
                supporting_evidence=supporting[: self._max_evidence],
                conflicting_evidence=conflicting[: self._max_evidence],
                major_risks=executive_decision.major_risks,
                all_signals=executive_decision.all_signals,
                trade_implications=trade_implications[: self._max_implications],
                alternative_scenarios=alternative_scenarios[: self._max_scenarios],
                key_events_to_watch=key_events[: self._max_events],
                recommended_focus=recommended_focus,
                department_contributions=contributions,
                executive_decision=executive_decision,
                department_count=execution_report.success_count,
                failed_department_count=execution_report.failure_count,
                conflict_count=len(executive_decision.detected_conflicts),
                is_partial=execution_report.partial_execution,
            )

            logger.info(
                "ExecutiveBriefBuilder: built brief — bias=%s, confidence=%.1f, "
                "depts=%d, conflicts=%d.",
                brief.market_bias.value,
                brief.confidence,
                brief.department_count,
                brief.conflict_count,
            )
            return brief

        except InsufficientIntelligenceError:
            raise
        except Exception as exc:
            raise BriefingBuildError(f"Failed to build Executive Brief: {exc}") from exc

    # ------------------------------------------------------------------
    # Headline
    # ------------------------------------------------------------------

    def _build_headline(
        self,
        decision: ExecutiveDecision,
        report: ExecutionReport,
    ) -> str:
        """Produce a single institutional headline sentence.

        Format: ``{Asset} {BIAS} — {Primary Reason} Across {N} Department(s)``
        """
        asset = decision.bias_target or "Market"
        bias = decision.market_bias.value.title()
        dept_count = report.success_count
        dept_word = "Department" if dept_count == 1 else "Departments"

        # Pick the highest-ranked department as the primary reason
        if decision.priority_ranking:
            primary_dept_id = decision.priority_ranking[0]
            primary = next(
                (d for d in report.decisions if d.department_id == primary_dept_id),
                None,
            )
            if primary:
                reason = f"{primary.department_name} Leads"
            else:
                reason = "Institutional Consensus"
        else:
            reason = "Insufficient Data"

        confidence_tier = (
            "HIGH" if decision.weighted_confidence >= 80
            else "MEDIUM" if decision.weighted_confidence >= 60
            else "LOW"
        )

        conflict_note = (
            f" | {len(decision.detected_conflicts)} Conflict(s) Detected"
            if decision.detected_conflicts
            else ""
        )

        return (
            f"{asset} {bias} [{confidence_tier} CONFIDENCE] — "
            f"{reason} Across {dept_count} {dept_word}{conflict_note}"
        )

    # ------------------------------------------------------------------
    # Executive Summary
    # ------------------------------------------------------------------

    def _build_executive_summary(
        self,
        decision: ExecutiveDecision,
        report: ExecutionReport,
    ) -> str:
        """Build a professional multi-sentence summary from the decision."""
        bias_str = decision.market_bias.value.title()
        asset = decision.bias_target or "the broader market"
        confidence = decision.weighted_confidence
        dept_count = report.success_count

        summary_parts: list[str] = [
            f"The FIOS Institutional Decision Engine assessed {dept_count} "
            f"research department(s) and produced a {bias_str} bias on {asset} "
            f"with a weighted confidence of {confidence:.1f}/100.",
        ]

        if decision.why_this_decision:
            # Extract just the first paragraph of the why_this_decision
            first_para = decision.why_this_decision.split("\n\n")[0].strip()
            if first_para:
                summary_parts.append(first_para)

        if decision.detected_conflicts:
            conflict_depts = " and ".join(
                f.department_b for f in decision.detected_conflicts[:2]
            )
            summary_parts.append(
                f"Conflicting signals were identified in {conflict_depts}, "
                "which are reflected in the alternative scenarios below."
            )

        if decision.major_risks:
            critical_count = sum(
                1 for r in decision.major_risks if r.severity == RiskSeverity.CRITICAL
            )
            if critical_count > 0:
                summary_parts.append(
                    f"{critical_count} critical risk(s) have been escalated and "
                    "require immediate attention."
                )

        if report.failure_count > 0:
            summary_parts.append(
                f"Note: {report.failure_count} department(s) failed during execution. "
                "This brief is based on partial intelligence."
            )

        return " ".join(summary_parts)

    # ------------------------------------------------------------------
    # Confidence Explanation
    # ------------------------------------------------------------------

    def _build_confidence_explanation(
        self,
        decision: ExecutiveDecision,
        report: ExecutionReport,
    ) -> str:
        """Build a plain-language explanation of how confidence was computed."""
        lines: list[str] = [
            f"Weighted confidence: {decision.weighted_confidence:.1f}/100 "
            f"(Σ(dept_confidence × dept_weight) / Σ(dept_weights)).",
        ]
        if report.decisions:
            contrib_parts = []
            for dept in sorted(
                report.decisions,
                key=lambda d: d.department_weight,
                reverse=True,
            )[:3]:
                contrib_parts.append(
                    f"{dept.department_name} "
                    f"(weight={dept.department_weight:.2f}, "
                    f"confidence={dept.confidence:.1f})"
                )
            if contrib_parts:
                lines.append("Key contributors: " + "; ".join(contrib_parts) + ".")
        if decision.conflicting_departments:
            lines.append(
                f"Confidence is dampened by disagreement from: "
                f"{', '.join(decision.conflicting_departments)}."
            )
        return " ".join(lines)

    # ------------------------------------------------------------------
    # Evidence Partitioning
    # ------------------------------------------------------------------

    def _partition_evidence(
        self,
        decision: ExecutiveDecision,
        report: ExecutionReport,
    ) -> tuple[list[EvidenceItem], list[EvidenceItem]]:
        """Split department findings into supporting and conflicting evidence."""
        supporting: list[EvidenceItem] = []
        conflicting: list[EvidenceItem] = []
        consensus_bias = decision.market_bias

        for dept in sorted(
            report.decisions,
            key=lambda d: d.department_weight,
            reverse=True,
        ):
            supports = (
                dept.market_bias == consensus_bias
                or dept.market_bias == SignalDirection.NEUTRAL
                or dept.market_bias == SignalDirection.MIXED
            )
            if consensus_bias in (SignalDirection.MIXED, SignalDirection.NEUTRAL):
                supports = True

            for finding in dept.findings[:2]:
                item = EvidenceItem(
                    source_department=dept.department_name,
                    headline=finding.headline,
                    detail=finding.detail[:500] if finding.detail else "",
                    weight=dept.department_weight,
                    supports_consensus=supports,
                )
                if supports:
                    supporting.append(item)
                else:
                    conflicting.append(item)

            # Fallback: narrative excerpt if no findings
            if not dept.findings and dept.narrative:
                item = EvidenceItem(
                    source_department=dept.department_name,
                    headline=dept.narrative[:200].split("\n")[0].strip()
                    or "Analysis complete.",
                    detail=dept.narrative[:500],
                    weight=dept.department_weight,
                    supports_consensus=supports,
                )
                if supports:
                    supporting.append(item)
                else:
                    conflicting.append(item)

        return supporting, conflicting

    # ------------------------------------------------------------------
    # Trade Implications
    # ------------------------------------------------------------------

    def _derive_trade_implications(
        self, decision: ExecutiveDecision
    ) -> list[TradeImplication]:
        """Derive asset-level trade implications from signals and decision bias."""
        implications: list[TradeImplication] = []
        seen_assets: set[str] = set()

        # Primary: derive from all_signals (already sorted by conviction)
        for signal in decision.all_signals:
            if signal.asset_or_pair in seen_assets:
                continue
            seen_assets.add(signal.asset_or_pair)
            horizon = self._map_conviction_to_horizon(signal.conviction)
            implications.append(
                TradeImplication(
                    asset_or_pair=signal.asset_or_pair,
                    direction=signal.direction,
                    rationale=signal.rationale or f"Signal from {signal.department_id}.",
                    conviction=signal.conviction,
                    time_horizon=horizon,
                )
            )

        # Secondary: if no signals but we have a bias target, emit a generic implication
        if not implications and decision.bias_target and decision.market_bias not in (
            SignalDirection.NEUTRAL,
            SignalDirection.MIXED,
        ):
            implications.append(
                TradeImplication(
                    asset_or_pair=decision.bias_target,
                    direction=decision.market_bias,
                    rationale=f"Institutional consensus bias from the Decision Engine.",
                    conviction=decision.weighted_confidence,
                    time_horizon=self._map_conviction_to_horizon(decision.weighted_confidence),
                )
            )

        return implications

    # ------------------------------------------------------------------
    # Alternative Scenarios
    # ------------------------------------------------------------------

    def _derive_alternative_scenarios(
        self,
        decision: ExecutiveDecision,
        report: ExecutionReport,
    ) -> list[str]:
        """Build alternative scenario strings from conflicting departments."""
        scenarios: list[str] = []
        for conflict in decision.detected_conflicts:
            dept_b = next(
                (d for d in report.decisions if d.department_id == conflict.department_b),
                None,
            )
            if dept_b:
                scenarios.append(
                    f"Alternative [{conflict.conflict_type.value}]: "
                    f"{dept_b.department_name} holds a {dept_b.market_bias.value} view. "
                    f"{conflict.description}"
                )
        # If no conflicts, surface the second-ranked department's view
        if not scenarios and len(decision.priority_ranking) > 1:
            alt_dept_id = decision.priority_ranking[1]
            alt_dept = next(
                (d for d in report.decisions if d.department_id == alt_dept_id),
                None,
            )
            if alt_dept and alt_dept.market_bias != decision.market_bias:
                scenarios.append(
                    f"Secondary view: {alt_dept.department_name} signals "
                    f"{alt_dept.market_bias.value} with {alt_dept.confidence:.0f}% confidence."
                )
        return scenarios

    # ------------------------------------------------------------------
    # Key Events
    # ------------------------------------------------------------------

    def _extract_key_events(self, context: IntelligenceContext) -> list[str]:
        """Extract upcoming economic events from the IntelligenceContext."""
        events: list[str] = []
        for event in context.economic_events[:5]:
            impact_label = event.impact.upper() if event.impact else "MEDIUM"
            events.append(
                f"[{impact_label}] {event.event_name} ({event.currency}) "
                + (f"— Forecast: {event.forecast}" if event.forecast else "")
            )
        return events

    # ------------------------------------------------------------------
    # Recommended Focus
    # ------------------------------------------------------------------

    def _derive_recommended_focus(self, decision: ExecutiveDecision) -> str:
        """Derive a single recommended focus area for the analyst."""
        if decision.major_risks:
            top_risk = decision.major_risks[0]
            return f"Monitor: {top_risk.description[:200]}"
        if decision.bias_target and decision.market_bias not in (
            SignalDirection.NEUTRAL,
            SignalDirection.MIXED,
        ):
            return (
                f"Primary focus: {decision.bias_target} — "
                f"{decision.market_bias.value} bias with "
                f"{decision.weighted_confidence:.1f}/100 confidence."
            )
        if decision.detected_conflicts:
            return (
                "Resolve conflict: monitor incoming data that may tip the balance "
                "between competing departmental views."
            )
        return "No single clear focus — maintain broad market awareness."

    # ------------------------------------------------------------------
    # Department Contributions
    # ------------------------------------------------------------------

    def _build_contributions(
        self,
        decisions: list[DepartmentDecision],
        executive_decision: ExecutiveDecision,
    ) -> list[DepartmentContribution]:
        """Build sorted contribution records for all departments."""
        contributions: list[DepartmentContribution] = []
        for dept in decisions:
            weighted_score = dept.department_weight * (dept.confidence / 100.0)
            contributions.append(
                DepartmentContribution(
                    department_id=dept.department_id,
                    department_name=dept.department_name,
                    department_weight=dept.department_weight,
                    market_bias=dept.market_bias,
                    confidence=dept.confidence,
                    weighted_score=round(weighted_score, 4),
                    narrative_excerpt=dept.narrative[:500] if dept.narrative else "",
                )
            )
        # Sort by weighted_score descending
        contributions.sort(key=lambda c: c.weighted_score, reverse=True)
        return contributions

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    @staticmethod
    def _map_conviction_to_horizon(conviction: float) -> str:
        for threshold, horizon in _HORIZON_MAP:
            if conviction >= threshold:
                return horizon
        return "WATCH"
