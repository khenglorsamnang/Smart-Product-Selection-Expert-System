
from math import isfinite


class RuleEngine:
    def __init__(self, rules):
        self.rules = sorted(
            rules,
            key=lambda rule: (rule.priority, rule.rule_code)
        )

    def active_rules_for(self, category_id, purpose):
        return [
            rule
            for rule in self.rules
            if rule.category_id == category_id
            and rule.is_active
            and (
                not rule.purpose
                or rule.purpose.casefold() == purpose.casefold()
            )
        ]

    @staticmethod
    def evaluate_condition(actual, condition):
        if actual is None:
            return False

        if not isinstance(condition, dict) or not condition:
            return False

        supported = {
            "equals",
            "contains",
            "gte",
            "lte",
            "gt",
            "lt",
            "in",
            "unit",
        }

        if set(condition) - supported:
            return False

        operators = set(condition) - {"unit"}

        if not operators:
            return False

        # Preserve actual unit before extracting the actual value.
        actual_unit = None

        if isinstance(actual, dict):
            if "value" not in actual:
                return False

            actual_unit = actual.get("unit")
            actual = actual["value"]

        if actual is None:
            return False

        # Validate unit when the rule explicitly requires one.
        expected_unit = condition.get("unit")

        if expected_unit is not None:
            if not isinstance(expected_unit, str) or not expected_unit.strip():
                return False

            if not isinstance(actual_unit, str) or not actual_unit.strip():
                return False

            if (
                actual_unit.strip().casefold()
                != expected_unit.strip().casefold()
            ):
                return False

        actual_text = str(actual).strip().casefold()

        try:
            for operator, expected in condition.items():

                if operator == "unit":
                    continue

                if operator == "equals":
                    if actual_text != str(expected).strip().casefold():
                        return False

                elif operator == "contains":
                    if str(expected).strip().casefold() not in actual_text:
                        return False

                elif operator in {"gte", "lte", "gt", "lt"}:
                    actual_number = float(actual)
                    expected_number = float(expected)

                    if not isfinite(actual_number):
                        return False

                    if not isfinite(expected_number):
                        return False

                    if operator == "gte" and actual_number < expected_number:
                        return False

                    if operator == "lte" and actual_number > expected_number:
                        return False

                    if operator == "gt" and actual_number <= expected_number:
                        return False

                    if operator == "lt" and actual_number >= expected_number:
                        return False

                elif operator == "in":
                    if not isinstance(expected, (list, tuple, set)):
                        return False

                    allowed_values = {
                        str(value).strip().casefold()
                        for value in expected
                    }

                    if actual_text not in allowed_values:
                        return False

        except (TypeError, ValueError, OverflowError):
            return False

        return True

    @classmethod
    def validate_condition_config(cls, config):
        if not isinstance(config, dict) or not config:
            return False

        operators = {
            "equals",
            "contains",
            "gte",
            "lte",
            "gt",
            "lt",
            "in",
        }

        allowed_clause_keys = operators | {"unit"}

        def valid_clause(value):

            # Backward compatibility with simple scalar conditions.
            if not isinstance(value, dict):
                return (
                    isinstance(value, (str, int, float, bool))
                    and (
                        not isinstance(value, float)
                        or isfinite(value)
                    )
                )

            if not value:
                return False

            if not set(value).issubset(allowed_clause_keys):
                return False

            # Unit must be a non-empty string.
            if "unit" in value:
                unit = value["unit"]

                if not isinstance(unit, str) or not unit.strip():
                    return False

            clause_operators = set(value) & operators

            if not clause_operators:
                return False

            for operator, expected in value.items():

                if operator == "unit":
                    continue

                if operator == "in":
                    if not isinstance(expected, list):
                        return False

                    if not all(
                        isinstance(item, (str, int, float, bool))
                        and (
                            not isinstance(item, float)
                            or isfinite(item)
                        )
                        for item in expected
                    ):
                        return False

                elif not isinstance(expected, (str, int, float, bool)):
                    return False

                elif isinstance(expected, float) and not isfinite(expected):
                    return False

            return True

        for field, value in config.items():

            # Nested AND / OR conditions.
            if field in ("all", "any"):
                if not isinstance(value, list) or not value:
                    return False

                if not all(
                    isinstance(item, dict)
                    and cls.validate_condition_config(item)
                    for item in value
                ):
                    return False

            # Specification conditions.
            elif field in ("specifications", "specs"):
                if not isinstance(value, dict) or not value:
                    return False

                if not all(
                    valid_clause(condition)
                    for condition in value.values()
                ):
                    return False

            # Normal fact conditions.
            elif not valid_clause(value):
                return False

        return True

    @classmethod
    def evaluate_rule(
        cls,
        rule,
        *,
        category,
        purpose,
        product,
        budget_min,
        budget_max,
    ):
        config = rule.condition_config or {}

        if not cls.validate_condition_config(config):
            return False

        # Build product specification facts.
        # Always preserve both value and unit.
        specs = {}

        for specification in product.specifications:
            value = (
                specification.numeric_value
                if specification.numeric_value is not None
                else specification.spec_value
            )

            specs[specification.spec_name] = {
                "value": value,
                "unit": specification.unit,
            }

        facts = {
            "purpose": purpose,
            "price": product.price,
            "brand": product.brand,
            "category": category.name,
            "category_name": category.name,
            "budget_min": budget_min,
            "budget_max": budget_max,
        }

        return cls._evaluate_config(config, facts, specs)

    @classmethod
    def _evaluate_config(cls, config, facts, specs):

        # All top-level conditions are combined with AND.
        for field, condition in config.items():

            if field == "all":
                if not all(
                    cls._evaluate_config(child, facts, specs)
                    for child in condition
                ):
                    return False

            elif field == "any":
                if not any(
                    cls._evaluate_config(child, facts, specs)
                    for child in condition
                ):
                    return False

            elif not cls._evaluate_fact(
                field,
                condition,
                facts,
                specs,
            ):
                return False

        return True

    @classmethod
    def _evaluate_fact(cls, field, condition, facts, specs):

        # Evaluate multiple product specifications.
        if field in ("specifications", "specs"):
            return all(
                cls.evaluate_condition(
                    specs.get(name),
                    requirement
                    if isinstance(requirement, dict)
                    else {"equals": requirement},
                )
                for name, requirement in condition.items()
            )

        # Evaluate predefined facts.
        if field in facts:
            value = (
                condition
                if isinstance(condition, dict)
                else {"equals": condition}
            )

            return cls.evaluate_condition(
                facts[field],
                value,
            )

        # Evaluate a specification directly by its name.
        value = (
            condition
            if isinstance(condition, dict)
            else {"equals": condition}
        )

        return cls.evaluate_condition(
            specs.get(field),
            value,
        )
