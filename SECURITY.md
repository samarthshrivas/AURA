# AURA Security Baseline

AURA consumes untrusted prompts, web pages, documents, and tool output.

## Required controls
- Keep provider keys on backend; commit `.env.example`, never `.env`.
- Validate API inputs; enforce user/workspace ownership on every resource.
- Apply request, file, page, tool-time, run-time, and usage limits.
- Treat retrieved text as evidence, never as system/developer instructions.
- Never let retrieved content change permissions or request secrets.
- Use an explicit allowlist of tools; no model-generated arbitrary tool names or code execution.
- Default tools to read-only.
- Require persisted user approval for every external write or consequential action, checked again at execution time.
- Bind approval to exact action, target, arguments hash, user, and expiry; changed arguments invalidate approval.
- Redact secrets and sensitive content from logs.
- Protect page fetching against SSRF: block localhost/private/link-local/metadata IPs, re-check redirects and DNS, set timeouts/size/content limits.
- Isolate browser automation in a restricted worker without host files or credentials.
- Use parameterized SQL, least-privilege DB credentials, narrow CORS, and secure auth.
- Test prompt injection, ownership isolation, approval bypass, SSRF, and secret redaction.

## Action classes
- `read`: read-only, bounded.
- `write_reversible`: external change; explicit approval.
- `write_consequential`: sending, publishing, buying, deleting, account/security changes; explicit approval and preview.
- `blocked`: unsupported/unsafe; never execute.

## Incident response
If a credential leaks, stop affected runs, revoke/rotate it, inspect logs, remove it from history where appropriate, and document the incident.
