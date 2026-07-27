import pytest

from core.intelligence.domain_engine.rules import RuleCondition, ScoringRule
from core.intelligence.macro.models import MacroConfig


def test_rule_evaluation_greater_than():
    rule = ScoringRule(
        indicator="CPI",
        condition=RuleCondition.GREATER_THAN,
        threshold=2.0,
        score=10,
        reason="Test",
    )
    assert rule.evaluate(3.0) is True
    assert rule.evaluate(2.0) is False
    assert rule.evaluate(1.0) is False


def test_rule_evaluation_less_than():
    rule = ScoringRule(
        indicator="NFP",
        condition=RuleCondition.LESS_THAN,
        threshold=100.0,
        score=-15,
        reason="Weak NFP",
    )
    assert rule.evaluate(50.0) is True
    assert rule.evaluate(100.0) is False
    assert rule.evaluate(150.0) is False


def test_macro_config_generates_rules():
    config = MacroConfig()
    rules = config.generate_rules()
    assert len(rules) == 8
    
    # Check specific rule
    cpi_high_rule = next(r for r in rules if r.indicator == "CPI" and r.threshold == config.high_inflation_threshold)
    assert cpi_high_rule.score == 25
    assert cpi_high_rule.condition == RuleCondition.GREATER_THAN
