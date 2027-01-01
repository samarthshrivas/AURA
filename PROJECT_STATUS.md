# AURA Project Status
Only record verified facts. Update at the beginning and end of each implementation session.

- Overall status: In progress
- Current milestone: M1 — App shell and API
- Current task: AURA-041 — Retry/idempotency (Done)
- Last updated: 2027-01-01
- Current branch: feat/AURA-041-retry-idempotency

## Milestones
| Milestone | Status |
|---|---|
| M0 — Foundation | Done |
| M1 — App shell and API | Not started |
| M2 — Research workflow | Done |
| M3 — Agent orchestration | Done |
| M4 — Reliability and safety | In Progress |
| M5 — Files and knowledge | Not started |
| M6 — Release readiness | Not started |

## Work log
- YYYY-MM-DD: Planning files created; implementation not started.
- 2027-01-01: AURA-001 completed on `feat/AURA-001-repository-foundation`. Verified environment (Node v22.13.0, npm 10.9.2, Python 3.11.0, pytest 9.1.1, FastAPI 0.133.1, Docker 28.3.2). Scaffolded minimal Next.js 16.5.3 App Router + TypeScript + Tailwind frontend in `frontend/` and FastAPI backend with typed JSON health endpoint in `backend/`. Preserved all existing files; documented local run commands in `README.md`. Checks: backend `pytest -q` 2 passed; frontend `npm run lint`, `npm run typecheck`, `npm run build` passed; live HTTP checks `/health` and `/` returned 200. Merged via PR #1.
- 2027-01-01: AURA-002 completed on `feat/AURA-002-lightweight-database` per user direction (no Docker execution; lightweight on-demand DB). Added stdlib `sqlite3` on-demand connection with `DATABASE_URL` env config (default `sqlite:///./data/aura.db`), `/api/v1/health/ready` DB readiness endpoint, and optional `docker-compose.yml` PostgreSQL service (not started). Recorded ADR-007. Checks: `python -m pytest -q` 10 passed. Merged via PR #2.
- 2027-01-01: AURA-003 completed on `feat/AURA-003-env-validation`. Added typed `Settings` with `ConfigError` reporting all invalid/missing env values, committed `.env.example` with no secrets, documented env config in `README.md`. Checks: `python -m pytest -q` 15 passed. Merged via PR #3.
- 2027-01-01: AURA-004 completed on `feat/AURA-004-quality-checks`. Configured ruff (lint/format) and strict mypy in `backend/pyproject.toml`, added to `requirements-dev.txt`, documented all backend/frontend check commands in `README.md`. Checks: `ruff check`, `ruff format --check`, `mypy app`, `pytest -q` (15 passed), frontend `lint`/`typecheck`/`build` all passed. Merged via PR #4.
- 2027-01-01: AURA-005 completed on `feat/AURA-005-ci-workflow`. Added `.github/workflows/ci.yml` running backend (ruff check/format, mypy, pytest) and frontend (lint, typecheck, build) checks on push/PR. M0 exit criteria met locally; GitHub Actions run 53154892998 on `main` passed (frontend: success, backend: success). Merged via PR #5.
- 2027-01-01: AURA-010 completed on `feat/AURA-010-data-model`. Added domain enums, versioned idempotent SQLite migration `0001_initial` covering all DATA_MODEL tables, and `python -m app.repositories.migrate` CLI. Checks: `ruff check`, `ruff format --check`, `mypy app` (15 source files), `pytest -q` 18 passed; CLI applied migration once then reported up to date. Merged via PR #6.
- 2027-01-01: AURA-011 completed on `feat/AURA-011-health-version`. Added `/api/v1/version`, documented all current endpoints in `README.md`, enabled narrow CORS from `CORS_ORIGINS`. Checks: `ruff check`, `ruff format --check`, `mypy app`, `pytest -q` 21 passed. Merged via PR #7.
- 2027-01-01: AURA-012 completed on `feat/AURA-012-frontend-shell`. Added responsive `AppShell`/`SiteHeader` with accessible navigation, dashboard landing page, and placeholder `/runs` and `/tasks/new` routes. Checks: `npm run lint`, `npm run typecheck`, `npm run build` passed; live HTTP 200 on `/`, `/runs`, `/tasks/new`. Merged via PR #8.
- 2027-01-01: AURA-015 completed on `feat/AURA-015-runs-api`. Added typed run schemas, actor-scoped SQLite repository, `POST/GET /api/v1/runs`, `GET /api/v1/runs/{id}`, `POST /api/v1/runs/{id}/cancel`, startup migrations/actor bootstrap, and documented endpoints. Checks: `ruff check`, `ruff format --check`, `mypy app` (19 source files), `pytest -q` 28 passed. Merged via PR #9.
- 2027-01-01: AURA-013 completed on `feat/AURA-013-task-form`. Added typed API client, run types, pure form validation, and `TaskCreateForm` with loading/validation/error/success states wired to `POST /api/v1/runs`. Checks: `npm run lint`, `npm run typecheck`, `npm run build` passed; live HTTP `/tasks/new` 200 with form. Merged via PR #10.
- 2027-01-01: AURA-014 completed on `feat/AURA-014-run-pages`. Added `RunList` and `RunDetailView` with loading/empty/error/success states, cancel controls, and `/runs/[id]` route. Checks: `npm run lint`, `npm run typecheck`, `npm run build` passed; live end-to-end HTTP: created run via API, `/runs` and `/runs/{id}` returned 200, cancel returned `cancelled`. Merged via PR #11.
- 2027-01-01: AURA-016 completed on `feat/AURA-016-sse-events`. Added persisted event repository, initial `run.status` event on creation, and `GET /api/v1/runs/{id}/events` SSE stream with `Last-Event-ID`/`?after=` replay and actor scoping. Checks: `ruff check`, `ruff format --check`, `mypy app` (22 source files), `pytest -q` 33 passed. Merged via PR #12.
- 2027-01-01: AURA-020 completed on `feat/AURA-020-provider-adapters`. Added `LLMProvider`/`SearchProvider` contracts, typed `LLMResponse`/`SearchResult`, deterministic `MockLLMProvider`/`MockSearchProvider`, and factory. Checks: `ruff check`, `ruff format --check`, `mypy app` (27 source files), `pytest -q` 38 passed. Merged via PR #13.
- 2027-01-01: AURA-021 completed on `feat/AURA-021-plan-generation`. Added `ResearchPlan`/`PlanStep` schemas with unique step keys and `generate_plan` bounded by `max_steps` and `MAX_PLAN_STEPS`. Checks: `ruff check`, `ruff format --check`, `mypy app` (30 source files), `pytest -q` 43 passed. Merged via PR #14.
- 2027-01-01: AURA-022 completed on `feat/AURA-022-search-adapter`. Added URL normalization, content hashing, deduplicated source persistence, and actor-scoped source listing. Checks: `ruff check`, `ruff format --check`, `mypy app` (34 source files), `pytest -q` 46 passed. Merged via PR #15.
- 2027-01-01: AURA-023 completed on `feat/AURA-023-safe-page-reader`. Added SSRF-safe reader with scheme/host/DNS/IP checks, manual redirect re-validation, timeout, size/content-type limits, and HTML text extraction. Checks: `ruff check`, `ruff format --check`, `mypy app` (36 source files), `pytest -q` 68 passed. Merged via PR #16.
- 2027-01-01: AURA-024 completed on `feat/AURA-024-evidence-storage`. Added `EvidenceRecord` schema, evidence repository with actor-scoped listing, and `store_evidence_from_sources` with deduplication. Checks: `ruff check`, `ruff format --check`, `mypy app` (39 source files), `pytest -q` 70 passed. Merged via PR #17.
- 2027-01-01: NVIDIA provider wired on `feat/AURA-020-nvidia-provider` per user request. Added `NVIDIALLMProvider` (stdlib HTTP to NVIDIA NIM chat completions), `LLM_PROVIDER`/`NVIDIA_MODEL`/`NVIDIA_API_KEY` settings with validation, stdlib `backend/.env` loader, and factory selection. Key stored only in gitignored `backend/.env`; documented setup in `README.md` and `.env.example`. Checks: `ruff check`, `ruff format --check`, `mypy app` (40 source files), `pytest -q` 75 passed; live call to `nvidia/nemotron-3.5-super-vl-120b-a12b` returned `OK`. Merged via PR #18.
- 2027-01-01: AURA-025 completed on `feat/AURA-025-report-generation`. Added `ResearchReport`/`ReportSection`/`Citation` schemas, `generate_report` grounded strictly in stored source IDs, and artifact persistence with actor-scoped retrieval. Checks: `ruff check`, `ruff format --check`, `mypy app` (43 source files), `pytest -q` 77 passed. Merged via PR #19.
- 2027-01-01: AURA-026 completed on `feat/AURA-026-report-sources-ui`. Added `/api/v1/runs/{id}/report` and `/sources` endpoints, frontend types/client methods, and `ReportAndSources` panel with navigable citation links and evidence snippets. Checks: backend `ruff`/`mypy`/`pytest -q` 81 passed; frontend `lint`/`typecheck`/`build` passed. Merged via PR #20.
- 2027-01-01: AURA-027 completed on `feat/AURA-027-citation-validator`. Added `validate_citations`/`validate_report_or_raise` rejecting unknown, undeclared, and duplicate source IDs, wired into `generate_report`. Checks: `ruff check`, `ruff format --check`, `mypy app` (46 source files), `pytest -q` 86 passed. M2 complete. Merged via PR #21.
- 2027-01-01: AURA-030 completed on `feat/AURA-030-langgraph-runner`. Added typed `ResearchState`, `AgentRunner` interface, and `LangGraphAgentRunner` with validate→plan graph; added `langgraph>=1.0` to requirements. Checks: `ruff check`, `ruff format --check`, `mypy app` (49 source files), `pytest -q` 89 passed. Merged via PR #22.
- 2027-01-01: AURA-031 completed on `feat/AURA-031-tool-registry`. Added `ToolRegistry` with allowlisted specs, action classes, required-arg validation, explicit write approval, timeouts, and hashed audit records. Checks: `ruff check`, `ruff format --check`, `mypy app` (50 source files), `pytest -q` 94 passed. Merged via PR #23.
- 2027-01-01: AURA-032 completed on `feat/AURA-032-graph-nodes`. Added `AgentDependencies` and planner/researcher/synthesizer/verifier node contracts wired into `LangGraphAgentRunner`. Checks: `ruff check`, `ruff format --check`, `mypy app` (51 source files), `pytest -q` 99 passed. Merged via PR #24.
- 2027-01-01: AURA-033 completed on `feat/AURA-033-checkpoint-resume`. Added migration `0002_checkpoints`, typed state JSON serialization, checkpoint repository, `run_from`/`run_with_checkpoints`, and `resume_run`. Checks: `ruff check`, `ruff format --check`, `mypy app` (53 source files), `pytest -q` 103 passed. Merged via PR #25.
- 2027-01-01: AURA-034 completed on `feat/AURA-034-run-budgets`. Added `BudgetTracker` enforcing step, source, time, and usage limits with explicit stop reasons wired into `LangGraphAgentRunner`. Checks: `ruff check`, `ruff format --check`, `mypy app` (54 source files), `pytest -q` 107 passed. Merged via PR #26.
- 2027-01-01: AURA-035 completed on `feat/AURA-035-mcp-adapter`. Added `MCPClientAdapter` with configured server allowlist, tool allowlist, SSRF-checked default transport, and env config. Fixed nondeterministic checkpoint/artifact ordering by using `rowid`. Checks: `ruff check`, `ruff format --check`, `mypy app` (55 source files), `pytest -q` 112 passed. M3 complete. Merged via PR #27.
- 2027-01-01: AURA-040 completed on `feat/AURA-040-approval-workflow`. Added approval schemas/repository/API and `execute_with_approval` enforcing exact action, target, arguments hash, user, and expiry at execution time. Checks: `ruff check`, `ruff format --check`, `mypy app` (59 source files), `pytest -q` 117 passed. Merged via PR #28.
- 2027-01-01: AURA-041 completed on `feat/AURA-041-retry-idempotency`. Added `retry_transient` with bounded exponential backoff and `execute_idempotent` backed by migration `0003_idempotency`. Checks: `ruff check`, `ruff format --check`, `mypy app` (61 source files), `pytest -q` 122 passed.

## Blockers / decisions pending
- Select initial LLM provider.
- Select web-search provider and check API terms/limits.
- Select deployment platform.
- No implementation blockers known yet.
