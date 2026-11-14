# FastAPI Starter

A production-oriented FastAPI template using Python 3.12+, async SQLAlchemy 2.0, PostgreSQL, Alembic, JWT authentication, Pydantic Settings, HTTPX, pytest and Ruff.

## Quick start

Install [uv](https://docs.astral.sh/uv/), then:

```bash
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`; OpenAPI docs are at `/docs`. For local PostgreSQL, run `docker compose up -d db` first. To run everything in Docker:

```bash
cp .env.example .env
docker compose up --build
```

## Configuration

Settings are loaded from environment variables and `.env`. Production must provide a strong `SECRET_KEY`; do not commit `.env`. `DATABASE_URL` uses the async PostgreSQL driver (`postgresql+asyncpg://...`).

## API examples

```bash
curl -X POST http://localhost:8000/api/v1/auth/register -H 'Content-Type: application/json' -d '{"email":"you@example.com","full_name":"Your Name","password":"correct horse battery staple"}'
curl http://localhost:8000/api/v1/health
```

Authentication endpoints return short-lived access tokens and refresh tokens. Protected user endpoints use `Authorization: Bearer <access_token>`. Role checks can be added with `require_roles("admin")` in `app/api/deps.py`.

## Structure

`app/api` contains routers and dependencies; `app/services` contains business logic; `app/repositories` contains data access; `app/models` contains SQLAlchemy models; `app/schemas` contains API contracts; `app/core` contains configuration, security and logging. Add a feature by creating its model, schemas, repository, service and router, then including its router in `app/api/router.py`.

## Development commands

```bash
uv run pytest
uv run ruff check .
uv run ruff format .
uv run alembic revision --autogenerate -m "describe change"
uv run alembic upgrade head
```

The template owns database sessions per request, uses FastAPI lifespan for reusable HTTPX resources, emits request IDs, provides liveness/readiness endpoints, and leaves distributed rate limiting as an explicit deployment choice.
