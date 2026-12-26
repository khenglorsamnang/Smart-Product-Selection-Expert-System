
import pytest

from backend.app.expert_system.rule_engine import RuleEngine


@pytest.mark.parametrize(
    ("actual", "condition", "expected"),
    [
        ({"value": 16, "unit": "GB"}, {"gte": 16, "unit": "GB"}, True),
        ({"value": 32, "unit": "GB"}, {"gte": 16, "unit": "GB"}, True),
        ({"value": 8, "unit": "GB"}, {"gte": 16, "unit": "GB"}, False),
        ({"value": 512, "unit": "GB"}, {"gte": 512, "unit": "GB"}, True),
        ({"value": 256, "unit": "GB"}, {"gte": 512, "unit": "GB"}, False),
        ({"value": 16, "unit": "TB"}, {"gte": 16, "unit": "GB"}, False),
        ({"value": 16, "unit": None}, {"gte": 16, "unit": "GB"}, False),
        (16, {"gte": 16, "unit": "GB"}, False),
    ],
)
def test_numeric_condition_with_unit(actual, condition, expected):
    assert RuleEngine.evaluate_condition(actual, condition) is expected


def test_numeric_condition_without_unit():
    assert RuleEngine.evaluate_condition(16, {"gte": 16}) is True
    assert RuleEngine.evaluate_condition(8, {"gte": 16}) is False


def test_missing_value_does_not_pass():
    assert RuleEngine.evaluate_condition(None, {"gte": 16}) is False


def test_invalid_unit_condition():
    assert RuleEngine.evaluate_condition(
        {"value": 16, "unit": "GB"},
        {"gte": 16, "unit": ""},
    ) is False


def test_missing_actual_unit_does_not_pass():
    assert RuleEngine.evaluate_condition(
        {"value": 16, "unit": None},
        {"gte": 16, "unit": "GB"},
    ) is False


def test_different_unit_does_not_pass():
    assert RuleEngine.evaluate_condition(
        {"value": 16, "unit": "TB"},
        {"gte": 16, "unit": "GB"},
    ) is False


def test_unit_comparison_is_case_insensitive():
    assert RuleEngine.evaluate_condition(
        {"value": 16, "unit": "gb"},
        {"gte": 16, "unit": "GB"},
    ) is True
