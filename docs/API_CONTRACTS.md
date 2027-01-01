# AURA API Contracts — Initial Proposal

All routes are under `/api/v1`; FastAPI OpenAPI is the executable contract.

## `POST /runs`
Request:
```json
{
  "objective": "Compare open-source LLMs under 10B parameters",
  "depth": "standard",
  "output_format": "technical_report",
  "constraints": {"max_sources": 12, "max_steps": 20, "max_runtime_seconds": 600}
}
```
Return `201`: `{ "id": "run_uuid", "status": "queued", "created_at": "UTC timestamp" }`.

## Other run endpoints
- `GET /runs` — paginated current-user runs.
- `GET /runs/{run_id}` — run, plan, status, summary.
- `POST /runs/{run_id}/cancel` — cooperative cancellation.
- `GET /runs/{run_id}/events` — SSE stream with persisted/replayable event IDs.
- `GET /runs/{run_id}/report` — structured report and source references.
- `GET /runs/{run_id}/sources` — normalized sources and evidence snippets.

Suggested SSE event types: `run.status`, `plan.created`, `step.started`, `step.completed`, `source.discovered`, `approval.required`, `artifact.created`, `run.error`.

## Later approval endpoints
- `GET /approvals/{approval_id}`
- `POST /approvals/{approval_id}/approve`
- `POST /approvals/{approval_id}/reject`

## Requirements
Use consistent error codes, pagination, request/run IDs in logs, auth and ownership checks, idempotency for creation and side effects, and server-side URL-fetch restrictions. Never return secrets or full sensitive document contents in events.
