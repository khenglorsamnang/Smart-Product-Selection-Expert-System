from backend.app.expert_system.rule_engine import RuleEngine


class DummyRule:
    category_id = 1
    is_active = True
    purpose = "Gaming"
    priority = 100
    rule_code = "R1"
    rule_name = "Gaming rule"


def test_numeric_gte_rule():
    assert RuleEngine.evaluate_condition("16", {"gte": 16})
    assert not RuleEngine.evaluate_condition("8", {"gte": 16})


def test_missing_value_does_not_pass():
    assert not RuleEngine.evaluate_condition(None, {"gte": 16})


def test_equals_rule_is_case_insensitive():
    assert RuleEngine.evaluate_condition("YES", {"equals": "Yes"})


def test_inactive_rule_is_excluded():
    rule = DummyRule()
    rule.is_active = False
    engine = RuleEngine([rule])
    assert engine.active_rules_for(1, "Gaming") == []


def test_saved_rule_conditions_validate_and_match_product_facts():
    from backend.app.models import Category, Product, Specification, ExpertRule

    category = Category(id=1, name="Laptop")
    product = Product(
        id=1,
        category_id=1,
        name="Test laptop",
        brand="Northstar",
        price=1200,
    )
    product.specifications = [
        Specification(spec_name="RAM", numeric_value=16, spec_value="16 GB")
    ]
    rule = ExpertRule(
        category_id=1,
        rule_code="RAM16",
        rule_name="RAM condition",
        is_active=True,
        purpose="Programming",
        condition_config={"all": [
            {"purpose": "Programming"},
            {"specifications": {"RAM": {"gte": 16}}},
        ]},
    )
    assert RuleEngine.validate_condition_config(rule.condition_config)
    assert RuleEngine.evaluate_rule(
        rule,
        category=category,
        purpose="Programming",
        product=product,
        budget_min=None,
        budget_max=1500,
    )
    rule.condition_config = {"specifications": {"RAM": 16}}
    assert RuleEngine.evaluate_rule(
        rule,
        category=category,
        purpose="Programming",
        product=product,
        budget_min=None,
        budget_max=1500,
    )
    rule.condition_config = {
        "all": [
            {"purpose": "Programming"},
            {"specifications": {"RAM": {"gte": 16}}},
        ]
    }
    assert not RuleEngine.evaluate_rule(
        rule,
        category=category,
        purpose="Study",
        product=product,
        budget_min=None,
        budget_max=1500,
    )
    assert not RuleEngine.validate_condition_config({"RAM": {"gtee": 16}})
