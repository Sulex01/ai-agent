"""Executive Briefing package — public API.

This package provides the :class:`ExecutiveBrief` model, the deterministic
:class:`ExecutiveBriefBuilder`, and serialization utilities.

The Executive Brief is the canonical output of the Research Pipeline and the
sole input consumed by the Presentation Pipeline.

Quick start::

    from core.intelligence.briefing import ExecutiveBrief, ExecutiveBriefBuilder
    from core.intelligence.briefing import serializer

    builder = ExecutiveBriefBuilder()
    brief = builder.build(executive_decision, execution_report, context)

    json_str = serializer.to_json(brief)
    markdown  = serializer.to_markdown(brief)
    api_dict  = serializer.to_api_response(brief)
"""

from core.intelligence.briefing.builder import ExecutiveBriefBuilder
from core.intelligence.briefing.exceptions import (
    BriefingBuildError,
    BriefingError,
    BriefingSerializationError,
    InsufficientIntelligenceError,
)
from core.intelligence.briefing.models import (
    DepartmentContribution,
    EvidenceItem,
    ExecutiveBrief,
    TradeImplication,
)

__all__ = [
    # Models
    "ExecutiveBrief",
    "EvidenceItem",
    "TradeImplication",
    "DepartmentContribution",
    # Builder
    "ExecutiveBriefBuilder",
    # Exceptions
    "BriefingError",
    "BriefingBuildError",
    "BriefingSerializationError",
    "InsufficientIntelligenceError",
]
