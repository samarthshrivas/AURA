# AURA Roadmap

Build a reliable vertical slice before introducing complex multi-agent behavior.

## M0 — Foundation
Scaffold Next.js frontend and FastAPI backend; Docker Compose PostgreSQL; env validation; health endpoints; lint, format, type-check, tests, CI; Git conventions.
**Exit:** fresh setup works, frontend reaches backend health endpoint, backend connects to DB.

## M1 — Product shell and lifecycle
Dashboard, new-task form, run list/detail, create/list/get/cancel API, migrations, typed models, persisted events and SSE replay.
**Exit:** runs can be created, inspected, cancelled; UI handles loading/empty/error states.

## M2 — Single-agent research workflow
Provider interfaces and mocks; bounded plan generation; web search adapter; safe page reader; source/evidence storage; report generation; citation validator; report/source UI.
**Exit:** one research objective runs end-to-end and factual report sections link to stored sources.

## M3 — Agent orchestration
LangGraph state and nodes; allowlisted tool registry; planner/researcher/synthesizer/verifier nodes; checkpoints; resume; step/time/usage budgets; configured MCP client.
**Exit:** tool calls are permissioned and audited; interrupted runs resume; no arbitrary tool names.

## M4 — Reliability and safety
Approval UI and server-side checks; idempotency; retry policy; cancellation; structured logs/traces; prompt-injection tests; evaluation set.
**Exit:** no approval means no side effect; retries do not duplicate actions; failure reasons are visible.

## M5 — File knowledge
Secure PDF/DOCX/TXT/Markdown uploads; parsing; chunking; pgvector retrieval; workspace permissions; document citations.
**Exit:** answers cite file/page/section and respect ownership.

## M6 — Release readiness
Responsive UI; production Docker build; deployment guide; CI; rate limits/quotas/retention; architecture diagram, threat model, demo script and screenshots.
**Exit:** clean deployment and core end-to-end test pass.

## MVP exclusions
No unrestricted shell execution, arbitrary browser actions, autonomous email sending, purchasing, publishing, deletion, or account changes. No model training. Do not build an agent swarm before the single-agent flow is reliable.
