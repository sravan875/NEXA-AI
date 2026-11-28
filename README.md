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
- **Data and infrastructure:** PostgreSQL 16, async SQLAlchemy 2.x, Alembic,
  Redis 7, Docker Compose, and Terraform for future cloud infrastructure.
- **Future AI architecture:** LLM-based capabilities, retrieval-augmented
  generation (RAG), LangGraph orchestration, and background workers.

NEXA-01 established the FastAPI foundation. NEXA-02 adds PostgreSQL, Redis,
data models, migrations, and repositories. Authentication, AI integration, and
the Flutter application remain future work.

## Repository structure

```text
backend/                 FastAPI application, configuration, and tests
  app/
    api/                 Versioned API routes
    common/              Shared schemas and utilities
    core/                Application settings and lifecycle
    db/                  Async PostgreSQL and Redis infrastructure
    health/              Health endpoints
    models/              User, profile, and preference models
    repositories/        Async persistence repositories
  migrations/            Alembic async migrations
mobile/
  README.md              Flutter SDK setup and initialization instructions
infrastructure/
  docker/                Docker development environment guidance
  terraform/             Future infrastructure-as-code guidance
  deployment/            Future deployment configuration guidance
docs/                    Product, architecture, and development documentation
scripts/                 Local development script guidance
docker-compose.yml       Backend, PostgreSQL, and Redis development services
```

## Prerequisites

- Git
- Python 3.12 (the current verification environment had Python 3.13.5)
- Docker Engine with Docker Compose (for local PostgreSQL and Redis)
- Flutter SDK and its bundled Dart SDK (required to initialize and run the
  mobile application; see [mobile/README.md](mobile/README.md))

## Backend setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-dev.txt
Copy-Item .env.example .env
Set-Location ..
docker compose up -d postgres redis
Set-Location backend
alembic upgrade head
python -m uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Health endpoints are
`/health` and `/api/v1/health`; development OpenAPI and ReDoc are at `/docs`
and `/redoc`.

To start the complete stack from the repository root, run
`docker compose up --build -d`, then apply migrations with
`docker compose exec backend alembic upgrade head`. Compose defaults are
development-only examples; override `POSTGRES_PASSWORD` for shared environments
and never reuse these values in production.

See [docs/DATABASE_ARCHITECTURE.md](docs/DATABASE_ARCHITECTURE.md) for database
setup, migrations, tests, and recovery guidance.

Run backend checks from `backend/`:

```powershell
python -m pytest
python -m ruff check app tests
python -m ruff format --check app tests
python -m alembic upgrade head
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
2. **NEXA-02:** PostgreSQL, Redis, models, migrations, and repositories.
3. Subsequent branches: Flutter foundation, authentication, profile, and
   product features, each scoped and reviewed independently.

Setup steps for future modules will be documented in their respective feature
branches. For architecture and contribution guidance, see [docs/](docs/).
