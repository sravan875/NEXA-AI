# NEXA AI

NEXA AI is an AI-powered personal assistant mobile application. This repository
contains the Flutter client, a Python/FastAPI backend, and the documentation and
infrastructure foundations for the product.

## Product vision

Provide a secure, useful assistant that can bring personal workflows and
information together through a mobile-first experience. AI, integrations, and
personal data features will be introduced incrementally in later milestones.

## Technology stack

- **Mobile:** Flutter and Dart; Riverpod, Dio, and GoRouter are planned client
  foundations.
- **Backend:** Python 3.12, FastAPI, and Pydantic.
- **Future data and infrastructure:** PostgreSQL, SQLAlchemy, Alembic, Redis,
  Celery, Docker, and Terraform.
- **Future AI architecture:** LLM-based capabilities, retrieval-augmented
  generation (RAG), LangGraph orchestration, and background workers.

Only the FastAPI foundation and a backend-only Docker development service are
initialized in NEXA-01. No database, authentication, AI integration, or Flutter
application is implemented in this milestone.

## Repository structure

```text
backend/                 FastAPI application, configuration, and tests
  app/
    api/                 Versioned API routes
    common/              Shared schemas and utilities
    core/                Application settings and lifecycle
    health/              Health endpoints
  migrations/            Reserved for future database migrations
mobile/
  README.md              Flutter SDK setup and initialization instructions
infrastructure/
  docker/                Docker development environment guidance
  terraform/             Future infrastructure-as-code guidance
  deployment/            Future deployment configuration guidance
docs/                    Product, architecture, and development documentation
scripts/                 Local development script guidance
docker-compose.yml       Backend-only local development service
```

## Prerequisites

- Git
- Python 3.12 (the current environment used to verify this foundation had
  Python 3.13.5; use Python 3.12 for the project runtime)
- Docker Engine with Docker Compose (optional, for container-based backend
  development)
- Flutter SDK and its bundled Dart SDK (required to initialize and run the
  mobile application; see [mobile/README.md](mobile/README.md))

## Backend setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-dev.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Health endpoints are
`/health` and `/api/v1/health`; development OpenAPI and ReDoc are at `/docs`
and `/redoc`.

Alternatively, from the repository root, run `docker compose up --build` to
start the backend service. This Compose configuration does not start or connect
to a database or cache.

Run backend checks from `backend/`:

```powershell
python -m pytest
python -m ruff check app tests
```

## Flutter setup

The Flutter SDK was not available during NEXA-01 initialization, so no
Flutter/Dart project or build is claimed. Follow [mobile/README.md](mobile/README.md)
to install Flutter, initialize the application, add the planned client
dependencies, and run Flutter checks.

## Git branch strategy

`main` is the production branch. Feature branches start from the latest `dev`
branch and are merged into `dev` through reviewed pull requests. Release
changes are promoted from `dev` to `main` through an authorized release pull
request. See [docs/GIT_WORKFLOW.md](docs/GIT_WORKFLOW.md).

## Development roadmap

1. **NEXA-01:** project structure, backend foundation, and documentation.
2. **NEXA-02:** database architecture and persistence foundations.
3. Subsequent branches: Flutter foundation, authentication, profile, and
   product features, each scoped and reviewed independently.

Setup steps for future modules will be documented in their respective feature
branches. For architecture and contribution guidance, see [docs/](docs/).
