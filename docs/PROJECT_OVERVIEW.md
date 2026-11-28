# Project Overview

## Purpose and vision

NEXA AI is an AI-powered personal assistant mobile application. Its vision is
to offer a secure, mobile-first assistant that helps people bring useful
information and personal workflows together.

## Intended capabilities

The product roadmap anticipates assistant experiences, personal information
management, and external integrations. These are future capabilities, not
implemented in NEXA-01.

## Target users

People who want a convenient personal assistant on mobile, with extensible
intelligence and integrations as the product develops.

## Technology

- Flutter and Dart for the mobile client.
- Python 3.12, FastAPI, and Pydantic for the backend.
- PostgreSQL 16, async SQLAlchemy, Alembic, and Redis 7 for persistence and
  dependency readiness.
- Background workers for future asynchronous work.
- LLM, RAG, and LangGraph-based orchestration for future AI features.
- Docker for local development; Terraform and deployment configuration are
  reserved for later infrastructure milestones.

NEXA-01 initializes the FastAPI service, health API, repository conventions,
and documentation. NEXA-02 adds database models and migrations, async
repositories, PostgreSQL, and Redis readiness. No mobile app, authentication,
or AI integration is included.
