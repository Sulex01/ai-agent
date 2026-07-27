"""Institutional Decision Engine — deterministic, rule-based, zero-LLM.

The :class:`InstitutionalDecisionEngine` is the bridge between departmental
analysis and the Reasoning Engine.  It replaces the naïve "average confidence"
approach with a fully weighted, conflict-aware, priority-ranked institutional
decision process.

Responsibilities
----------------
1. **Evidence Weighting** — score each ``DepartmentDecision`` by combining
   ``department_weight × raw_confidence × evidence_quality_factor``.

2. **Conflict Detection** — identify cross-department disagreements:
   - Directional (bullish vs bearish)
   - Policy (hawkish vs dovish — inferred from narrative keywords)
   - Risk Appetite (risk-on vs risk-off)

3. **Priority Ranking** — sort decisions by weighted score (highest first)
   so the most institutionally important departments drive the outcome.

4. **Weighted Confidence Aggregation**::

       Σ( dept_confidence × dept_weight ) / Σ( dept_weights )

   Guaranteed to never be a simple arithmetic mean.

5. **Risk Escalation** — CRITICAL and HIGH risks from any department are
   promoted directly into the ``ExecutiveDecision.major_risks`` list.

6. **Executive Decision** — produces a single typed
   :class:`~core.intelligence.analysis.result.ExecutiveDecision` that contains
   the overall bias, weighted confidence, conflicts, escalated risks,
   top supporting evidence, and a human-readable ``why_this_decision``
   explanation.

Determinism
-----------
This engine contains zero LLM calls.  Every output is reproducible given
the same input.  This makes it auditable, testable, and compatible with
regulatory explainability requirements.

Usage::

    engine = InstitutionalDecisionEngine()
    executive_decision = engine.decide(execution_report.decisions)
"""

from __future__ import annotations

import logging
from collections import Counter
from dataclasses import dataclass

from core.intelligence.analysis.result import (
    AnalysisRisk,
    AnalysisSignal,
    DepartmentConflict,
    DepartmentDecision,
    ExecutiveDecision,
    ExecutionReport,
    RiskSeverity,
    SignalDirection,
    UnifiedAnalysis,
    ConflictType,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Keyword sets for conflict detection heuristics
# ---------------------------------------------------------------------------

_BULLISH_KEYWORDS = frozenset({
    "bullish", "upside", "rally", "strengthen", "buy", "long",
    "risk-on", "risk on", "optimistic", "higher", "positive",
})
_BEARISH_KEYWORDS = frozenset({
    "bearish", "downside", "sell-off", "selloff", "weaken", "sell",
    "short", "risk-off", "risk off", "pessimistic", "lower", "negative",
})
_HAWKISH_KEYWORDS = frozenset({
    "hawkish", "rate hike", "tightening", "inflation concern",
    "higher rates", "restrict", "aggressive",
})
_DOVISH_KEYWORDS = frozenset({
    "dovish", "rate cut", "easing", "accommodative", "stimulus",
    "lower rates", "pause",
})

_ESCALATED_SEVERITIES = frozenset({RiskSeverity.CRITICAL, RiskSeverity.HIGH})


@dataclass(frozen=True)
class _WeightedDecision:
    """Internal record used during the weighting pass."""

    decision: DepartmentDecision
    weighted_score: float   # dept_weight × raw_confidence
    bias_direction: SignalDirection


class InstitutionalDecisionEngine:
    """Deterministic, weighted institutional decision engine.

    Parameters
    ----------
    minimum_decisions:
        Minimum number of :class:`DepartmentDecision` objects required to
        produce a meaningful decision.  If fewer arrive, the engine returns
        a LOW-confidence NEUTRAL decision.  Default: ``1``.
    top_evidence_limit:
        Maximum number of evidence narratives to surface in the
        ``ExecutiveDecision.top_supporting_evidence`` list.  Default: ``5``.
    """

    def __init__(
        self,
        minimum_decisions: int = 1,
        top_evidence_limit: int = 5,
    ) -> None:
        self._minimum_decisions = minimum_decisions
        self._top_evidence_limit = top_evidence_limit

    # ------------------------------------------------------------------
    # Primary Entry Points
    # ------------------------------------------------------------------

    def decide(self, decisions: list[DepartmentDecision]) -> ExecutiveDecision:
        """Produce a single :class:`ExecutiveDecision` from department decisions.

        Parameters
        ----------
        decisions:
            All :class:`DepartmentDecision` objects returned by the
            :class:`~core.intelligence.analysis.executor.AnalysisExecutor`.
            May be an empty list if all departments failed.

        Returns
        -------
        ExecutiveDecision
            Fully typed, deterministic decision.
        """
        if not decisions or len(decisions) < self._minimum_decisions:
            return self._insufficient_data_decision(decisions)

        weighted: list[_WeightedDecision] = self._weight_decisions(decisions)
        weighted.sort(key=lambda w: w.weighted_score, reverse=True)

        bias = self._aggregate_bias(weighted)
        weighted_confidence = self._weighted_confidence(weighted)
        conflicts = self._detect_conflicts(decisions)
        escalated_risks = self._escalate_risks(decisions)
        all_signals = self._collect_signals(weighted)
        top_evidence = self._collect_top_evidence(weighted)
        priority_ranking = [w.decision.department_id for w in weighted]
        conflicting_dept_ids = self._find_conflicting_departments(bias, decisions)

        why = self._build_explainability(
            bias=bias,
            weighted_confidence=weighted_confidence,
            weighted=weighted,
            conflicts=conflicts,
            escalated_risks=escalated_risks,
        )

        # Infer bias_target from the highest-ranked decision
        bias_target = weighted[0].decision.bias_target if weighted else ""

        return ExecutiveDecision(
            market_bias=bias,
            bias_target=bias_target,
            weighted_confidence=round(weighted_confidence, 2),
            contributing_departments=[w.decision.department_id for w in weighted],
            conflicting_departments=conflicting_dept_ids,
            top_supporting_evidence=top_evidence,
            major_risks=escalated_risks,
            all_signals=all_signals,
            detected_conflicts=conflicts,
            why_this_decision=why,
            priority_ranking=priority_ranking,
        )

    def build_unified_analysis(
        self,
        query: str,
        execution_report: ExecutionReport,
    ) -> UnifiedAnalysis:
        """Convenience method: decide from an ExecutionReport and wrap into UnifiedAnalysis.

        Parameters
        ----------
        query:
            The original user query.
        execution_report:
            The :class:`ExecutionReport` returned by the executor.

        Returns
        -------
        UnifiedAnalysis
        """
        executive_decision = self.decide(execution_report.decisions)
        return UnifiedAnalysis(
            query=query,
            executive_decision=executive_decision,
            execution_report=execution_report,
        )

    # ------------------------------------------------------------------
    # Weighting
    # ------------------------------------------------------------------

    def _weight_decisions(
        self, decisions: list[DepartmentDecision]
    ) -> list[_WeightedDecision]:
        """Compute weighted scores: dept_weight × (confidence / 100).

        The confidence is normalised to [0, 1] before multiplication so the
        weighted_score lives in [0, 1] and is comparable across departments
        regardless of the raw confidence scale.
        """
        result: list[_WeightedDecision] = []
        for decision in decisions:
            normalised_confidence = decision.confidence / 100.0
            weighted_score = decision.department_weight * normalised_confidence
            result.append(
                _WeightedDecision(
                    decision=decision,
                    weighted_score=weighted_score,
                    bias_direction=decision.market_bias,
                )
            )
        return result

    # ------------------------------------------------------------------
    # Bias Aggregation
    # ------------------------------------------------------------------

    def _aggregate_bias(self, weighted: list[_WeightedDecision]) -> SignalDirection:
        """Determine the dominant bias via weighted voting.

        Each department casts a vote for its directional bias, weighted by
        its ``weighted_score``.  NEUTRAL and MIXED votes are not counted in
        the directional tally — they only win if they are the only views.
        """
        scores: dict[SignalDirection, float] = {
            SignalDirection.BULLISH: 0.0,
            SignalDirection.BEARISH: 0.0,
            SignalDirection.NEUTRAL: 0.0,
            SignalDirection.MIXED: 0.0,
        }
        for w in weighted:
            scores[w.bias_direction] += w.weighted_score

        directional = {
            k: v for k, v in scores.items()
            if k not in (SignalDirection.NEUTRAL, SignalDirection.MIXED)
        }

        if not any(directional.values()):
            return SignalDirection.NEUTRAL

        bullish_score = directional.get(SignalDirection.BULLISH, 0.0)
        bearish_score = directional.get(SignalDirection.BEARISH, 0.0)

        if abs(bullish_score - bearish_score) < 0.05:
            return SignalDirection.MIXED

        return max(directional, key=lambda k: directional[k])

    # ------------------------------------------------------------------
    # Weighted Confidence
    # ------------------------------------------------------------------

    def _weighted_confidence(self, weighted: list[_WeightedDecision]) -> float:
        """Compute Σ(dept_confidence × dept_weight) / Σ(dept_weights).

        This is explicitly NOT a simple average.  Departments with higher
        institutional weight (e.g. Central Bank=1.0) influence the score
        more than lower-weight departments (e.g. Sentiment=0.4).
        """
        numerator = sum(
            w.decision.confidence * w.decision.department_weight
            for w in weighted
        )
        denominator = sum(w.decision.department_weight for w in weighted)
        if denominator == 0.0:
            return 0.0
        return min(100.0, max(0.0, numerator / denominator))

    # ------------------------------------------------------------------
    # Conflict Detection
    # ------------------------------------------------------------------

    def _detect_conflicts(
        self, decisions: list[DepartmentDecision]
    ) -> list[DepartmentConflict]:
        """Identify cross-department disagreements.

        Checks for:
        - DIRECTIONAL conflicts (bullish vs bearish)
        - POLICY conflicts (hawkish vs dovish keywords in narrative)
        - RISK_APPETITE conflicts (risk-on vs risk-off keywords)
        """
        conflicts: list[DepartmentConflict] = []

        bullish_depts = [d for d in decisions if d.market_bias == SignalDirection.BULLISH]
        bearish_depts = [d for d in decisions if d.market_bias == SignalDirection.BEARISH]

        if bullish_depts and bearish_depts:
            for b_dept in bullish_depts:
                for bear_dept in bearish_depts:
                    conflicts.append(
                        DepartmentConflict(
                            conflict_type=ConflictType.DIRECTIONAL,
                            department_a=b_dept.department_id,
                            department_b=bear_dept.department_id,
                            description=(
                                f"{b_dept.department_name} is BULLISH while "
                                f"{bear_dept.department_name} is BEARISH."
                            ),
                            severity=RiskSeverity.HIGH,
                        )
                    )

        # Policy conflict: scan narratives
        hawkish_depts = [
            d for d in decisions if self._contains_keywords(d.narrative, _HAWKISH_KEYWORDS)
        ]
        dovish_depts = [
            d for d in decisions if self._contains_keywords(d.narrative, _DOVISH_KEYWORDS)
        ]
        if hawkish_depts and dovish_depts:
            for h in hawkish_depts:
                for dov in dovish_depts:
                    if h.department_id != dov.department_id:
                        conflicts.append(
                            DepartmentConflict(
                                conflict_type=ConflictType.POLICY,
                                department_a=h.department_id,
                                department_b=dov.department_id,
                                description=(
                                    f"{h.department_name} signals hawkish conditions "
                                    f"while {dov.department_name} signals dovish conditions."
                                ),
                                severity=RiskSeverity.MEDIUM,
                            )
                        )

        # Risk appetite conflict
        risk_on_depts = [
            d for d in decisions if self._contains_keywords(d.narrative, {"risk-on", "risk on"})
        ]
        risk_off_depts = [
            d for d in decisions if self._contains_keywords(d.narrative, {"risk-off", "risk off"})
        ]
        if risk_on_depts and risk_off_depts:
            for ron in risk_on_depts:
                for roff in risk_off_depts:
                    if ron.department_id != roff.department_id:
                        conflicts.append(
                            DepartmentConflict(
                                conflict_type=ConflictType.RISK_APPETITE,
                                department_a=ron.department_id,
                                department_b=roff.department_id,
                                description=(
                                    f"{ron.department_name} indicates risk-on while "
                                    f"{roff.department_name} indicates risk-off."
                                ),
                                severity=RiskSeverity.MEDIUM,
                            )
                        )

        return conflicts

    def _find_conflicting_departments(
        self,
        consensus_bias: SignalDirection,
        decisions: list[DepartmentDecision],
    ) -> list[str]:
        """Return IDs of departments whose bias contradicts the consensus."""
        if consensus_bias in (SignalDirection.NEUTRAL, SignalDirection.MIXED):
            return []
        opposite = (
            SignalDirection.BEARISH
            if consensus_bias == SignalDirection.BULLISH
            else SignalDirection.BULLISH
        )
        return [d.department_id for d in decisions if d.market_bias == opposite]

    # ------------------------------------------------------------------
    # Risk Escalation
    # ------------------------------------------------------------------

    def _escalate_risks(
        self, decisions: list[DepartmentDecision]
    ) -> list[AnalysisRisk]:
        """Promote CRITICAL and HIGH risks from all departments to the top level."""
        escalated: list[AnalysisRisk] = []
        for decision in decisions:
            for risk in decision.risks:
                if risk.severity in _ESCALATED_SEVERITIES:
                    escalated.append(risk)
        # Sort: CRITICAL first, then HIGH; within each tier by probability descending
        escalated.sort(
            key=lambda r: (
                0 if r.severity == RiskSeverity.CRITICAL else 1,
                -r.probability,
            )
        )
        return escalated

    # ------------------------------------------------------------------
    # Signal Collection
    # ------------------------------------------------------------------

    def _collect_signals(
        self, weighted: list[_WeightedDecision]
    ) -> list[AnalysisSignal]:
        """Merge all signals from all departments, sorted by conviction descending."""
        all_signals: list[AnalysisSignal] = []
        for w in weighted:
            all_signals.extend(w.decision.signals)
        all_signals.sort(key=lambda s: s.conviction, reverse=True)
        return all_signals

    # ------------------------------------------------------------------
    # Evidence Collection
    # ------------------------------------------------------------------

    def _collect_top_evidence(
        self, weighted: list[_WeightedDecision]
    ) -> list[str]:
        """Collect top evidence narratives, prioritised by department weight.

        Uses the department narrative and top findings, up to
        ``self._top_evidence_limit`` items.
        """
        evidence: list[str] = []
        for w in weighted:
            decision = w.decision
            # Primary: finding headlines
            for finding in decision.findings:
                evidence.append(
                    f"[{decision.department_name}] {finding.headline}"
                )
            # Fallback: narrative excerpt if no findings
            if not decision.findings and decision.narrative:
                excerpt = decision.narrative[:300].strip()
                if excerpt:
                    evidence.append(f"[{decision.department_name}] {excerpt}")
            if len(evidence) >= self._top_evidence_limit:
                break
        return evidence[: self._top_evidence_limit]

    # ------------------------------------------------------------------
    # Explainability
    # ------------------------------------------------------------------

    def _build_explainability(
        self,
        *,
        bias: SignalDirection,
        weighted_confidence: float,
        weighted: list[_WeightedDecision],
        conflicts: list[DepartmentConflict],
        escalated_risks: list[AnalysisRisk],
    ) -> str:
        """Build a human-readable explanation of the institutional decision.

        This narrative is surfaced in the Dashboard, Reports, Journal, and
        the Mobile App — it must be precise without being verbose.
        """
        lines: list[str] = [
            f"The Institutional Decision Engine assessed {len(weighted)} department(s) "
            f"and determined a {bias.value} bias "
            f"with a weighted confidence of {weighted_confidence:.1f}/100.",
            "",
            "Department contributions (highest institutional weight first):",
        ]
        for rank, w in enumerate(weighted, 1):
            lines.append(
                f"  {rank}. {w.decision.department_name} — "
                f"bias={w.decision.market_bias.value}, "
                f"confidence={w.decision.confidence:.1f}, "
                f"weight={w.decision.department_weight:.2f}, "
                f"weighted_score={w.weighted_score:.3f}"
            )

        if conflicts:
            lines.append("")
            lines.append(f"{len(conflicts)} conflict(s) detected:")
            for conflict in conflicts[:3]:
                lines.append(
                    f"  - [{conflict.conflict_type.value}] "
                    f"{conflict.department_a} vs {conflict.department_b}: "
                    f"{conflict.description}"
                )

        if escalated_risks:
            lines.append("")
            lines.append(f"{len(escalated_risks)} risk(s) escalated (CRITICAL/HIGH):")
            for risk in escalated_risks[:3]:
                lines.append(f"  - [{risk.severity.value}] {risk.description}")

        lines.append("")
        lines.append(
            "Confidence was computed as the weighted average of department scores, "
            "not a simple mean. Higher-weight departments (e.g. Central Bank) "
            "have proportionally greater influence on the final score."
        )

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Fallback
    # ------------------------------------------------------------------

    def _insufficient_data_decision(
        self, decisions: list[DepartmentDecision]
    ) -> ExecutiveDecision:
        """Return a safe NEUTRAL / LOW-confidence decision when data is insufficient."""
        dept_count = len(decisions)
        logger.warning(
            "InstitutionalDecisionEngine: insufficient decisions (%d < %d minimum). "
            "Returning NEUTRAL / LOW-confidence decision.",
            dept_count,
            self._minimum_decisions,
        )
        return ExecutiveDecision(
            market_bias=SignalDirection.NEUTRAL,
            bias_target="",
            weighted_confidence=0.0,
            contributing_departments=[],
            conflicting_departments=[],
            top_supporting_evidence=[],
            major_risks=[],
            all_signals=[],
            detected_conflicts=[],
            why_this_decision=(
                f"Insufficient department data to make an institutional decision. "
                f"Required at least {self._minimum_decisions} department(s), "
                f"received {dept_count}."
            ),
            priority_ranking=[],
        )

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    @staticmethod
    def _contains_keywords(text: str, keywords: frozenset[str]) -> bool:
        """Return True if any keyword appears in the lowercased text."""
        lower = text.lower()
        return any(kw in lower for kw in keywords)
