# AURA Deployment Guide

AURA runs as two independently deployable apps: a FastAPI backend and a Next.js
frontend. Local and small-scale deployments use on-demand SQLite and require no
external database service or Docker.

## Prerequisites
- Python 3.11+
- Node.js 22+ and npm 10+

## Backend
```bash
cd backend
python -m pip install -r requirements.txt
python -m app.repositories.migrate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Required/optional environment variables (see `.env.example`):
- `AURA_ENV` (`dev` | `test` | `prod`), `LOG_LEVEL`
- `DATABASE_URL` (default `sqlite:///./data/aura.db`)
- `CORS_ORIGINS` (comma-separated exact origins of the frontend)
- `REQUEST_TIMEOUT_SECONDS`
- `LLM_PROVIDER` (`mock` | `nvidia`), `NVIDIA_MODEL`, `NVIDIA_API_KEY` (backend only)

The backend loads `backend/.env` on startup without overriding existing environment
variables. Never commit `.env` or provider keys.

### Health checks
- `GET /health` and `GET /api/v1/health` — liveness JSON
- `GET /api/v1/health/ready` — 200 when the database responds, 503 otherwise

## Frontend
```bash
cd frontend
npm ci
NEXT_PUBLIC_API_BASE_URL=https://api.example.com npm run build
npm run start -- -p 3000
```
`NEXT_PUBLIC_API_BASE_URL` is baked at build time and must match the backend origin
listed in `CORS_ORIGINS`.

## Docker (lightweight Alpine images)
Multi-stage Dockerfiles use `python:3.11-alpine` (backend, runtime deps only, non-root)
and `node:22-alpine` with Next.js `output: "standalone"` (frontend, non-root).
```bash
docker compose -f docker-compose.app.yml up --build
```
This exposes the frontend on `http://localhost:3000` and backend on
`http://localhost:8000`, with a persistent `aura_data` volume for SQLite. Set
`NVIDIA_API_KEY`, `LLM_PROVIDER`, `CORS_ORIGINS`, and `NEXT_PUBLIC_API_BASE_URL`
in the environment before starting.

## Optional PostgreSQL
`docker-compose.yml` defines an optional PostgreSQL service for deployments that
need a shared database server. It is not started by default; set `POSTGRES_PASSWORD`
in the environment before starting it. The current backend storage layer uses
stdlib `sqlite3` with `sqlite:///` URLs; PostgreSQL support requires a DB adapter.

## Production checklist
- [ ] Set `AURA_ENV=prod` and a narrow `CORS_ORIGINS` allowlist.
- [ ] Store `NVIDIA_API_KEY` (and any future credentials) in the backend environment only.
- [ ] Run `python -m app.repositories.migrate` before serving traffic.
- [ ] Use a persistent volume for the SQLite file (`data/`) or a managed DB adapter.
- [ ] Terminate TLS at a reverse proxy and restrict direct DB/file access.
- [ ] Run backend checks (`ruff`, `mypy`, `pytest`) and frontend checks (`lint`, `typecheck`, `build`, `test:e2e`).

## Known limitations
- SQLite is single-writer; run one backend process per SQLite file or move to a
  server database for multi-process deployments.
- Authentication is a dev actor placeholder (`AURA_DEV_USER_ID` /
  `AURA_DEV_WORKSPACE_ID`) until the auth milestone is implemented.
