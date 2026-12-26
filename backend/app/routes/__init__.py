from backend.app.routes.auth import auth_bp
from backend.app.routes.admin import admin_bp
from backend.app.routes.products import product_bp
from backend.app.routes.recommendations import recommendation_bp
from backend.app.routes.categories import categories_bp
from backend.app.routes.rules import rules_bp

__all__ = ["auth_bp", "admin_bp", "product_bp", "recommendation_bp", "categories_bp", "rules_bp"]
