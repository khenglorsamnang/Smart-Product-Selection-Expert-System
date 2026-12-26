from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.app.models import Category, Product, ExpertRule
from backend.app.routes.auth import admin_required


categories_bp = Blueprint("categories", __name__, url_prefix="/admin")


@categories_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        if not name or len(name) > 80:
            flash("Category name is required and must be 80 characters or fewer.", "danger")
        elif Category.query.filter(func.lower(Category.name) == name.lower()).first():
            flash("A category with that name already exists.", "danger")
        else:
            db.session.add(Category(name=name, description=description))
            try:
                db.session.commit()
                flash("Category created.", "success")
                return redirect(url_for("categories.categories"))
            except IntegrityError:
                db.session.rollback()
                flash("A category with that name already exists.", "danger")
    category_rows = Category.query.order_by(Category.name).all()
    return render_template("admin/categories.html", categories=category_rows)


@categories_bp.route("/categories/<int:category_id>/edit", methods=["POST"])
@admin_required
def edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    is_active = request.form.get("is_active") == "on"
    if not name or len(name) > 80:
        flash("Category name is required and must be 80 characters or fewer.", "danger")
        return redirect(url_for("categories.categories"))
    duplicate = Category.query.filter(
        func.lower(Category.name) == name.lower(),
        Category.id != category.id,
    ).first()
    if duplicate:
        flash("A category with that name already exists.", "danger")
        return redirect(url_for("categories.categories"))
    category.name = name
    category.description = description
    category.is_active = is_active
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("A category with that name already exists.", "danger")
        return redirect(url_for("categories.categories"))
    flash("Category updated.", "success")
    return redirect(url_for("categories.categories"))


@categories_bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@admin_required
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    if category.products or category.expert_rules:
        flash(
            "This category still has products or expert rules. Reassign or remove them before deleting it.",
            "warning",
        )
        return redirect(url_for("categories.categories"))
    db.session.delete(category)
    db.session.commit()
    flash("Category deleted.", "success")
    return redirect(url_for("categories.categories"))
