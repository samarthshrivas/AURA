# OpenCode Kickoff — AURA

Read `AGENTS.md` and all tracking files before editing.

## First assignment: AURA-001 only
1. Inspect current directory, Git status, recent commits, and runtime versions. Preserve existing work.
2. Read README, AGENTS, PROJECT_STATUS, ROADMAP, TASKS, DECISIONS, GIT_WORKFLOW.
3. Report environment compatibility and any assumptions.
4. If Git is initialized, create `feat/AURA-001-repository-foundation` only after checking branch/status. Do not rewrite history.
5. Scaffold a minimal Next.js App Router + TypeScript frontend in `frontend/`.
6. Scaffold a minimal FastAPI backend in `backend/` with a JSON health endpoint.
7. Add a safe `.gitignore` and local run instructions.
8. Do not implement agent logic, database schema, auth, search, or product UI yet.
9. Do not add secrets or unnecessary dependencies.

## Acceptance
- Both apps have clear local run instructions.
- Frontend starts; backend starts and health endpoint returns JSON.
- Existing files preserved.
- Env files, virtualenvs, node_modules, caches, build outputs and local DB files ignored.
- Update TASKS and PROJECT_STATUS with actual outcomes.
- Run available checks; report exact failures rather than claiming success.

Stop after AURA-001. Summarize changed files, commands/results, blockers, and recommend AURA-002. Do not commit or push without permission.

For later sessions, continue one task at a time under `AGENTS.md`.
