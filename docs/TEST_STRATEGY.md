# AURA Test Strategy

## Test layers
1. Unit: domain rules, schemas, citation validator, permission checks.
2. Integration: repositories, API, provider mocks, SSE replay.
3. Agent: deterministic graph tests with fake LLM/search providers.
4. E2E: create task → observe progress → open report → follow source.
5. Security: ownership isolation, SSRF, prompt injection, approval enforcement, secret redaction.

## Required cases
- Invalid objective rejected.
- Provider timeout handled visibly.
- Empty search results.
- Duplicate sources deduplicated.
- Unknown citation/source IDs rejected.
- Cancellation during a step.
- SSE reconnect replays missed events.
- Cross-user run access denied.
- Retrieved page contains prompt injection.
- Write tool without approval denied.
- Modified action after approval denied.
- URL resolves to private/metadata IP and is blocked.

## Metrics
Track source relevance, claim-to-source support, citation validity, task completion, unsupported claims, tool failure rate, median/p95 duration, and estimated cost. Keep a versioned evaluation set; do not optimize only for one aggregate score.
