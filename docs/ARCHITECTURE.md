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
