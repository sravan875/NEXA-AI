# Migrations

Alembic migration scripts are stored in `versions/`; `env.py` imports the
application's declarative metadata and configures an async PostgreSQL engine.

From `backend/`, use:

```powershell
alembic upgrade head
alembic current
alembic history
alembic downgrade -1
alembic upgrade head
```

Never edit a migration that has already been applied to a shared database.
