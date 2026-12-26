# Smart Product Selection Expert System (SPS_ES)

A rule-based Flask application that recommends demonstration laptops, smartphones, and headphones using a knowledge base, IF-THEN rules, deterministic scoring, and explainable results.

## Project structure

```text
frontend/
  templates/
  static/
backend/
  app/
    models/
    routes/
    expert_system/
    services/
    utils/
  instance/
  migrations/
  tests/
  requirements.txt
  run.py
docs/
.env.example
```

## Setup

Create a virtual environment and install backend dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
```

Copy `.env.example` to `.env` and set local values:

```text
SECRET_KEY=<random-secret>
DATABASE_URL=sqlite:///backend/instance/sps_es.db
DEMO_ADMIN_USERNAME=<demo-username>
DEMO_ADMIN_PASSWORD=<development-password>
```

## Run

Run the application from the project root:

```powershell
python backend/run.py
```

Open `http://127.0.0.1:5000`.

The Flask application factory is `backend.app.create_app()`. Templates and static assets are loaded from `frontend/templates` and `frontend/static`.

## Demo admin account

Set `DEMO_ADMIN_USERNAME` and `DEMO_ADMIN_PASSWORD` before first startup. Seed initialization creates the account only when the configured username does not already exist, and never overwrites an existing admin password.

## Database preservation

The existing SQLite database was preserved and copied to `backend/instance/sps_es.db`. A pre-refactor copy is retained as `backend/instance/sps_es.pre-restructure.db`. No schema migration or destructive database operation is required for this restructuring.

## Testing

Run the automated suite from the project root:

```powershell
python -m pytest -q backend/tests
```

## Expert system

The expert engine remains under `backend/app/expert_system/`:

- `knowledge_base.py`
- `rule_engine.py`
- `inference_engine.py`
- `recommendation.py`
- `explanation.py`

Its scoring, rule evaluation, ranking, and explanation behavior were not changed during restructuring.
