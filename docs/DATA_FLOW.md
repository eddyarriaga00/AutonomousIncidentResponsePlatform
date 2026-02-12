# Data Flow

## Event envelope
I normalize every signal into a common envelope so downstream services are consistent.

```json
{
  "event_id": "uuid",
  "event_type": "log|metric|trace|anomaly|correlation|incident|mitigation",
  "timestamp": "2026-02-11T12:00:00Z",
  "service": "checkout-api",
  "env": "prod",
  "severity": "info|warn|error|critical",
  "source": "agent|simulator|model",
  "payload": {}
}
```

## Ingestion flow
1. Sources emit logs, metrics, and traces or the simulator writes raw events.
2. Ingestion normalizes everything into the event envelope.
3. Events are pushed to the bus or stored in the stream.

## Anomaly flow
1. Anomaly Detection consumes events.
2. It computes features like rate, p95, and error ratio.
3. It emits anomaly events with confidence and context.

## Correlation flow
1. Correlation Engine consumes anomaly events.
2. It builds an incident graph by time window, dependency, and fingerprint.
3. It emits incident candidates with evidence links.

## Root cause flow
1. Root Cause Classifier consumes incident candidates.
2. It ranks likely causes with confidence scores.
3. It emits a root cause summary.

## Mitigation + simulation flow
1. Mitigation Planner proposes actions mapped to root causes.
2. Simulation Engine estimates blast radius and risk.
3. Approval gates decide whether to execute.
4. Execution is logged end-to-end.

## Incident state machine
```
NEW -> INVESTIGATING -> MITIGATION_PROPOSED -> SIMULATING
   -> APPROVED -> EXECUTING -> RESOLVED
   -> REJECTED -> CLOSED
```

## Sample anomaly payload
```json
{
  "metric": "http_5xx_rate",
  "baseline": 0.01,
  "current": 0.12,
  "window": "5m",
  "confidence": 0.94,
  "features": {
    "z_score": 6.2,
    "delta": 0.11,
    "service_dependency": "payments-service"
  }
}
```
