"""Abstract base class for all FIOS Analysis Departments.

Every department in the Institutional Analysis Framework MUST inherit from
:class:`BaseAnalysisDepartment` and implement :meth:`analyze`.

Architecture
------------
The adapter pattern is used to bridge legacy synchronous AI agents to this
async contract:

    Macro Agent (sync, returns dict)
        │
        ▼
    MacroAnalysisDepartment(BaseAnalysisDepartment)
        │  — wraps sync call via asyncio executor
        │  — maps dict → DepartmentDecision
        ▼
    AnalysisExecutor.execute()

Future departments (Fundamental, Inflation, Employment, etc.) should
implement :meth:`analyze` natively as a coroutine without wrapping.
"""

from __future__ import annotations

import abc
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.context.models import IntelligenceContext

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DepartmentMetadata:
    """Static metadata describing a registered analysis department."""

    department_id: str
    department_name: str
    department_weight: float
    version: str = "1.0"
    description: str = ""
    supported_assets: list[str] = field(default_factory=list)
    registered_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class BaseAnalysisDepartment(abc.ABC):
    """Abstract base for all FIOS analysis departments.

    Subclasses MUST implement:
    - :attr:`department_id`    — unique machine-readable identifier
    - :attr:`department_name`  — human-readable display name
    - :attr:`department_weight`— institutional weight (0.0–1.0)
    - :meth:`analyze`          — async coroutine returning a :class:`DepartmentDecision`

    Weight Reference
    ----------------
    Central Bank / Fed   → 1.00
    Macro Research       → 0.95
    CPI / NFP Data       → 0.90
    Correlation Engine   → 0.80
    Technical Analysis   → 0.70
    Sentiment            → 0.40
    General News         → 0.20
    Social / Tweet       → 0.05
    """

    @property
    @abc.abstractmethod
    def department_id(self) -> str:
        """Unique machine-readable identifier for this department.

        Must be stable across deployments — it is used as the registry key.
        Use snake_case (e.g. ``'macro_v2'``, ``'central_bank_v1'``).
        """

    @property
    @abc.abstractmethod
    def department_name(self) -> str:
        """Human-readable display name (e.g. ``'Macroeconomic Research'``)."""

    @property
    @abc.abstractmethod
    def department_weight(self) -> float:
        """Institutional weight for this department in the range [0.0, 1.0].

        Higher weight = more influence on the ExecutiveDecision confidence
        and bias calculation inside the InstitutionalDecisionEngine.
        """

    @abc.abstractmethod
    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        """Run analysis against the provided IntelligenceContext.

        Parameters
        ----------
        context:
            The canonical context package assembled by the ContextEngine.
            Departments MUST NOT make raw API calls — they must consume
            ``context`` exclusively.

        Returns
        -------
        DepartmentDecision
            Typed, structured decision object. MUST NOT return a dict.
        """

    def get_metadata(self) -> DepartmentMetadata:
        """Return static metadata for registry introspection."""
        return DepartmentMetadata(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
        )

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"{self.__class__.__name__}("
            f"id={self.department_id!r}, "
            f"name={self.department_name!r}, "
            f"weight={self.department_weight})"
        )
