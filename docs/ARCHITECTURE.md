# AURA System Architecture

```mermaid
flowchart TD
 U[User] --> FE[Next.js Frontend]
 FE --> API[FastAPI API]
 FE <-->|SSE events| API
 API --> DB[(PostgreSQL)]
 API --> RUN[Run Service]
 RUN --> GRAPH[LangGraph]
 GRAPH --> PLAN[Planner]
 GRAPH --> RES[Research]
 GRAPH --> VERIFY[Evidence Verifier]
 GRAPH --> REPORT[Report Synthesizer]
 RES --> TOOLS[Allowlisted Tool Registry]
 TOOLS --> SEARCH[Search Adapter]
 TOOLS --> PAGE[Safe Page Reader]
 TOOLS --> MCP[Configured MCP Servers]
 GRAPH --> LLM[LLM Provider Adapter]
 GRAPH --> DB
```

## Backend structure
```text
backend/app/
  main.py
  api/v1/
  core/                 # settings, logging, security
  domain/               # entities, enums, rules
  schemas/              # API and structured output models
  services/             # application use cases
  agents/               # graph, state, nodes, prompts
  tools/                # registry, search, web, MCP
  providers/            # LLM and search adapters
  repositories/
  workers/
  tests/
```

## Frontend structure
```text
frontend/src/
  app/
  components/layout/
  components/runs/
  components/research/
  features/dashboard/
  features/run-detail/
  features/task-create/
  lib/api/
  lib/schemas/
  types/
```

## Bounded research graph
```mermaid
flowchart TD
 A[Validate objective and budgets] --> B[Create plan]
 B --> C[Search and collect sources]
 C --> D[Extract evidence]
 D --> E{Enough evidence?}
 E -- No, budget remains --> B
 E -- Yes --> F[Draft report]
 F --> G[Verify claims and citations]
 G --> H{Valid?}
 H -- No --> C
 H -- Yes --> I[Persist artifact and complete]
```

Every loop consumes a step budget and has a stop condition. Persist run state independently of the browser. SSE is a view of persisted events; use event IDs for reconnect replay. Introduce Redis and a worker only when long-running tasks/concurrency justify it.

Use a clean research-workspace UI: visible plan, timeline, evidence/source panel, report viewer, clear run controls, responsive layout, accessible contrast.

## Implemented components (as of M6)
- **Backend (`backend/app/`)**: FastAPI app with versioned `/api/v1` routers (health, runs, events, reports, approvals, documents, document Q&A); typed Pydantic schemas; actor-scoped SQLite repositories with versioned migrations; `AgentRunner` interface backed by `LangGraphAgentRunner` (validate → planner → researcher → synthesizer → verifier); allowlisted `ToolRegistry`, `SearchAdapter`, `SafePageReader`, and configured `MCPClientAdapter`; LLM/search provider adapters with deterministic mocks and an NVIDIA NIM adapter; approval enforcement, retries/idempotency, prompt-injection defenses, structured JSON logs with trace IDs, rate limits, and retention cleanup.
- **Frontend (`frontend/src/`)**: Next.js App Router shell with responsive navigation, validated task creation form, run list/detail pages, SSE-ready API client, and report/sources panel with navigable citations.
- **Storage**: On-demand SQLite (`sqlite:///./data/aura.db`) with FTS5 for document retrieval (ADR-007, ADR-008); optional PostgreSQL service defined in `docker-compose.yml` but not started by default.
- **Docs**: `docs/DEPLOYMENT.md`, `docs/THREAT_MODEL.md`, `docs/DEMO.md`.
