# Incident API

## Purpose
I expose a unified surface for incidents, anomalies, root cause, mitigations, and audit logs.

## Stack
- FastAPI
- JSONL or SQLite persistence

## Run
```
./.venv/bin/uvicorn services.api.app:app --reload --port 8080
```

## Security
If `API_KEY` is set, pass `X-API-Key` with your requests.
