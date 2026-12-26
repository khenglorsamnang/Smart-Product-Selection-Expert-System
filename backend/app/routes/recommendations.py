from math import isfinite
from flask import Blueprint, render_template, request, session

from backend.app.models import Category, ExpertRule
from backend.app.services.recommendation_service import get_recommendations


recommendation_bp = Blueprint("recommendation", __name__)

SPEC_FIELDS = {
    "Laptop": [
        ("CPU", "CPU"),
        ("RAM", "RAM (GB)"),
        ("Storage", "Storage (GB)"),
        ("GPU", "GPU"),
        ("Screen Size", "Screen size (inch)"),
        ("Battery Life", "Battery life (hours)"),
    ],
    "Smartphone": [
        ("RAM", "RAM (GB)"),
        ("Storage", "Storage (GB)"),
        ("Battery Capacity", "Battery capacity (mAh)"),
        ("Camera", "Camera (MP)"),
        ("Screen Size", "Screen size (inch)"),
        ("Processor", "Processor"),
    ],
    "Headphones": [
        ("Type", "Type"),
        ("Connection", "Connection"),
        ("Battery Life", "Battery life (hours)"),
        ("Noise Cancellation", "Noise cancellation"),
        ("Microphone", "Microphone"),
        ("Sound Quality", "Sound quality"),
    ],
}

PURPOSES = ["Study", "Office", "Programming", "Gaming", "Business", "Entertainment", "General Use"]


@recommendation_bp.route("/recommend", methods=["GET", "POST"])
def recommend():
    categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()
    if request.method == "POST":
        try:
            category_id = int(request.form.get("category_id", "0"))
            budget_min_raw = request.form.get("budget_min", "").strip()
            budget_max_raw = request.form.get("budget_max", "").strip()
            purpose = request.form.get("purpose", "").strip()
            preferred_brand = request.form.get("preferred_brand", "").strip() or "Any"
            budget_max = float(budget_max_raw)
            budget_min = float(budget_min_raw) if budget_min_raw else None
            if not isfinite(budget_max) or budget_max <= 0 or (
                budget_min is not None and (not isfinite(budget_min) or budget_min < 0)
            ):
                raise ValueError
            if budget_min is not None and budget_min > budget_max:
                raise ValueError
            if purpose not in PURPOSES:
                raise ValueError
        except (TypeError, ValueError):
            return render_template(
                "user/recommendations/form.html",
                categories=categories,
                purposes=PURPOSES,
                spec_fields=SPEC_FIELDS,
                error="Please enter a valid budget and select a purpose.",
            )

        category = Category.query.filter_by(id=category_id, is_active=True).first()
        if not category:
            return render_template(
                "user/recommendations/form.html",
                categories=categories,
                purposes=PURPOSES,
                spec_fields=SPEC_FIELDS,
                error="Please select a valid category.",
            )

        required_specs = {}
        invalid_spec = False
        for spec_name, _label in SPEC_FIELDS.get(category.name, []):
            value = request.form.get(f"spec_{spec_name}", "").strip()
            if value:
                if spec_name in ("RAM", "Storage", "Battery Life", "Battery Capacity", "Camera", "Screen Size"):
                    try:
                        numeric_value = float(value)
                        if not isfinite(numeric_value):
                            invalid_spec = True
                        else:
                            required_specs[spec_name] = numeric_value
                    except ValueError:
                        invalid_spec = True
                else:
                    required_specs[spec_name] = value
        if invalid_spec:
            return render_template(
                "user/recommendations/form.html",
                categories=categories,
                purposes=PURPOSES,
                spec_fields=SPEC_FIELDS,
                error="Specification requirements must use valid numbers.",
            )

        output = get_recommendations(
            category, budget_min, budget_max, purpose, preferred_brand, required_specs
        )
        session["last_recommendation"] = {
            "matching": [r["product"].id for r in output["matching"]],
            "alternatives": [r["product"].id for r in output["alternatives"]],
        }
        return render_template(
            "user/recommendations/results.html",
            category=category,
            purpose=purpose,
            budget_min=budget_min,
            budget_max=budget_max,
            preferred_brand=preferred_brand,
            matching=output["matching"],
            alternatives=output["alternatives"],
        )

    return render_template(
        "user/recommendations/form.html",
        categories=categories,
        purposes=PURPOSES,
        spec_fields=SPEC_FIELDS,
        error=None,
    )


@recommendation_bp.route("/compare")
def compare():
    from backend.app.models import Product

    product_ids = request.args.getlist("product", type=int)
    product_ids = list(dict.fromkeys(product_ids))[:3]
    products = Product.query.filter(
        Product.id.in_(product_ids),
        Product.is_active.is_(True),
    ).all() if product_ids else []
    product_order = {product_id: index for index, product_id in enumerate(product_ids)}
    products.sort(key=lambda product: product_order[product.id])
    return render_template("user/recommendations/compare.html", products=products)


