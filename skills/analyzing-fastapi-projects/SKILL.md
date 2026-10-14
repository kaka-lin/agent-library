---
name: analyzing-fastapi-projects
description: "Domain knowledge for analyzing FastAPI codebases: tech stack, project layout, startup pipeline, request flow. Use when asked to understand, audit, review or summarize a FastAPI app."
---

# Analyzing FastAPI Projects

Adapt these areas to the codebase and the user's question; they are a checklist of what to look at, not a fixed procedure.

## 1. Tech Stack and Dependencies

Look in `pyproject.toml`, `requirements.txt`, etc.

- **Web framework / server**: FastAPI, Uvicorn, Gunicorn
- **Validation**: Pydantic — v1 vs v2 is a critical distinction
- **Database / ORM**: SQLAlchemy, asyncpg, psycopg
- **Infra / background**: Redis, Celery, RQ, Taskiq, arq

## 2. Project Structure

A well-structured FastAPI app usually separates concerns:

- `main.py` / `server.py`: app creation and entry point
- `api/` or `routers/`: route definitions
- `core/`: settings, security, lifespan
- `db/` or `database/`: engine and sessions
- `models/`: SQLAlchemy models (data layer)
- `schemas/`: Pydantic schemas (validation layer)
- `services/` or `crud/`: business logic

Check that business logic is not embedded directly in route handlers.

## 3. Startup Pipeline

1. Entry point (`FastAPI()` instantiation)
2. `lifespan` startup events (DB initialization, background workers)
3. Router registration (`app.include_router()`)

## 4. Request Flow

`APIRouter` → dependency injection (`Depends`) → service/domain logic → database → response model.

Check that authentication and DB sessions go through `Depends`.

## 5. Data Layer and Integrations

- Database session lifecycles and transaction boundaries.
- Where external API calls or message queues are used.

## Reporting

When asked for a report, cover: overview and tech stack; startup and request flow; key directories; how to run, test and migrate (`uvicorn`, `pytest`, `alembic`); and red flags such as sync calls in async routes or fat routers.
