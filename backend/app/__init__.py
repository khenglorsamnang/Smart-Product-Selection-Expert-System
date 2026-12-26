import os
from pathlib import Path
from flask import Flask, render_template

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_ROOT = PROJECT_ROOT / "frontend"

if load_dotenv:
    load_dotenv(PROJECT_ROOT / ".env")

from backend.app.config import Config
from backend.app.extensions import db, csrf
from backend.app.models import Category
from backend.app.routes.auth import auth_bp
from backend.app.routes.admin import admin_bp
from backend.app.routes.products import product_bp
from backend.app.routes.recommendations import recommendation_bp
from backend.app.routes.categories import categories_bp
from backend.app.routes.rules import rules_bp
from backend.app.services.seed_service import seed_database


def create_app(config_object=None):
    app = Flask(
        __name__,
        template_folder=str(FRONTEND_ROOT / "templates"),
        static_folder=str(FRONTEND_ROOT / "static"),
    )
    app.config.from_object(config_object or Config)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(recommendation_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(rules_bp)

    @app.context_processor
    def inject_globals():
        return {
            "current_category_count": Category.query.filter_by(is_active=True).count()
        }

    @app.route("/")
    def index():
        categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()
        return render_template("user/home.html", categories=categories)

    with app.app_context():
        db.create_all()
        seed_database(app)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "0") == "1")
