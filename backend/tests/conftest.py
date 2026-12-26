import os
import tempfile

import pytest

from backend.app import create_app
from backend.app.extensions import db


@pytest.fixture()
def app():
    db_fd, db_path = tempfile.mkstemp()
    os.close(db_fd)
    class TestConfig:
        TESTING = True
        SECRET_KEY = "test-secret"
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"
        SQLALCHEMY_TRACK_MODIFICATIONS = False
        WTF_CSRF_ENABLED = False
        DEMO_ADMIN_USERNAME = "admin"
        DEMO_ADMIN_PASSWORD = "test-placeholder-password"

    app = create_app(TestConfig)
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.session.remove()
        db.engine.dispose()
    os.unlink(db_path)


@pytest.fixture()
def client(app):
    return app.test_client()
