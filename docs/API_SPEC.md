# API Spec

Base path: `/api/v1`

## Auth + rate limits
If `API_KEY` is set, all endpoints except `/health` require `X-API-Key`.

Rate limit defaults to 120 requests/minute per client and can be set with `RATE_LIMIT_PER_MIN`.

## Error format
```json
{
  "error": {
    "code": 404,
    "message": "incident not found"
  }
}
```

## Health
### `GET /health`
Simple health check (no auth).

### `GET /stats`
Counts for incidents, anomalies, root causes, mitigations, and audit entries.

## Incidents
### `GET /incidents`
Query incidents with pagination.

Query params:
`state`, `status`, `service`, `sort`, `desc`, `limit`, `offset`

Response:
```json
{
  "items": [],
  "total": 0,
  "limit": 100,
  "offset": 0
}
```

### `GET /incidents/{id}`
Return full incident with evidence.

### `POST /incidents/{id}/state`
Transition an incident state.

Request body:
```json
{
  "state": "INVESTIGATING"
}
```

## Anomalies
### `GET /anomalies`
Filter anomalies with pagination.

Query params:
`service`, `min_confidence`, `sort`, `desc`, `limit`, `offset`

Response:
```json
{
  "items": [],
  "total": 0,
  "limit": 100,
  "offset": 0
}
```

### `GET /anomalies/{id}`
Return anomaly details.

## Correlations
### `GET /correlations`
Return incident candidate groups (paginated wrapper).

### `GET /correlations/{id}`
Return correlation graph + evidence list.

## Root cause
### `GET /root-cause/{incident_id}`
Return ranked root cause candidates.

Response:
```json
{
  "incident_id": "uuid",
  "candidates": [
    {"label": "db-connection-pool-exhaustion", "confidence": 0.82},
    {"label": "service-mesh-timeout", "confidence": 0.11}
  ]
}
```

## Mitigation
### `GET /mitigations/{incident_id}`
Return suggested actions with risk scores.

### `POST /mitigations/{incident_id}/simulate`
Run a simulation for a proposed action.

Request body:
```json
{
  "action_id": "restart-service",
  "parameters": {"service": "checkout-api"}
}
```

Response:
```json
{
  "action_id": "restart-service",
  "impact": "low",
  "estimated_blast_radius": ["checkout-api"],
  "risk_score": 0.17
}
```

### `POST /mitigations/{incident_id}/execute`
Execute an approved action.

## Audit
### `GET /audit/{incident_id}`
Return chronological log of model decisions and human approvals.
