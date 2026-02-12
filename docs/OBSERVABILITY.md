# Observability

## What I observe
- Service health for every platform component
- Model performance drift and accuracy
- Event flow latency and backlog
- Incident throughput and MTTR
- Action outcomes including rollbacks

## Core metrics
- `event_ingest_rate`
- `event_bus_lag`
- `anomaly_detection_latency`
- `correlation_build_time`
- `root_cause_confidence_avg`
- `mitigation_simulation_time`
- `incident_resolution_time`

## Logs
- Structured JSON logs with `incident_id`
- Decision traces with model features and confidence
- State transition logs for audit

## Tracing
- End-to-end trace from ingestion to mitigation
- Span tags: `incident_id`, `service`, `model_version`

## Dashboards
- Real-time incident view
- Model health and drift trends
- Simulation outcomes vs execution outcomes

## Alerts
- Ingestion outage or pipeline backlog
- Model confidence drop or drift
- Simulation failure rate above threshold
