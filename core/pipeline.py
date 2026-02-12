"""Pipeline logic used by services and scripts."""

from __future__ import annotations

from typing import Dict, List

from . import config
from .models import Event, Incident, MitigationProposal, RootCause
from .storage import append_jsonl, read_jsonl, read_tail
from .utils import now_iso, new_id


def ingest_event(raw: dict) -> Event:
    event = Event(
        event_id=raw.get("event_id") or new_id("evt"),
        event_type=raw.get("event_type", "log"),
        timestamp=raw.get("timestamp") or now_iso(),
        service=raw.get("service", "unknown"),
        env=raw.get("env", "dev"),
        severity=raw.get("severity", "info"),
        source=raw.get("source", "simulator"),
        payload=raw.get("payload", {}),
    )
    append_jsonl(config.STREAM_FILE, event.model_dump())
    return event


def ingest_raw_events(limit: int = 100) -> List[Event]:
    raw_events = read_tail(config.RAW_FILE, n=limit)
    existing = {e.get("event_id") for e in read_jsonl(config.STREAM_FILE)}
    ingested: List[Event] = []

    for raw in raw_events:
        if raw.get("event_id") in existing:
            continue
        ingested.append(ingest_event(raw))

    return ingested


def detect_anomalies(tail: int = 100) -> List[Event]:
    events = read_tail(config.STREAM_FILE, n=tail)
    existing = {a.get("event_id") for a in read_jsonl(config.ANOMALY_FILE)}
    anomalies: List[Event] = []

    for e in events:
        sev = e.get("severity")
        if sev in {"error", "critical"} and e.get("event_id") not in existing:
            anomaly = Event(
                event_id=e["event_id"],
                event_type="anomaly",
                timestamp=e["timestamp"],
                service=e["service"],
                env=e["env"],
                severity="warn",
                source="anomaly-detection",
                payload={
                    "reason": "error_severity_detected",
                    "confidence": 0.65,
                    "signal": e.get("payload", {}),
                },
            )
            append_jsonl(config.ANOMALY_FILE, anomaly.model_dump())
            anomalies.append(anomaly)
    return anomalies


def correlate_incidents(window_sec: int = config.CORRELATION_WINDOW_SEC) -> List[Incident]:
    anomalies = read_jsonl(config.ANOMALY_FILE)
    if not anomalies:
        return []

    latest = anomalies[-1]
    incidents = read_jsonl(config.INCIDENT_FILE)
    if incidents:
        last = incidents[-1]
        if latest["event_id"] in last.get("payload", {}).get("evidence", []):
            return []
    incident = Incident(
        event_id=new_id("inc"),
        timestamp=latest["timestamp"],
        service=latest["service"],
        env=latest["env"],
        severity="warn",
        source="correlation-engine",
        payload={
            "evidence": [a["event_id"] for a in anomalies[-5:]],
            "confidence": 0.58,
            "window_sec": window_sec,
        },
        state="INVESTIGATING",
    )

    append_jsonl(config.INCIDENT_FILE, incident.model_dump())
    return [incident]


def classify_root_cause() -> List[RootCause]:
    incidents = read_jsonl(config.INCIDENT_FILE)
    if not incidents:
        return []

    incident = incidents[-1]
    existing = {rc.get("incident_id") for rc in read_jsonl(config.ROOT_CAUSE_FILE)}
    if incident["event_id"] in existing:
        return []
    candidates = [
        {"label": "db-connection-pool-exhaustion", "confidence": 0.72},
        {"label": "upstream-timeout", "confidence": 0.18},
        {"label": "cache-eviction-storm", "confidence": 0.10},
    ]

    rc = RootCause(incident_id=incident["event_id"], candidates=candidates)
    append_jsonl(config.ROOT_CAUSE_FILE, rc.model_dump())
    return [rc]


def propose_mitigations(incident_id: str) -> List[MitigationProposal]:
    proposals = [
        MitigationProposal(
            incident_id=incident_id,
            action_id="restart-service",
            description="Restart service instance to clear stuck connections",
            risk_score=0.25,
            parameters={"service": "checkout-api"},
        ),
        MitigationProposal(
            incident_id=incident_id,
            action_id="scale-up",
            description="Scale service replicas by +2 to reduce saturation",
            risk_score=0.45,
            parameters={"service": "checkout-api", "replicas": 2},
        ),
    ]

    for p in proposals:
        append_jsonl(config.MITIGATIONS_FILE, p.model_dump())

    return proposals


def simulate_action(action_id: str, parameters: Dict[str, str]) -> Dict[str, str]:
    if action_id == "restart-service":
        return {
            "impact": "low",
            "estimated_blast_radius": [parameters.get("service", "unknown")],
            "risk_score": 0.22,
        }
    return {
        "impact": "medium",
        "estimated_blast_radius": [parameters.get("service", "unknown")],
        "risk_score": 0.48,
    }
