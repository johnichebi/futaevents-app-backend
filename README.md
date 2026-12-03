# FUTA Events Backend (v1)

FastAPI + PostgreSQL (async SQLAlchemy 2.0, Alembic).

v1 scope: accounts, events, bookmarks, RSVPs with a live count.

## Run
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env            # set SECRET_KEY: openssl rand -hex 32
    docker compose up -d            # Postgres
    alembic upgrade head            # apply database migrations
    uvicorn app.main:app --host 0.0.0.0 --port 8000

Docs: http://localhost:8000/docs

## Endpoints (/api/v1)
- POST /auth/register, POST /auth/login, GET /auth/me
- POST /events, GET /events, GET /events/{id}, GET /events/{id}/count
- PATCH /events/{id} and DELETE /events/{id} (host only)
- GET /me/events (events created by the signed-in host)
- POST|DELETE /events/{id}/rsvp, GET /me/rsvps
- POST|DELETE /events/{id}/bookmark, GET /me/bookmarks

Events may have an optional positive capacity. Events default to published; cancelling one preserves existing RSVPs and prevents new RSVPs.
