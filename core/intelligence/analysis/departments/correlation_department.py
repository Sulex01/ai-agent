"""Correlation Analysis Department adapter.

Wraps the legacy synchronous ``run_correlation_department()`` function into
the async :class:`~core.intelligence.analysis.base.BaseAnalysisDepartment`
contract.

Institutional weight: **0.80** — cross-market correlation is a powerful
confirming lens but must be subordinate to direct policy and macro drivers.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from functools import partial

from ai.agents.correlation_department import run_correlation_department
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


class CorrelationAnalysisDepartment(BaseAnalysisDepartment):
    """Market Correlation Department — institutional weight 0.80.

    Wraps ``run_correlation_department()`` (sync, LLM-backed) asynchronously,
    then maps its ``dict`` output to a strongly typed :class:`DepartmentDecision`.
    """

    @property
    def department_id(self) -> str:
        return "correlation_v1"

    @property
    def department_name(self) -> str:
        return "Market Correlation"

    @property
    def department_weight(self) -> float:
        return 0.80

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        """Run correlation analysis and return a typed DepartmentDecision."""
        start = datetime.now(timezone.utc)
        loop = asyncio.get_event_loop()

        raw: dict = await loop.run_in_executor(
            None,
            partial(
                run_correlation_department,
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

        findings: list[AnalysisFinding] = []
        signals: list[AnalysisSignal] = []
        risks: list[AnalysisRisk] = []

        if narrative:
            findings.append(
                AnalysisFinding(
                    department_id=self.department_id,
                    headline=narrative[:200].split("\n")[0].strip()
                    or "Cross-market correlation analysis complete.",
                    detail=narrative,
                    importance=min(1.0, confidence / 100.0),
                )
            )

        # Detect divergence as a risk signal
        if "divergence" in narrative.lower() or "diverging" in narrative.lower():
            risks.append(
                AnalysisRisk(
                    department_id=self.department_id,
                    description="Cross-market divergence detected — historical correlations may be breaking down.",
                    severity=RiskSeverity.HIGH,
                    probability=0.60,
                    impact_description="Correlation regime shift can produce sharp cross-asset repricing.",
                )
            )

        if confidence < 60.0:
            risks.append(
                AnalysisRisk(
                    department_id=self.department_id,
                    description="Correlation department reports low confidence — cross-market signals are ambiguous.",
                    severity=RiskSeverity.MEDIUM,
                    probability=0.4,
                )
            )

        # Emit a risk-sentiment signal if identifiable
        lower = narrative.lower()
        if "risk-on" in lower or "risk on" in lower:
            signals.append(
                AnalysisSignal(
                    department_id=self.department_id,
                    direction=SignalDirection.BULLISH,
                    asset_or_pair="Risk Assets",
                    strength=min(1.0, confidence / 100.0),
                    conviction=confidence,
                    rationale="Cross-market correlations indicate risk-on regime.",
                )
            )
        elif "risk-off" in lower or "risk off" in lower:
            signals.append(
                AnalysisSignal(
                    department_id=self.department_id,
                    direction=SignalDirection.BEARISH,
                    asset_or_pair="Risk Assets",
                    strength=min(1.0, confidence / 100.0),
                    conviction=confidence,
                    rationale="Cross-market correlations indicate risk-off regime.",
                )
            )

        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=bias,
            bias_target="Cross-Market",
            confidence=confidence,
            priority=80,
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
        bullish_hits = sum(
            1 for kw in ("risk-on", "risk on", "rally", "bullish", "positive correlation") if kw in lower
        )
        bearish_hits = sum(
            1 for kw in ("risk-off", "risk off", "sell-off", "bearish", "negative correlation") if kw in lower
        )
        if bullish_hits > bearish_hits:
            return SignalDirection.BULLISH
        if bearish_hits > bullish_hits:
            return SignalDirection.BEARISH
        return SignalDirection.NEUTRAL
