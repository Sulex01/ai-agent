"""Internal event contracts for the Institutional Analysis Framework.

These are pure Python dataclasses — no external broker dependency.
They define the event surface that will later power Mission Control,
the AI Journal, Trader DNA, Notifications, Analytics, and Audit Logs.

Usage::

    bus: list[FIOSEvent] = []
    bus.append(AnalysisStarted(department_id="macro_v2", query="What drove EURUSD lower?"))

Events are immutable by convention (``frozen=True``).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _new_event_id() -> str:
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FIOSEvent:
    """Abstract base for all FIOS platform events."""

    event_id: str = field(default_factory=_new_event_id)
    occurred_at: datetime = field(default_factory=_utc_now)

    @property
    def event_type(self) -> str:
        """Return the canonical event type name."""
        return self.__class__.__name__


# ---------------------------------------------------------------------------
# Evidence & Context Phase
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EvidenceCreated(FIOSEvent):
    """Emitted when a new evidence record enters the platform."""

    evidence_id: str = ""
    source_name: str = ""
    evidence_type: str = ""
    confidence: float = 0.0


@dataclass(frozen=True)
class ContextBuilt(FIOSEvent):
    """Emitted when an IntelligenceContext has been fully assembled."""

    query: str = ""
    evidence_count: int = 0
    news_item_count: int = 0
    economic_event_count: int = 0
    market_regime: str = "UNKNOWN"


# ---------------------------------------------------------------------------
# Analysis Phase
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AnalysisStarted(FIOSEvent):
    """Emitted when the AnalysisExecutor begins running departments."""

    query: str = ""
    department_count: int = 0
    timeout_seconds: float = 30.0


@dataclass(frozen=True)
class AnalysisCompleted(FIOSEvent):
    """Emitted when a single department finishes its analysis."""

    department_id: str = ""
    department_name: str = ""
    success: bool = True
    duration_ms: float = 0.0
    confidence: float = 0.0
    error_message: str | None = None


# ---------------------------------------------------------------------------
# Decision Engine Phase
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DecisionEngineCompleted(FIOSEvent):
    """Emitted when the InstitutionalDecisionEngine produces an ExecutiveDecision."""

    market_bias: str = ""
    weighted_confidence: float = 0.0
    conflict_count: int = 0
    department_count: int = 0
    duration_ms: float = 0.0


# ---------------------------------------------------------------------------
# Reasoning & Confidence Phase
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ReasoningCompleted(FIOSEvent):
    """Emitted when the ReasoningEngine has produced an IntelligenceResponse."""

    query: str = ""
    executive_summary_length: int = 0
    confidence_score: float = 0.0


@dataclass(frozen=True)
class ConfidenceCalculated(FIOSEvent):
    """Emitted when the ConfidenceEngine has scored the final output."""

    score: float = 0.0
    label: str = ""
    supporting_evidence_count: int = 0
    department_consensus: float | None = None


# ---------------------------------------------------------------------------
# Final Output Phase
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ExecutiveBriefGenerated(FIOSEvent):
    """Emitted when the final Executive Brief is ready for the CIO."""

    query: str = ""
    confidence_score: float = 0.0
    supporting_department_count: int = 0
    conflict_detected: bool = False
