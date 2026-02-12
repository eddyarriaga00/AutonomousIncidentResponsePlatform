# Architecture

## Goal
I designed this as a full incident response platform, not a single model. Every service is modular and observable so the system can scale from a local demo to production.

## System map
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

## Core components
- Ingestion layer for normalization and routing
- Event bus abstraction for streaming and replay
- Anomaly detection for spikes, shifts, and error bursts
- Correlation engine for deduplication and incident graphs
- Root cause classifier for ranked candidates
- Mitigation planner + simulation engine
- API layer for read/write + audit
- Dashboard for real-time control

## Data stores
- Event store for audit and replay
- Metadata store for services, topology, and runbooks
- Feature store for model training and inference

## Key design decisions
- Streaming-first so detection happens in near real time
- Explainable outputs for every model decision
- Audit trail as a first-class system output
- Safety gates over full autopilot

## Tradeoffs I accepted
- JSONL storage for clarity and iteration speed
- Simple baseline models to keep behavior inspectable
- Explicit approval steps to prioritize safety

## Deployment paths
- Local: simulated stream + lightweight services
- Staging: containerized services + shared storage
- Production: scaled services + dedicated bus + full observability
