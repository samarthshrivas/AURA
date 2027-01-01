# AURA Data Model — Initial Proposal

Use UUIDs and UTC timestamps. Schema changes require migrations.

- `users`: id, email, created_at.
- `workspaces`: id, owner_user_id, name, created_at.
- `research_runs`: id, workspace_id, created_by_user_id, objective, status, depth, output_format, constraints_json, plan_json, error_code, created_at, started_at, finished_at.
- `run_events`: id/sequence, run_id, event_type, redacted payload_json, created_at.
- `research_steps`: id, run_id, step_key, title, status, input_summary, output_summary, started_at, finished_at.
- `sources`: id, run_id, url, canonical_url, title, domain, retrieved_at, published_at, content_hash, metadata_json.
- `evidence`: id, source_id, snippet, location_hint, claim relation.
- `artifacts`: id, run_id, artifact_type, storage_key or content, mime_type, created_at.
- `approvals` (later): id, run_id, user_id, action_type, target, arguments_hash, status, expires_at, decided_at.

Scope every query to authorized workspace/user. Store minimum evidence needed; avoid retaining full pages without a product/retention reason. Add pgvector only when document retrieval is implemented.
