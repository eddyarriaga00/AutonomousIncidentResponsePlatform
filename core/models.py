"""Pydantic models used by services and API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class Event(BaseModel):
    event_id: str
    event_type: str
    timestamp: str
    service: str
    env: str
    severity: str
    source: str
    payload: Dict[str, Any] = Field(default_factory=dict)


class AnomalyEvent(Event):
    event_type: str = "anomaly"


class Incident(Event):
    event_type: str = "incident"
    state: str = "NEW"


class RootCause(BaseModel):
    incident_id: str
    candidates: List[Dict[str, Any]]


class MitigationProposal(BaseModel):
    incident_id: str
    action_id: str
    description: str
    risk_score: float
    parameters: Dict[str, Any] = Field(default_factory=dict)


class SimulationResult(BaseModel):
    action_id: str
    impact: str
    estimated_blast_radius: List[str]
    risk_score: float


class AuditEntry(BaseModel):
    incident_id: str
    actor: str
    action: str
    timestamp: str
    detail: Dict[str, Any] = Field(default_factory=dict)
