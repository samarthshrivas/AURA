# AURA Demo Script

Prerequisites: Python 3.11+, Node 22+, Playwright Chromium (`npx playwright install chromium`).
Optional: set `LLM_PROVIDER=nvidia`, `NVIDIA_MODEL`, and `NVIDIA_API_KEY` in `backend/.env`
for live NVIDIA responses; otherwise deterministic mock providers are used.

## 1. Start the backend
```bash
cd backend
python -m pip install -r requirements-dev.txt
python -m app.repositories.migrate
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
Verify:
```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/v1/health/ready
curl http://127.0.0.1:8000/api/v1/version
```

## 2. Start the frontend
```bash
cd frontend
npm ci
npm run dev
```
Open `http://127.0.0.1:3000`.

## 3. Create a research run via the UI
1. Click **New task** (or **New research task** on the dashboard).
2. Enter an objective, e.g. `Compare open-source LLMs under 10B parameters`.
3. Adjust budgets if desired and click **Create research run**.
4. Click **View runs**, then open the new run to inspect its status, plan, and budgets.
5. Cancel an active run with **Cancel** (idempotent).

## 4. Inspect the API and SSE replay
```bash
# Create a run
curl -X POST http://127.0.0.1:8000/api/v1/runs \
  -H "Content-Type: application/json" \
  -d '{"objective":"Compare open-source LLMs under 10B parameters"}'

# List runs and get detail
curl http://127.0.0.1:8000/api/v1/runs
curl http://127.0.0.1:8000/api/v1/runs/<run_id>

# Replay SSE events after sequence 0 (or pass Last-Event-ID header)
curl -N "http://127.0.0.1:8000/api/v1/runs/<run_id>/events?after=0"
```

## 5. Document knowledge flow
```bash
# Upload a document
curl -F "file=@notes.md" http://127.0.0.1:8000/api/v1/documents

# Ask a grounded question (returns file/page/section citations)
curl -X POST http://127.0.0.1:8000/api/v1/documents/qa \
  -H "Content-Type: application/json" \
  -d '{"question":"Summarize the key findings"}'
```

## 6. Run the checks
```bash
cd backend && python -m ruff check . && python -m mypy app && python -m pytest -q
cd ../frontend && npm run lint && npm run typecheck && npm run build && npm run test:e2e
cd ../backend && python -m app.services.evaluation
```
