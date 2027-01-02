# AURA — Autonomous Research & Execution Agent
**Tagline:** From questions to verified actions.

AURA turns complex objectives into transparent, source-backed research workflows. It plans, researches, collects evidence, verifies claims, and creates reports. Consequential external actions require explicit human approval.

## Product flow
1. User submits an objective and constraints.
2. AURA creates a bounded execution plan.
3. Research tools search and read permitted sources.
4. Evidence is stored with source metadata.
5. A verifier checks claim/source support.
6. A report is generated with citations and export options.
7. User can inspect events, sources, artifacts, and run history.

## Stack
- Frontend: Next.js App Router, TypeScript, Tailwind CSS, shadcn/ui.
- Backend: Python, FastAPI, Pydantic.
- Orchestration: LangGraph behind an `AgentRunner` interface.
- Database: PostgreSQL; add pgvector during document-retrieval milestone.
- Streaming: Server-Sent Events (SSE), with persisted/replayable events.
- Search and LLM: provider adapters plus deterministic mock providers.
- Browser reading: isolated Playwright worker, restricted to permitted read-only access.
- Testing: Pytest, Vitest, Playwright.
- Local environment: Docker Compose.
- Git: feature branches and Conventional Commits.

## Repository layout
```text
aura/
├── AGENTS.md
├── README.md
├── PROJECT_STATUS.md
├── ROADMAP.md
├── TASKS.md
├── DECISIONS.md
├── GIT_WORKFLOW.md
├── SECURITY.md
├── frontend/
├── backend/
├── docs/
└── prompts/
```

## MVP scope
A user can create a research run, inspect its plan and live progress, view sources, and receive a citation-backed report. Runs persist and can be cancelled/resumed. The initial tools are read-only. Do not implement unrestricted shell execution, autonomous email sending, purchases, publishing, deletion, or account changes.

## Setup
OpenCode scaffolds the frontend and backend first, then adds PostgreSQL and migrations. Follow `AGENTS.md` and work one task at a time.

### Prerequisites
- Node.js 22+ and npm 10+
- **Python 3.11+** (Python 3.9 will fail with a Pydantic/FastAPI `Undefined` import error)

### Backend (FastAPI)
On Windows, `python` on PATH may be Python 3.9 — use the `py -3.11` launcher or the
provided script:
```powershell
cd backend
.\run.ps1
```
Or manually:
```bash
cd backend
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements-dev.txt
.venv/Scripts/python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
On macOS/Linux, use `python3.11 -m venv .venv` and `.venv/bin/python`.
### API endpoints (current)
| Method | Path | Description |
|---|---|---|
| GET | `/health`, `/api/v1/health` | Liveness JSON: `{"status":"ok","service":"aura-backend","version":"0.1.0"}` |
| GET | `/api/v1/health/ready` | DB readiness (200 `{"status":"ok","database":"ok"}`, 503 if unavailable) |
| GET | `/api/v1/version` | Service name and version |
| POST | `/api/v1/runs` | Create a queued research run (201) |
| GET | `/api/v1/runs` | Paginated runs for the current actor (`limit`, `offset`) |
| GET | `/api/v1/runs/{run_id}` | Run detail, constraints, plan |
| POST | `/api/v1/runs/{run_id}/cancel` | Cooperative cancellation (idempotent; 409 if finished) |
| GET | `/api/v1/runs/{run_id}/events` | SSE stream of persisted events; replay via `Last-Event-ID` or `?after=` |
| GET | `/api/v1/runs/{run_id}/report` | Citation-backed report (404 until generated) |
| GET | `/api/v1/runs/{run_id}/sources` | Normalized sources and evidence snippets |
| GET | `/api/v1/approvals/{approval_id}` | Persisted approval status |
| POST | `/api/v1/approvals/{approval_id}/approve` | Grant approval (server-verified at execution) |
| POST | `/api/v1/approvals/{approval_id}/reject` | Reject approval |
| POST | `/api/v1/documents` | Upload PDF/DOCX/TXT/Markdown (multipart, ≤5 MB) |
| GET | `/api/v1/documents`, `/api/v1/documents/{id}` | List/get owned documents |
| POST | `/api/v1/documents/qa` | Document-grounded Q&A with file/page/section citations |

CORS is restricted to `CORS_ORIGINS` (default `http://127.0.0.1:3000,http://localhost:3000`).
Authentication is deferred; `AURA_DEV_USER_ID` / `AURA_DEV_WORKSPACE_ID` define the
dev actor, and all run queries are scoped to that actor.
Tests: `cd backend && python -m pytest -q`

### Database (local default: on-demand SQLite)
No database service is required for local development. The backend opens a SQLite
file on demand at `DATABASE_URL` (default `sqlite:///./data/aura.db`), creating the
parent directory and file automatically. Override with an environment variable:
```bash
# PowerShell
$env:DATABASE_URL = "sqlite:///./data/my-run.db"
```
`docker-compose.yml` defines an optional PostgreSQL service for future use; Docker
is not started or required by the default workflow.

### Database migrations
Schema changes are versioned in `backend/app/repositories/migrations.py` and applied
idempotently on demand:
```bash
cd backend
python -m app.repositories.migrate
```
Tables: `users`, `workspaces`, `research_runs`, `run_events`, `research_steps`,
`sources`, `evidence`, `artifacts`, `approvals`, plus `schema_migrations`.

### Limits and retention
Server-side rate limits apply to run creation and uploads (10/minute per actor by
default, HTTP 429 with `Retry-After`). Retention cleanup removes events,
checkpoints, and runs older than 30 days:
```bash
cd backend
python -m app.services.retention
```

### Environment configuration
Copy `.env.example` to `backend/.env` (never commit `.env`) and adjust as needed. The
backend loads `backend/.env` on startup without overriding existing environment
variables, and validates settings on load, raising a `ConfigError` listing every
invalid variable: `AURA_ENV`, `LOG_LEVEL`, `DATABASE_URL`, `REQUEST_TIMEOUT_SECONDS`,
`CORS_ORIGINS`, `LLM_PROVIDER`, `NVIDIA_MODEL`, and optional provider keys.

### LLM provider
Set `LLM_PROVIDER=nvidia`, `NVIDIA_MODEL` (default
`nvidia/nemotron-3.5-super-vl-120b-a12b`), and `NVIDIA_API_KEY` in `backend/.env` or
the environment. The key stays on the backend only. With `LLM_PROVIDER=mock` (default)
or no key, deterministic mock providers are used so tests need no credentials.

### Frontend (Next.js)
```bash
cd frontend
npm ci
npm run dev
```
Open `http://127.0.0.1:3000`. Set `NEXT_PUBLIC_API_BASE_URL` (default
`http://127.0.0.1:8000`) if the backend runs elsewhere.

## Deployment & guides
- `docs/DEPLOYMENT.md` — production build, environment, and deployment steps.
- `docs/THREAT_MODEL.md` — assets, trust boundaries, threats, and mitigations.
- `docs/DEMO.md` — end-to-end demo script.

## Checks
Run from the repository root:
```bash
# Backend
cd backend
python -m ruff check .
python -m ruff format --check .
python -m mypy app
python -m pytest -q
cd ..

# Frontend
cd frontend
npm run lint
npm run typecheck
npm run build
```
Format backend code with `python -m ruff format .` in `backend/`.

Browser E2E (requires backend running on `127.0.0.1:8000` and Playwright Chromium):
```bash
npx playwright install chromium   # once
cd frontend
npm run test:e2e
```

## MVP acceptance
- Create/list/view/cancel research runs.
- Persist plans, steps, events, sources, and report artifacts.
- Stream progress and replay missed events after reconnect.
- Validate that every citation refers to a stored source.
- Mock providers allow tests without paid API keys.
- Approval is checked server-side before any future side effect.
- Fresh-clone setup and tests are documented.
