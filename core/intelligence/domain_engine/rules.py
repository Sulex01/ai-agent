"""Rules engine for deterministic domain evaluation."""

from __future__ import annotations

import logging
import operator
from enum import Enum
from typing import Any, Callable

from pydantic import BaseModel, ConfigDict, Field

logger = logging.getLogger(__name__)


class RuleCondition(str, Enum):
    """Supported logical conditions for scoring rules."""

    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    EQUAL_TO = "equal_to"
    GREATER_THAN_OR_EQUAL = "greater_than_or_equal"
    LESS_THAN_OR_EQUAL = "less_than_or_equal"


_OPERATORS: dict[RuleCondition, Callable[[Any, Any], bool]] = {
    RuleCondition.GREATER_THAN: operator.gt,
    RuleCondition.LESS_THAN: operator.lt,
    RuleCondition.EQUAL_TO: operator.eq,
    RuleCondition.GREATER_THAN_OR_EQUAL: operator.ge,
    RuleCondition.LESS_THAN_OR_EQUAL: operator.le,
}


class ScoringRule(BaseModel):
    """A deterministic scoring rule for translating indicators into institutional views."""

    model_config = ConfigDict(frozen=True)

    indicator: str = Field(..., description="The indicator identifier (e.g. 'GDP', 'NFP').")
    condition: RuleCondition
    threshold: float
    score: int = Field(..., description="Score to apply if condition is met (+ is bullish/hawkish).")
    reason: str = Field(..., description="Institutional reasoning for this score (e.g. 'Strong economic expansion').")

    def evaluate(self, actual_value: float) -> bool:
        """Evaluate the rule against an actual indicator value."""
        op = _OPERATORS[self.condition]
        try:
            return op(actual_value, self.threshold)
        except Exception as e:
            logger.error(f"Failed to evaluate rule {self.indicator} {self.condition} {self.threshold}: {e}")
            return False


class RuleResult(BaseModel):
    """The result of applying a rule."""

    model_config = ConfigDict(frozen=True)

    rule: ScoringRule
    actual_value: float
    passed: bool
    applied_score: int
