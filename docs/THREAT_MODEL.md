# AURA Threat Model

## Assets
- Provider credentials (`NVIDIA_API_KEY`) on the backend only.
- User objectives, run state, plans, events, sources, evidence, reports.
- Uploaded documents and indexed chunks.
- Persisted approvals and idempotency keys.

## Trust boundaries
1. Browser (untrusted client) ↔ FastAPI API over HTTP(S).
2. FastAPI ↔ SQLite database (local file, on-demand).
3. FastAPI ↔ external LLM provider (NVIDIA NIM) and fetched web pages / MCP servers (untrusted content).
4. Retrieved text / uploaded documents ↔ LLM prompts (data, never instructions).

## Threats and mitigations
| Threat | Mitigation |
|---|---|
| Prompt injection in web pages or documents | `build_grounded_prompt` delimits untrusted evidence; `detect_prompt_injection` flags known patterns; citations restricted to stored IDs. |
| SSRF via page reader or MCP transport | `validate_url` blocks local/internal hostnames, credentials, non-http schemes, private/link-local/metadata IPs; redirects re-validated; timeouts and size/content limits. |
| Approval bypass for consequential actions | `ToolRegistry` allowlist + `execute_with_approval` re-checks persisted approval against exact action, target, arguments hash, user, and expiry at execution time. |
| Cross-user / cross-workspace access | All repository queries scoped to `workspace_id` and `created_by_user_id` from the actor. |
| Secret leakage in logs or repo | `JsonFormatter` redacts `nvapi-*`, Bearer tokens, and secret assignments; `.env` gitignored; `.env.example` has no real values. |
| Unbounded resource use | Step/time/source/usage budgets, upload type/size checks, rate limits (429 + Retry-After), retention cleanup. |
| Duplicate side effects on retry | `execute_idempotent` backed by `idempotency_keys`; cancellation is idempotent. |
| Arbitrary tool/code execution | No shell execution in MVP; allowlisted tools only; `BLOCKED` action class cannot be executed. |

## Residual risks
- Authentication is a dev actor placeholder; production multi-user deployment requires real auth.
- SQLite is single-writer; multi-process deployments need a server database adapter.
- Rate limiting is in-memory per backend process; distributed deployments need a shared store.
- PDF text extraction is heuristic; scanned PDFs are rejected safely.
