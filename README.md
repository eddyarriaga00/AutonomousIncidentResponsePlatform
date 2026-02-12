# Autonomous Incident Response Platform

Not just a model. A system.

I built a full-stack incident response platform that ingests telemetry, detects anomalies, correlates failures, proposes mitigations, and simulates impact before execution. It’s built like SRE tooling, not a demo script.

## What I built
- Streaming-first ingestion and normalization
- Anomaly detection with confidence scoring
- Correlation engine that builds incident evidence graphs
- Root cause ranking with explainable outputs
- Mitigation proposals + impact simulation
- API layer + dashboard
- Audit trail for every decision

## Why this is elite
- Distributed systems thinking end-to-end
- ML integration across services
- Observability and feedback loops baked in
- Automation with strong guardrails

## System map (at a glance)
```
Telemetry Sources
  | logs / metrics / traces
  v
Ingestion -> Event Bus -> Anomaly Detection
                        -> Correlation Engine
                        -> Root Cause Classifier
                                |
                                v
                           Incident API
                                |
                                v
                           Dashboard

Mitigation Planner -> Simulation Engine -> Approval + Execution
```

## Live portfolio page
The static portfolio site is at `index.html`. This is the page I use for GitHub Pages.

<details>
<summary>Quick start (local)</summary>

```
./scripts/setup_env.sh
./.venv/bin/python scripts/simulate_stream.py
./.venv/bin/python scripts/run_pipeline.py
./.venv/bin/uvicorn services.api.app:app --reload --port 8080
./.venv/bin/streamlit run dashboard/app.py
```
</details>

<details>
<summary>Docker (full stack)</summary>

```
docker compose up --build
```
</details>

<details>
<summary>Makefile shortcuts</summary>

```
make setup
make simulate
make pipeline
make api
make dashboard
make run
make test
```
</details>

<details>
<summary>API security + rate limits</summary>

Set `API_KEY` to require `X-API-Key` on all endpoints except `/health`.

Set `RATE_LIMIT_PER_MIN` to control per-client rate limiting.
</details>

<details>
<summary>SQLite persistence (optional)</summary>

By default I write JSONL files in `data/`. To use SQLite:
```
USE_SQLITE=1 DB_PATH=data/platform.db ./.venv/bin/python scripts/run_pipeline.py
```
</details>

<details>
<summary>Repo structure</summary>

```
autonomous-incident-response-platform/
  index.html
  README.md
  docs/
    ARCHITECTURE.md
    DATA_FLOW.md
    API_SPEC.md
    OBSERVABILITY.md
    SAFETY_GUARDS.md
    ROADMAP.md
  core/
  services/
    ingestion/
    anomaly-detection/
    correlation-engine/
    root-cause-classifier/
    mitigation-planner/
    api/
  dashboard/
  infra/
  scripts/
  data/
  tests/
```
</details>

## Status
This repo is a complete MVP with a real pipeline, API, dashboard, docs, tests, and Docker support. It’s designed to scale into a production-ready system.
