# Docker development environment

The repository-root `docker-compose.yml` starts the FastAPI backend for local
development. It intentionally defines no PostgreSQL or Redis services in
NEXA-01. Future changes can add local dependencies when their owning feature is
implemented and tested.
