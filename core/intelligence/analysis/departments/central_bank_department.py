"""Central Bank Analysis Department adapter.

Wraps the legacy synchronous ``run_central_bank_department()`` function into
the async :class:`~core.intelligence.analysis.base.BaseAnalysisDepartment`
contract.

Institutional weight: **1.00** — the highest possible.

Central bank policy decisions (rate hikes, forward guidance, QE, QT) are
the single most impactful institutional input in global macro markets.
The Fed, ECB, BOJ, and BOE collectively drive long-end yields, USD strength,
and global risk appetite. No other department outweighs this one.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from functools import partial

from ai.agents.central_bank_department import run_central_bank_department
from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.result import (
    AnalysisFinding,
    AnalysisMetrics,
    AnalysisRisk,
    AnalysisSignal,
    DepartmentDecision,
    RiskSeverity,
    SignalDirection,
)
from core.intelligence.context.models import IntelligenceContext

logger = logging.getLogger(__name__)


class CentralBankAnalysisDepartment(BaseAnalysisDepartment):
    """Central Bank Intelligence Department — institutional weight 1.00.

    Wraps ``run_central_bank_department()`` (sync, LLM-backed) asynchronously,
    then maps its ``dict`` output to a strongly typed :class:`DepartmentDecision`.
    """

    @property
    def department_id(self) -> str:
        return "central_bank_v1"

    @property
    def department_name(self) -> str:
        return "Central Bank Intelligence"

    @property
    def department_weight(self) -> float:
        return 1.00

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        """Run central bank analysis and return a typed DepartmentDecision."""
        start = datetime.now(timezone.utc)
        loop = asyncio.get_event_loop()

        raw: dict = await loop.run_in_executor(
            None,
            partial(
                run_central_bank_department,
                context.query,
                context.to_prompt_block(),
            ),
        )

        end = datetime.now(timezone.utc)
        duration_ms = (end - start).total_seconds() * 1000.0

        return self._map_to_decision(raw, start, end, duration_ms)

    # ------------------------------------------------------------------
    # Internal mapper
    # ------------------------------------------------------------------

    def _map_to_decision(
        self,
        raw: dict,
        start: datetime,
        end: datetime,
        duration_ms: float,
    ) -> DepartmentDecision:
        narrative: str = str(raw.get("report", ""))
        confidence: float = float(raw.get("confidence", 70.0))
        bias = self._infer_bias(narrative)
        policy_stance = self._infer_policy_stance(narrative)

        findings: list[AnalysisFinding] = []
        signals: list[AnalysisSignal] = []
        risks: list[AnalysisRisk] = []

        if narrative:
            findings.append(
                AnalysisFinding(
                    department_id=self.department_id,
                    headline=narrative[:200].split("\n")[0].strip()
                    or "Central bank policy analysis complete.",
                    detail=narrative,
                    importance=min(1.0, confidence / 100.0),
                )
            )

        # Emit a signal for the USD based on policy stance
        if policy_stance != "neutral":
            usd_direction = (
                SignalDirection.BULLISH if policy_stance == "hawkish" else SignalDirection.BEARISH
            )
            signals.append(
                AnalysisSignal(
                    department_id=self.department_id,
                    direction=usd_direction,
                    asset_or_pair="USD",
                    strength=min(1.0, confidence / 100.0),
                    conviction=confidence,
                    rationale=f"Central bank policy stance identified as {policy_stance}.",
                )
            )

        # Escalate policy uncertainty as HIGH risk
        if "uncertain" in narrative.lower() or "conflicting" in narrative.lower():
            risks.append(
                AnalysisRisk(
                    department_id=self.department_id,
                    description="Central bank policy direction is uncertain — market repricing risk is elevated.",
                    severity=RiskSeverity.HIGH,
                    probability=0.65,
                    impact_description="Potential for sharp yield moves and USD volatility.",
                )
            )

        if confidence < 60.0:
            risks.append(
                AnalysisRisk(
                    department_id=self.department_id,
                    description="Central bank department reports low confidence — limited central bank data available.",
                    severity=RiskSeverity.MEDIUM,
                    probability=0.5,
                )
            )

        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="USD/Rates",
            confidence=confidence,
            priority=100,  # highest institutional priority
            findings=findings,
            signals=signals,
            risks=risks,
            narrative=narrative,
            metrics=AnalysisMetrics(
                department_id=self.department_id,
                execution_start=start,
                execution_end=end,
                duration_ms=round(duration_ms, 2),
            ),
        )

    @staticmethod
    def _infer_bias(narrative: str) -> SignalDirection:
        lower = narrative.lower()
        bullish_hits = sum(1 for kw in ("hawkish", "rate hike", "tightening", "higher rates") if kw in lower)
        bearish_hits = sum(1 for kw in ("dovish", "rate cut", "easing", "lower rates", "pause") if kw in lower)
        if bullish_hits > bearish_hits:
            return SignalDirection.BULLISH
        if bearish_hits > bullish_hits:
            return SignalDirection.BEARISH
        return SignalDirection.NEUTRAL

    @staticmethod
    def _infer_policy_stance(narrative: str) -> str:
        """Return 'hawkish', 'dovish', or 'neutral'."""
        lower = narrative.lower()
        hawkish_hits = sum(1 for kw in ("hawkish", "rate hike", "tightening") if kw in lower)
        dovish_hits = sum(1 for kw in ("dovish", "rate cut", "easing", "accommodative") if kw in lower)
        if hawkish_hits > dovish_hits:
            return "hawkish"
        if dovish_hits > hawkish_hits:
            return "dovish"
        return "neutral"
