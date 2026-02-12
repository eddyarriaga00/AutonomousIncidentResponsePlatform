"""Incident API (FastAPI)."""

from __future__ import annotations

import os
import time
from collections import deque
from typing import Deque, Dict, List, Optional

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from core import config
from core.models import AuditEntry, Event, Incident, MitigationProposal, RootCause, SimulationResult
from core.pipeline import propose_mitigations, simulate_action
from core.storage import append_jsonl, read_jsonl, write_bulk
from core.utils import now_iso


tags_metadata = [
    {"name": "Health", "description": "Service health and stats."},
    {"name": "Incidents", "description": "Incident lifecycle and state transitions."},
    {"name": "Anomalies", "description": "Anomaly detection outputs."},
    {"name": "Correlations", "description": "Incident correlation and evidence."},
    {"name": "Root Cause", "description": "Root cause classification outputs."},
    {"name": "Mitigations", "description": "Mitigation proposals, simulation, and execution."},
    {"name": "Audit", "description": "Audit trail of decisions and actions."},
]

app = FastAPI(
    title="Autonomous Incident Response Platform",
    version="0.3.0",
    openapi_tags=tags_metadata,
)

origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_STATES = {
    "NEW",
    "INVESTIGATING",
    "MITIGATION_PROPOSED",
    "SIMULATING",
    "APPROVED",
    "EXECUTING",
    "RESOLVED",
    "REJECTED",
    "CLOSED",
}

API_KEY = os.getenv("API_KEY")
RATE_LIMIT_PER_MIN = int(os.getenv("RATE_LIMIT_PER_MIN", "120"))
RATE_WINDOW_SEC = 60
_REQUEST_LOG: Dict[str, Deque[float]] = {}


def _rate_limit_key(request: Request, api_key: Optional[str]) -> str:
    host = request.client.host if request.client else "unknown"
    return f"{host}:{api_key or 'anon'}"


def _enforce_rate_limit(request: Request, api_key: Optional[str]) -> None:
    if RATE_LIMIT_PER_MIN <= 0:
        return
    key = _rate_limit_key(request, api_key)
    now = time.time()
    dq = _REQUEST_LOG.setdefault(key, deque())
    while dq and now - dq[0] > RATE_WINDOW_SEC:
        dq.popleft()
    if len(dq) >= RATE_LIMIT_PER_MIN:
        raise HTTPException(status_code=429, detail="rate limit exceeded")
    dq.append(now)


def require_api_key(
    request: Request,
    x_api_key: Optional[str] = Header(None),
) -> None:
    _enforce_rate_limit(request, x_api_key)
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="invalid api key")


def _paginate(items: List[dict], offset: int, limit: int) -> List[dict]:
    if offset < 0:
        offset = 0
    if limit <= 0:
        return []
    return items[offset : offset + limit]


def _sort(items: List[dict], field: str, desc: bool = True) -> List[dict]:
    return sorted(items, key=lambda x: x.get(field, ""), reverse=desc)


class StateTransition(BaseModel):
    state: str


class SimulationRequest(BaseModel):
    action_id: str
    parameters: dict


class PaginatedIncidents(BaseModel):
    items: List[Incident]
    total: int
    limit: int
    offset: int


class PaginatedEvents(BaseModel):
    items: List[Event]
    total: int
    limit: int
    offset: int


class StatsResponse(BaseModel):
    incidents: int
    anomalies: int
    root_causes: int
    mitigations: int
    audit: int


@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.status_code, "message": exc.detail}},
    )


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": 422,
                "message": "validation error",
                "detail": exc.errors(),
            }
        },
    )


router = APIRouter(dependencies=[Depends(require_api_key)])


@app.get("/api/v1/health", tags=["Health"])
def health():
    return {"status": "ok"}


@router.get("/api/v1/stats", response_model=StatsResponse, tags=["Health"])
def stats():
    return {
        "incidents": len(read_jsonl(config.INCIDENT_FILE)),
        "anomalies": len(read_jsonl(config.ANOMALY_FILE)),
        "root_causes": len(read_jsonl(config.ROOT_CAUSE_FILE)),
        "mitigations": len(read_jsonl(config.MITIGATIONS_FILE)),
        "audit": len(read_jsonl(config.AUDIT_FILE)),
    }


@router.get("/api/v1/incidents", response_model=PaginatedIncidents, tags=["Incidents"])
def list_incidents(
    state: Optional[str] = None,
    status: Optional[str] = None,
    service: Optional[str] = None,
    sort: str = "timestamp",
    desc: bool = True,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    incidents = read_jsonl(config.INCIDENT_FILE)
    if state:
        incidents = [i for i in incidents if i.get("state") == state]
    if status:
        incidents = [i for i in incidents if i.get("state") == status]
    if service:
        incidents = [i for i in incidents if i.get("service") == service]
    incidents = _sort(incidents, sort, desc=desc)
    total = len(incidents)
    return {
        "items": _paginate(incidents, offset, limit),
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/api/v1/incidents/{incident_id}", response_model=Incident, tags=["Incidents"])
def get_incident(incident_id: str):
    incidents = read_jsonl(config.INCIDENT_FILE)
    for i in incidents:
        if i.get("event_id") == incident_id:
            return i
    raise HTTPException(status_code=404, detail="incident not found")


@router.post("/api/v1/incidents/{incident_id}/state", tags=["Incidents"])
def set_incident_state(incident_id: str, body: StateTransition):
    if body.state not in ALLOWED_STATES:
        raise HTTPException(status_code=400, detail="invalid state")
    incidents = read_jsonl(config.INCIDENT_FILE)
    updated = False
    for i in incidents:
        if i.get("event_id") == incident_id:
            i["state"] = body.state
            updated = True
            break
    if not updated:
        raise HTTPException(status_code=404, detail="incident not found")

    write_bulk(config.INCIDENT_FILE, incidents)
    audit = AuditEntry(
        incident_id=incident_id,
        actor="api",
        action="state_transition",
        timestamp=now_iso(),
        detail={"state": body.state},
    )
    append_jsonl(config.AUDIT_FILE, audit.model_dump())
    return {"ok": True, "state": body.state}


@router.get("/api/v1/anomalies", response_model=PaginatedEvents, tags=["Anomalies"])
def list_anomalies(
    service: Optional[str] = None,
    min_confidence: Optional[float] = None,
    sort: str = "timestamp",
    desc: bool = True,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    anomalies = read_jsonl(config.ANOMALY_FILE)
    if service:
        anomalies = [a for a in anomalies if a.get("service") == service]
    if min_confidence is not None:
        anomalies = [a for a in anomalies if a.get("payload", {}).get("confidence", 0) >= min_confidence]
    anomalies = _sort(anomalies, sort, desc=desc)
    total = len(anomalies)
    return {
        "items": _paginate(anomalies, offset, limit),
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/api/v1/anomalies/{anomaly_id}", response_model=Event, tags=["Anomalies"])
def get_anomaly(anomaly_id: str):
    anomalies = read_jsonl(config.ANOMALY_FILE)
    for a in anomalies:
        if a.get("event_id") == anomaly_id:
            return a
    raise HTTPException(status_code=404, detail="anomaly not found")


@router.get("/api/v1/correlations", response_model=PaginatedIncidents, tags=["Correlations"])
def list_correlations():
    incidents = read_jsonl(config.INCIDENT_FILE)
    incidents = _sort(incidents, "timestamp", desc=True)
    return {
        "items": incidents,
        "total": len(incidents),
        "limit": len(incidents),
        "offset": 0,
    }


@router.get("/api/v1/correlations/{incident_id}", tags=["Correlations"])
def get_correlation(incident_id: str):
    incidents = read_jsonl(config.INCIDENT_FILE)
    for i in incidents:
        if i.get("event_id") == incident_id:
            return i.get("payload", {})
    raise HTTPException(status_code=404, detail="correlation not found")


@router.get("/api/v1/root-cause/{incident_id}", response_model=RootCause, tags=["Root Cause"])
def get_root_cause(incident_id: str):
    root_causes = read_jsonl(config.ROOT_CAUSE_FILE)
    for rc in root_causes:
        if rc.get("incident_id") == incident_id:
            return rc
    raise HTTPException(status_code=404, detail="root cause not found")


@router.get("/api/v1/mitigations/{incident_id}", response_model=List[MitigationProposal], tags=["Mitigations"])
def get_mitigations(incident_id: str) -> List[MitigationProposal]:
    mitigations = read_jsonl(config.MITIGATIONS_FILE)
    filtered = [m for m in mitigations if m.get("incident_id") == incident_id]
    if not filtered:
        filtered = [p.model_dump() for p in propose_mitigations(incident_id)]
    return filtered


@router.post(
    "/api/v1/mitigations/{incident_id}/simulate",
    response_model=SimulationResult,
    tags=["Mitigations"],
)
def simulate_mitigation(incident_id: str, body: SimulationRequest) -> SimulationResult:
    if not body.action_id:
        raise HTTPException(status_code=400, detail="action_id required")
    result = simulate_action(body.action_id, body.parameters)
    audit = AuditEntry(
        incident_id=incident_id,
        actor="api",
        action="simulate",
        timestamp=now_iso(),
        detail={"action_id": body.action_id, **result},
    )
    append_jsonl(config.AUDIT_FILE, audit.model_dump())
    return SimulationResult(action_id=body.action_id, **result)


@router.post("/api/v1/mitigations/{incident_id}/execute", tags=["Mitigations"])
def execute_mitigation(incident_id: str, body: SimulationRequest):
    if not body.action_id:
        raise HTTPException(status_code=400, detail="action_id required")
    audit = AuditEntry(
        incident_id=incident_id,
        actor="api",
        action="execute",
        timestamp=now_iso(),
        detail={"action_id": body.action_id, "parameters": body.parameters},
    )
    append_jsonl(config.AUDIT_FILE, audit.model_dump())
    return {"ok": True, "action_id": body.action_id}


@router.get("/api/v1/audit/{incident_id}", response_model=List[AuditEntry], tags=["Audit"])
def get_audit(incident_id: str):
    audit = read_jsonl(config.AUDIT_FILE)
    return [a for a in audit if a.get("incident_id") == incident_id]


app.include_router(router)
