# AURA Task Tracker
Keep task IDs stable. Add tasks rather than silently changing scope.
States: `Backlog` · `Ready` · `In Progress` · `Blocked` · `In Review` · `Done`

## M0 — Foundation
| ID | Task | Priority | Status | Acceptance |
|---|---|---:|---|---|
| AURA-001 | Inspect environment and scaffold monorepo | P0 | Done | Preserve existing files; create base frontend/backend |
| AURA-002 | Docker Compose and PostgreSQL | P0 | Done | DB starts with health check; env-based config (SQLite on-demand default; optional Postgres compose) |
| AURA-003 | Env validation and `.env.example` | P0 | Backlog | Clear missing-config errors; no secrets committed |
| AURA-004 | Lint, format, type-check, tests | P1 | Backlog | Documented commands pass |
| AURA-005 | CI workflow | P1 | Backlog | CI runs frontend/backend checks |

## M1 — App and API
| ID | Task | Priority | Status | Acceptance |
|---|---|---:|---|---|
| AURA-010 | Data model and migrations | P0 | Backlog | Runs, events, steps, sources, artifacts, approvals |
| AURA-011 | Health/version endpoints | P0 | Backlog | Documented and tested |
| AURA-012 | Frontend shell/navigation | P1 | Backlog | Responsive dashboard shell |
| AURA-013 | Research task creation form | P0 | Backlog | Validated form calls API |
| AURA-014 | Run list/detail pages | P0 | Backlog | Loading, empty, error, success states |
| AURA-015 | Run create/list/get/cancel API | P0 | Backlog | Contract and integration tests |
| AURA-016 | Persisted SSE event stream | P1 | Backlog | Reconnect replays missed events |

## M2 — Research workflow
| ID | Task | Priority | Status | Acceptance |
|---|---|---:|---|---|
| AURA-020 | LLM/search provider interfaces and mocks | P0 | Backlog | Typed contracts and deterministic mocks |
| AURA-021 | Bounded plan generation | P0 | Backlog | Schema-valid plan and limits |
| AURA-022 | Search adapter | P0 | Backlog | Normalized, persisted results |
| AURA-023 | Safe page reader | P1 | Backlog | SSRF controls, timeouts, size/content checks |
| AURA-024 | Source/evidence storage | P0 | Backlog | Metadata and evidence persisted |
| AURA-025 | Citation-backed report generation | P0 | Backlog | Report references stored source IDs |
| AURA-026 | Report and sources UI | P0 | Backlog | Navigable source references |
| AURA-027 | Citation integrity validator | P0 | Backlog | Unknown source IDs rejected |

## M3 — Orchestration
| ID | Task | Priority | Status | Acceptance |
|---|---|---:|---|---|
| AURA-030 | LangGraph workflow and typed state | P0 | Backlog | Bounded, testable graph |
| AURA-031 | Allowlisted tool registry | P0 | Backlog | Schemas, permissions, timeouts, audit |
| AURA-032 | Planner/researcher/synthesizer/verifier nodes | P1 | Backlog | Defined node contracts |
| AURA-033 | Checkpoint and resume | P1 | Backlog | Interrupted run resumes correctly |
| AURA-034 | Run budgets and stop conditions | P0 | Backlog | Step/time/usage limits enforced |
| AURA-035 | Configured MCP client adapter | P2 | Backlog | Only trusted configured servers/tools |

## M4 — Safety and reliability
| ID | Task | Priority | Status | Acceptance |
|---|---|---:|---|---|
| AURA-040 | Human approval workflow | P0 | Backlog | Approval persisted and checked server-side |
| AURA-041 | Retry/idempotency | P0 | Backlog | Transient retries; no duplicate side effects |
| AURA-042 | Prompt-injection defenses/tests | P0 | Backlog | Retrieved content stays untrusted |
| AURA-043 | Structured logs and trace IDs | P1 | Backlog | Correlated run/step events |
| AURA-044 | Evaluation dataset/runner | P1 | Backlog | Reproducible quality and citation metrics |

## M5 — File knowledge
| ID | Task | Priority | Status | Acceptance |
|---|---|---:|---|---|
| AURA-050 | Secure file upload | P1 | Backlog | Type/size checks and ownership |
| AURA-051 | PDF/DOCX/TXT/Markdown parsing | P1 | Backlog | Errors handled safely |
| AURA-052 | Chunking and pgvector retrieval | P1 | Backlog | Chunks retain source/page metadata |
| AURA-053 | Document-grounded Q&A | P1 | Backlog | Answers cite file locations |

## M6 — Release
| ID | Task | Priority | Status | Acceptance |
|---|---|---:|---|---|
| AURA-060 | Browser end-to-end tests | P0 | Backlog | Task-to-report flow tested |
| AURA-061 | Production build/deployment guide | P1 | Backlog | Clean deployment documented |
| AURA-062 | Rate limits, quotas, retention | P0 | Backlog | Server-side enforcement |
| AURA-063 | Architecture docs and demo | P1 | Backlog | Diagram, threat model, demo script |

## Session log
Record date, task ID, changes, actual tests, blockers, and next task in `PROJECT_STATUS.md`.
