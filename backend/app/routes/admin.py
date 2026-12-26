from datetime import date, datetime, time
from flask import Blueprint, render_template, request, redirect, url_for, flash
from math import isfinite
from sqlalchemy.exc import IntegrityError
from urllib.parse import urlsplit

from backend.app.extensions import db
from backend.app.models import Category, Product, Specification, ExpertRule, RecommendationHistory
from backend.app.routes.auth import admin_required


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _is_valid_image_url(value):
    if not value:
        return True
    if len(value) > 255 or "\\" in value or any(char.isspace() for char in value):
        return False
    if value.startswith("/"):
        return not value.startswith("//")
    try:
        parsed = urlsplit(value)
    except ValueError:
        return False
    return (
        parsed.scheme.lower() in ("http", "https")
        and bool(parsed.netloc)
        and parsed.hostname is not None
    )


@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "products": Product.query.count(),
        "categories": Category.query.count(),
        "rules": ExpertRule.query.count(),
        "requests": RecommendationHistory.query.count(),
    }
    recent_products = Product.query.order_by(Product.created_at.desc()).limit(5).all()
    recent_history = RecommendationHistory.query.order_by(
        RecommendationHistory.created_at.desc()
    ).limit(5).all()
    activity_rows = (
        db.session.query(Category.name, db.func.count(RecommendationHistory.id))
        .outerjoin(RecommendationHistory, RecommendationHistory.category_id == Category.id)
        .group_by(Category.id, Category.name)
        .order_by(Category.name)
        .all()
    )
    max_activity = max((count for _name, count in activity_rows), default=0)
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_products=recent_products,
        recent_history=recent_history,
        activity_rows=activity_rows,
        max_activity=max_activity,
    )


@admin_bp.route("/products")
@admin_required
def products():
    search = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)
    brand = request.args.get("brand", "").strip()
    status = request.args.get("status", "").strip()
    query = Product.query
    if search:
        query = query.filter(db.or_(Product.name.ilike(f"%{search}%"), Product.brand.ilike(f"%{search}%")))
    if category_id:
        query = query.filter_by(category_id=category_id)
    if brand:
        query = query.filter(Product.brand.ilike(f"%{brand}%"))
    if status in ("active", "inactive"):
        query = query.filter_by(is_active=(status == "active"))
    brands = sorted({value[0] for value in db.session.query(Product.brand).distinct().all() if value[0]})
    page = request.args.get("page", 1, type=int)
    pagination = query.order_by(Product.name).paginate(page=page, per_page=10, error_out=False)
    categories = Category.query.order_by(Category.name).all()
    return render_template(
        "admin/products.html",
        pagination=pagination,
        categories=categories,
        search=search,
        selected_category=category_id,
        brands=brands,
        selected_brand=brand,
        selected_status=status,
    )


@admin_bp.route("/products/create", methods=["GET", "POST"])
@admin_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def product_form(product_id=None):
    product = Product.query.get_or_404(product_id) if product_id else None
    categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()
    if product and product.category not in categories:
        categories.append(product.category)
        categories.sort(key=lambda category: category.name.lower())
    form_data = request.form if request.method == "POST" else {}
    image_value = form_data.get("image_url", product.image_url if product else "").strip()
    preview_image_url = (
        image_value if image_value and _is_valid_image_url(image_value)
        else url_for("static", filename="images/placeholder.svg")
    )
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        brand = request.form.get("brand", "").strip()
        try:
            price = float(request.form.get("price", ""))
        except (TypeError, ValueError):
            price = -1
        category_id = request.form.get("category_id", type=int)
        category = Category.query.get(category_id) if category_id else None
        image_url = request.form.get("image_url", "").strip()
        if category and not category.is_active and (
            product is None or product.category_id != category.id
        ):
            category = None
        if not _is_valid_image_url(image_url):
            flash("Image URL must be an HTTP(S) URL or a root-relative path.", "danger")
        elif (
            not name or len(name) > 160 or not brand or len(brand) > 80
            or not isfinite(price) or price < 0 or not category
        ):
            flash("Name (up to 160 characters), brand (up to 80 characters), category, and a valid price are required.", "danger")
        else:
            if not product:
                product = Product()
                db.session.add(product)
            product.category_id = category.id
            product.name = name
            product.brand = brand
            product.price = price
            product.image_url = image_url or "/static/images/placeholder.svg"
            product.description = request.form.get("description", "").strip()
            product.is_active = request.form.get("is_active") == "on"
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash("The product could not be saved because its data conflicts with an existing record.", "danger")
                return render_template("admin/product_form.html", product=product, categories=categories, form_data=form_data, preview_image_url=preview_image_url)
            flash("Product saved.", "success")
            return redirect(url_for("admin.products"))
    return render_template(
        "admin/product_form.html",
        product=product,
        categories=categories,
        form_data=form_data,
        preview_image_url=preview_image_url,
    )


@admin_bp.route("/products/<int:product_id>/delete", methods=["POST"])
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash("Product deleted.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/products/<int:product_id>/specifications", methods=["GET", "POST"])
@admin_required
def specifications(product_id):
    product = Product.query.get_or_404(product_id)
    if request.method == "POST":
        spec_name = request.form.get("spec_name", "").strip()
        spec_value = request.form.get("spec_value", "").strip()
        numeric_raw = request.form.get("numeric_value", "").strip()
        unit = request.form.get("unit", "").strip()
        try:
            numeric_value = float(numeric_raw) if numeric_raw else None
        except ValueError:
            numeric_value = float("nan")
        if not spec_name:
            flash("Specification name is required.", "danger")
        elif numeric_value is not None and (
            not isfinite(numeric_value) or numeric_value < 0
        ):
            flash("Numeric value must be a finite number greater than or equal to zero.", "danger")
        else:
            spec = Specification.query.filter_by(product_id=product.id, spec_name=spec_name).first()
            if not spec:
                spec = Specification(product_id=product.id)
                db.session.add(spec)
            spec.spec_name = spec_name
            spec.spec_value = spec_value
            spec.numeric_value = numeric_value
            spec.unit = unit
            db.session.commit()
            flash("Specification saved.", "success")
            return redirect(url_for("admin.specifications", product_id=product.id))
    return render_template("admin/specifications.html", product=product)


@admin_bp.route("/specifications/<int:spec_id>/delete", methods=["POST"])
@admin_required
def delete_specification(spec_id):
    spec = Specification.query.get_or_404(spec_id)
    product_id = spec.product_id
    db.session.delete(spec)
    db.session.commit()
    flash("Specification deleted.", "success")
    return redirect(url_for("admin.specifications", product_id=product_id))


@admin_bp.route("/knowledge")
@admin_required
def knowledge():
    categories = Category.query.order_by(Category.name).all()
    return render_template("admin/knowledge.html", categories=categories)


@admin_bp.route("/history")
@admin_required
def history():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)
    date_from = request.args.get("date_from", "").strip()
    date_to = request.args.get("date_to", "").strip()
    if date_from and not _is_valid_date(date_from):
        date_from = ""
        flash("Invalid start date filter was ignored.", "warning")
    if date_to and not _is_valid_date(date_to):
        date_to = ""
        flash("Invalid end date filter was ignored.", "warning")
    query = RecommendationHistory.query
    if category_id:
        query = query.filter_by(category_id=category_id)
    if date_from:
        query = query.filter(
            RecommendationHistory.created_at >= datetime.combine(date.fromisoformat(date_from), time.min)
        )
    if date_to:
        query = query.filter(
            RecommendationHistory.created_at <= datetime.combine(date.fromisoformat(date_to), time.max)
        )
    if search:
        query = query.join(Category).filter(db.or_(
            Category.name.ilike(f"%{search}%"),
            RecommendationHistory.purpose.ilike(f"%{search}%"),
            RecommendationHistory.preferred_brand.ilike(f"%{search}%"),
        ))
    pagination = query.order_by(
        RecommendationHistory.created_at.desc()
    ).paginate(page=page, per_page=15, error_out=False)
    categories = Category.query.order_by(Category.name).all()
    return render_template(
        "admin/history.html",
        pagination=pagination,
        categories=categories,
        search=search,
        selected_category=category_id,
        date_from=date_from,
        date_to=date_to,
    )


@admin_bp.route("/history/<int:history_id>")
@admin_required
def history_detail(history_id):
    entry = RecommendationHistory.query.get_or_404(history_id)
    return render_template("admin/history_detail.html", entry=entry)


def _is_valid_date(value):
    from datetime import date

    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False
