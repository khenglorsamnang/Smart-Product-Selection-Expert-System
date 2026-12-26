# SPS_ES Architecture

## Separation

SPS_ES is organized into a Jinja2 frontend and a Flask backend:

- `frontend/templates/` contains layouts and page templates.
- `frontend/static/` contains CSS, JavaScript, images, and icons.
- `backend/app/` contains the Flask application factory and backend logic.
- `backend/app/models/` contains SQLAlchemy models.
- `backend/app/routes/` contains Flask blueprints and HTTP routes.
- `backend/app/expert_system/` contains the deterministic recommendation engine.
- `backend/app/services/` contains database seeding and recommendation services.
- `backend/instance/` contains the preserved SQLite database.
- `backend/tests/` contains automated tests.

## Request flow

Browser requests enter Flask blueprints in `backend/app/routes/`. Route modules validate input and call services or the expert engine. SQLAlchemy loads and stores application data in SQLite. Jinja2 renders templates from `frontend/templates/`, and `url_for("static", ...)` resolves assets from `frontend/static/`.

## Compatibility

Existing public URLs, admin URLs, authentication behavior, database relationships, and expert-system outputs remain unchanged.

## Database

The application factory uses `DATABASE_URL` when provided. Its default database is `backend/instance/sps_es.db`. Existing records are preserved; `sps_es.pre-restructure.db` is a backup copy.
