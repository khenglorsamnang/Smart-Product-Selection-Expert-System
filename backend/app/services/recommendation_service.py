
from backend.app.models import (
    Product,
    Role,
    Case,
    CaseRecommendation,
    CaseFiredRule,
)
from backend.app.expert_system.recommendation import recommend
from backend.app.extensions import db
from backend.app.expert_system.explanation import build_explanation


def _match_role(rule_text, rules):
    """Find a matching database role without inventing a role ID."""
    if not isinstance(rule_text, str):
        return None

    text = rule_text.strip()

    for rule in rules:
        code = (rule.rule_code or "").strip()
        if code and text.startswith(f"{code}:"):
            return rule

    return None


def get_recommendations(
    category,
    budget_min,
    budget_max,
    purpose,
    preferred_brand,
    required_specs,
):
    products = Product.query.filter_by(
        category_id=category.id,
        is_active=True,
    ).all()

    rules = Role.query.filter_by(
        category_id=category.id,
    ).all()

    requirements = {
        "category": category,
        "budget_min": budget_min,
        "budget_max": budget_max,
        "purpose": purpose,
        "preferred_brand": preferred_brand,
        "required_specs": required_specs,
    }

    output = recommend(products, rules, requirements)

    for group in ("matching", "alternatives"):
        for result in output[group]:
            result["explanation"] = build_explanation(result)

    result_snapshot = [
        {
            "product_id": result["product"].id,
            "name": result["product"].name,
            "brand": result["product"].brand,
            "price": result["product"].price,
            "score": result["score"],
            "status": result["status"],
            "explanation": result["explanation"],
        }
        for result in output["all"]
    ]

    history = Case(
        category_id=category.id,
        budget_min=budget_min,
        budget_max=budget_max,
        purpose=purpose,
        preferred_brand=preferred_brand,
        result_data={
            "matching_ids": [
                result["product"].id for result in output["matching"]
            ],
            "alternative_ids": [
                result["product"].id for result in output["alternatives"]
            ],
            "requirements": {
                "budget_min": budget_min,
                "budget_max": budget_max,
                "purpose": purpose,
                "preferred_brand": preferred_brand,
                "required_specs": required_specs,
            },
            "results": result_snapshot,
        },
    )

    try:
        db.session.add(history)
        db.session.flush()

        for order, result in enumerate(output["all"], start=1):
            product = result["product"]
            explanation = result["explanation"]

            recommendation_record = CaseRecommendation(
                case_id=history.id,
                product_id=product.id,
                product_name_snapshot=product.name,
                brand_snapshot=product.brand,
                price_snapshot=product.price,
                score=result["score"],
                status=result["status"],
                explanation=explanation,
                recommendation_order=order,
            )

            db.session.add(recommendation_record)
            db.session.flush()

            activated_rules = explanation.get("activated_rules", [])

            if not isinstance(activated_rules, list):
                activated_rules = []

            for fired_order, raw_text in enumerate(
                activated_rules, start=1
            ):
                if not isinstance(raw_text, str):
                    continue

                matched_role = _match_role(raw_text, rules)

                fired_record = CaseFiredRule(
                    case_id=history.id,
                    recommendation_id=recommendation_record.id,
                    role_id=matched_role.id if matched_role else None,
                    rule_code=(
                        matched_role.rule_code if matched_role else None
                    ),
                    rule_name=(
                        matched_role.rule_name if matched_role else None
                    ),
                    fired_order=fired_order,
                    raw_rule_text=raw_text,
                    source="recommendation_engine",
                )

                db.session.add(fired_record)

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return output
