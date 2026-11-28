# Architecture

## Architectural style

The backend is intended to evolve as a **modular monolith**: a single
deployable FastAPI application with clearly separated API, shared, core, and
domain modules. This keeps initial operations simple while leaving room for
well-bounded capabilities.

## Planned components

### Flutter mobile frontend

Flutter and Dart provide the mobile presentation layer. The intended client
foundation uses Riverpod for state management, Dio for HTTP transport, and
GoRouter for navigation. Feature-specific presentation, domain, and data code
will be separated as mobile features are introduced.

### Python FastAPI backend

FastAPI exposes versioned HTTP APIs and Pydantic defines request and response
contracts. Configuration belongs in the core layer; API routing and product
logic are kept separate. The backend initialized in NEXA-01 contains only
application setup and health endpoints.

### Business logic and modules

Product capabilities will be introduced as modules with explicit boundaries.
Routes should coordinate application behavior rather than contain substantial
business logic. Shared schemas and utilities should remain limited to truly
cross-cutting concerns.

### PostgreSQL data layer

PostgreSQL is the planned relational persistence layer. SQLAlchemy and Alembic
provide async data access and schema evolution. The NEXA-02 foundation defines
user, profile, and preference models, PostgreSQL connection/session management,
repositories, and the initial Alembic migration.

### Redis and background workers

Redis is provisioned in the local NEXA-02 Compose environment and has an async
client used by dependency readiness checks. Caching strategies and Celery
background workers remain future work.

### AI orchestration

Future assistant capabilities may use LLMs, retrieval-augmented generation
(RAG), and LangGraph for orchestration. Model access, prompts, retrieval, and
agent workflows are explicitly outside this initialization milestone.

### External integrations

External services will be integrated behind well-defined backend modules and
interfaces. Credentials must be supplied through secure runtime configuration,
never committed or embedded in the mobile client. No external integration is
implemented here.

## Current versus planned

The current backend is a FastAPI modular foundation with root liveness and
versioned readiness endpoints. Docker Compose starts the backend, PostgreSQL,
and Redis. The mobile directory contains SDK setup instructions because
Flutter was not installed at initialization time. Authentication, workers, AI,
and external integrations remain outside the current implementation.
