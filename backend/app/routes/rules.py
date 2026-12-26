from flask import Blueprint, render_template, request, redirect, url_for, flash

from backend.app.extensions import db
from backend.app.models import Category, ExpertRule
from backend.app.routes.auth import admin_required
from backend.app.expert_system.rule_engine import RuleEngine
from sqlalchemy.exc import IntegrityError


rules_bp = Blueprint("rules", __name__, url_prefix="/admin")


@rules_bp.route("/rules")
@admin_required
def rules():
    category_id = request.args.get("category", type=int)
    query = ExpertRule.query
    if category_id:
        query = query.filter_by(category_id=category_id)
    rule_rows = query.order_by(ExpertRule.priority, ExpertRule.rule_code).all()
    categories = Category.query.order_by(Category.name).all()
    return render_template(
        "admin/rules.html",
        rules=rule_rows,
        categories=categories,
        selected_category=category_id,
    )


@rules_bp.route("/rules/create", methods=["GET", "POST"])
@rules_bp.route("/rules/<int:rule_id>/edit", methods=["GET", "POST"])
@admin_required
def rule_form(rule_id=None):
    rule = ExpertRule.query.get_or_404(rule_id) if rule_id else None
    categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()
    if rule and rule.category not in categories:
        categories.append(rule.category)
    form_data = request.form if request.method == "POST" else {}
    if request.method == "POST":
        try:
            weight = int(request.form.get("weight", "10"))
            priority = int(request.form.get("priority", "100"))
        except ValueError:
            flash("Weight and priority must be integers.", "danger")
            return render_template("admin/rule_form.html", rule=rule, categories=categories, form_data=form_data)

        purpose = request.form.get("purpose", "").strip()
        if rule:
            condition_config = rule.condition_config or {}
            if isinstance(condition_config, dict) and set(condition_config) == {"purpose"}:
                condition_config = {"purpose": purpose} if purpose else {}
        else:
            condition_config = {"purpose": purpose} if purpose else {}

        if not RuleEngine.validate_condition_config(condition_config):
            flash(
                "The rule's saved conditions are invalid and could not be preserved.",
                "danger",
            )
            return render_template("admin/rule_form.html", rule=rule, categories=categories, form_data=form_data)
        rule_code = request.form.get("rule_code", "").strip()
        rule_name = request.form.get("rule_name", "").strip()
        conclusion = request.form.get("conclusion", "").strip()
        category_id = request.form.get("category_id", type=int)
        category = Category.query.get(category_id) if category_id else None
        if category and not category.is_active and (
            rule is None or rule.category_id != category.id
        ):
            category = None
        duplicate_query = ExpertRule.query.filter(
            db.func.lower(ExpertRule.rule_code) == rule_code.lower()
        ) if rule_code else None
        if duplicate_query is not None and rule:
            duplicate_query = duplicate_query.filter(ExpertRule.id != rule.id)
        duplicate_code = duplicate_query.first() if duplicate_query is not None else None
        if (
            not rule_code or len(rule_code) > 40 or not rule_name or len(rule_name) > 120
            or not conclusion or len(conclusion) > 255 or not category
        ):
            flash("Rule code, name, conclusion, and an active category are required.", "danger")
        elif weight < 0 or priority < 0:
            flash("Rule weight and priority must be zero or greater.", "danger")
        elif duplicate_code:
            flash("A rule with that code already exists.", "danger")
        else:
            if not rule:
                rule = ExpertRule()
                db.session.add(rule)
            rule.category_id = category.id
            rule.rule_code = rule_code
            rule.rule_name = rule_name
            rule.purpose = purpose or None
            rule.condition_config = condition_config
            rule.conclusion = conclusion
            rule.weight = weight
            rule.priority = priority
            rule.is_active = request.form.get("is_active") == "on"
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash("A rule with that code already exists.", "danger")
                return render_template("admin/rule_form.html", rule=rule, categories=categories, form_data=form_data)
            flash("Expert rule saved.", "success")
            return redirect(url_for("rules.rules"))
    return render_template("admin/rule_form.html", rule=rule, categories=categories, form_data=form_data)


@rules_bp.route("/rules/<int:rule_id>/toggle", methods=["POST"])
@admin_required
def toggle_rule(rule_id):
    rule = ExpertRule.query.get_or_404(rule_id)
    rule.is_active = not rule.is_active
    db.session.commit()
    flash("Expert rule status updated.", "success")
    return redirect(url_for("rules.rules"))


@rules_bp.route("/rules/<int:rule_id>/delete", methods=["POST"])
@admin_required
def delete_rule(rule_id):
    rule = ExpertRule.query.get_or_404(rule_id)
    db.session.delete(rule)
    db.session.commit()
    flash("Expert rule deleted.", "success")
    return redirect(url_for("rules.rules"))
