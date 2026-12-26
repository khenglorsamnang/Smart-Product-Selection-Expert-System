import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", os.environ.get("SPS_ES_SECRET_KEY", "dev-only-change-this-key"))
    database_url = os.environ.get("DATABASE_URL")
    if database_url and database_url.startswith("sqlite:///") and not database_url.startswith("sqlite:////"):
        relative_path = database_url[len("sqlite:///"):]
        database_url = "sqlite:///" + str((PROJECT_ROOT / relative_path).resolve()).replace("\\", "/")
    SQLALCHEMY_DATABASE_URI = database_url or (
        "sqlite:///" + str(PROJECT_ROOT / "backend" / "instance" / "SSPXS.db").replace("\\", "/")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    DEMO_ADMIN_USERNAME = os.environ.get("DEMO_ADMIN_USERNAME", "admin")
    DEMO_ADMIN_PASSWORD = os.environ.get("DEMO_ADMIN_PASSWORD", "demo-password-change-me")
