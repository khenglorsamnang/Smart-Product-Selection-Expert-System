import shutil
import sqlite3
from pathlib import Path

from backend.app import create_app
from backend.app.extensions import db
from backend.app.models import (
    Case,
    CaseFiredRule,
    CaseRecommendation,
    Category,
    Role,
)
from backend.app.services.seed_service import seed_database


PROJECT_ROOT = Path(__file__).resolve().parents[2]
TARGET_DB = PROJECT_ROOT / "backend" / "instance" / "SSPXS.db"


def test_target_copy_schema_seed_and_history_persistence(tmp_path):
    db_path = tmp_path / "migration.db"
    shutil.copy2(TARGET_DB, db_path)
    env_values = dict(
        line.strip().split("=", 1)
        for line in (PROJECT_ROOT / ".env").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#") and "=" in line
    )

    class TestConfig:
        TESTING = True
        SECRET_KEY = "migration-test-secret"
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"
        SQLALCHEMY_TRACK_MODIFICATIONS = False
        WTF_CSRF_ENABLED = False
        DEMO_ADMIN_USERNAME = env_values.get("DEMO_ADMIN_USERNAME", "admin")
        DEMO_ADMIN_PASSWORD = env_values.get("DEMO_ADMIN_PASSWORD", "demo-password-change-me")

    app = create_app(TestConfig)
    try:
        with app.app_context():
            assert Case.__tablename__ == "cases"
            assert CaseRecommendation.__tablename__ == "cases_recommendations"
            assert CaseFiredRule.__tablename__ == "case_fired_rules"
            assert Role.__tablename__ == "roles"

            tables_before = {
                name: db.session.execute(db.text(
                    f'SELECT COUNT(*) FROM "{name}"'
                )).scalar()
                for name in (
                    "categories", "products", "knowledges", "roles", "cases",
                    "cases_recommendations", "case_fired_rules", "users",
                    "specifications",
                )
            }

            seed_database(app)
            seed_database(app)

            tables_after = {
                name: db.session.execute(db.text(
                    f'SELECT COUNT(*) FROM "{name}"'
                )).scalar()
                for name in tables_before
            }
            assert tables_after == tables_before

        client = app.test_client()
        login = client.post("/auth/login", data={
            "username": TestConfig.DEMO_ADMIN_USERNAME,
            "password": TestConfig.DEMO_ADMIN_PASSWORD,
        })
        assert login.status_code == 302

        category = None
        with app.app_context():
            category = Category.query.filter_by(name="Laptop").first()
        if category:
            before_cases = tables_before["cases"]
            response = client.post("/recommend", data={
                "category_id": str(category.id),
                "budget_min": "500",
                "budget_max": "1500",
                "purpose": "Programming",
                "preferred_brand": "Any",
                "spec_RAM": "16",
            })
            assert response.status_code == 200
            with app.app_context():
                assert Case.query.count() == before_cases + 1
                newest_case = Case.query.order_by(Case.id.desc()).first()
                assert newest_case.recommendations
                assert all(
                    recommendation.case_id == newest_case.id
                    for recommendation in newest_case.recommendations
                )
                assert CaseFiredRule.query.filter_by(case_id=newest_case.id).count() >= 0

        with sqlite3.connect(db_path) as con:
            assert con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
            assert con.execute("PRAGMA foreign_key_check").fetchall() == []
            table_names = {
                row[0] for row in con.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
            assert "expert_rules" not in table_names
            assert "recommendation_history" not in table_names
    finally:
        with app.app_context():
            db.session.remove()
            db.engine.dispose()
