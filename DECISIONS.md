# AURA Architecture Decisions

## ADR-001 — Full-stack monorepo (Accepted)
Keep frontend and backend in one Git repository for coherent development and portfolio presentation. Keep them independently testable/deployable.

## ADR-002 — Backend owns agent execution (Accepted)
All orchestration, credentials, and tool execution live in FastAPI backend. Frontend only displays progress and sends user commands.

## ADR-003 — LangGraph behind an interface (Accepted)
Use LangGraph behind `AgentRunner` so domain code and tests are not tightly coupled to the framework.

## ADR-004 — SSE before WebSockets (Accepted)
Use SSE for one-way run progress. Persist events and support reconnect/replay; use HTTP for commands.

## ADR-005 — Read-only research first (Accepted)
MVP tools are read-only. Any future external side effect requires explicit persisted human approval.

## ADR-006 — Provider adapters and mock mode (Accepted)
LLM and search providers are interfaces with mock implementations. No provider-specific code in domain logic or frontend.

## To decide later
- Initial LLM provider/model.
- Search provider and API terms/limits.
- Authentication approach.
- Hosting and file storage.
