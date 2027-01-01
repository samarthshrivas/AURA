# AURA Git Workflow

## Branches
- `main`: releasable.
- `feat/AURA-###-short-description`
- `fix/AURA-###-short-description`
- `docs/short-description`
- `chore/short-description`

## Conventional commits
```text
feat(frontend): add research task form [AURA-013]
fix(agent): enforce graph step limit [AURA-034]
test(api): cover run cancellation [AURA-015]
docs: update local setup
chore: configure lint and formatting
```

## Rules
1. Do not work directly on `main` unless asked.
2. Never force-push.
3. Never commit `.env`, keys, tokens, user data, or local DB files.
4. Keep commits focused and commit lockfiles.
5. Run checks and inspect `git diff --check` before commit.
6. Do not commit or push automatically; ask first unless explicitly authorized.
7. Use migrations; do not drop/recreate databases silently.
8. Update tracking files in the same branch.

## Pull request checklist
- [ ] Task and acceptance criteria are clear.
- [ ] Tests/checks pass.
- [ ] No secrets or private data.
- [ ] API/docs updated.
- [ ] `TASKS.md` and `PROJECT_STATUS.md` updated.
- [ ] Risks and migrations documented.
