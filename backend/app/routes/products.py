from flask import Blueprint, render_template, request

from backend.app.models import Product, Category


product_bp = Blueprint("products", __name__, url_prefix="/products")


@product_bp.route("/")
def list_products():
    category_id = request.args.get("category", type=int)
    brand = request.args.get("brand", "").strip()
    query = Product.query.filter_by(is_active=True)
    if category_id:
        query = query.filter_by(category_id=category_id)
    if brand:
        query = query.filter(Product.brand.ilike(f"%{brand}%"))
    products = query.order_by(Product.price.asc()).all()
    categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()
    brands = sorted({p.brand for p in products})
    return render_template(
        "user/products/list.html",
        products=products,
        categories=categories,
        brands=brands,
        selected_category=category_id,
        selected_brand=brand,
    )


@product_bp.route("/<int:product_id>")
def detail(product_id):
    product = Product.query.filter_by(id=product_id, is_active=True).first_or_404()
    return render_template("user/products/detail.html", product=product)
