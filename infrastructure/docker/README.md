# Docker development environment

The repository-root `docker-compose.yml` starts the FastAPI backend,
PostgreSQL 16, and Redis 7 for local development. PostgreSQL uses a persistent
named volume and `pg_isready` health check. Redis uses append-only persistence
and a `redis-cli ping` health check. The backend waits for both dependencies to
be healthy before starting.

Start the services with `docker compose up --build -d`, then apply migrations
using `docker compose exec backend alembic upgrade head`. Compose credentials
are development examples only; set `POSTGRES_PASSWORD` to a secure value for
shared environments.
