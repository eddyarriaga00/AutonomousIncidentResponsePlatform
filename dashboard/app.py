"""Streamlit dashboard for the incident response platform."""

import os
from typing import Any, Dict, List

import requests
import streamlit as st

API_BASE = os.environ.get("API_BASE", "http://localhost:8080/api/v1")
API_KEY = os.environ.get("API_KEY")
HEADERS = {"X-API-Key": API_KEY} if API_KEY else {}


def api_get(path: str):
    try:
        resp = requests.get(f"{API_BASE}{path}", headers=HEADERS, timeout=5)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def api_post(path: str, payload: Dict[str, Any]):
    resp = requests.post(f"{API_BASE}{path}", headers=HEADERS, json=payload, timeout=5)
    resp.raise_for_status()
    return resp.json()


def normalize_items(response: Any) -> List[dict]:
    if isinstance(response, dict) and "items" in response:
        return response.get("items", [])
    if isinstance(response, list):
        return response
    return []


st.set_page_config(page_title="Autonomous Incident Response", layout="wide")

st.title("Autonomous Incident Response Platform")

col1, col2, col3 = st.columns(3)
health = api_get("/health")
stats = api_get("/stats") or {}
incidents = normalize_items(api_get("/incidents"))
anomalies = normalize_items(api_get("/anomalies"))

with col1:
    st.metric("API", "online" if health and health.get("status") == "ok" else "down")
with col2:
    st.metric("Incidents", stats.get("incidents", len(incidents)))
with col3:
    st.metric("Anomalies", stats.get("anomalies", len(anomalies)))

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Incidents")
    st.dataframe(incidents, use_container_width=True)

with right:
    st.subheader("Anomalies")
    st.dataframe(anomalies, use_container_width=True)

st.divider()

st.subheader("Mitigation Simulator")
if not health:
    st.error("API is offline. Start the API to use the dashboard.")
elif incidents:
    incident_id = st.selectbox("Incident", [i["event_id"] for i in incidents])
    mitigations = api_get(f"/mitigations/{incident_id}") or []
    if mitigations:
        action = st.selectbox("Action", [m["action_id"] for m in mitigations])
        params = {"service": "checkout-api"}

        if st.button("Simulate"):
            result = api_post(
                f"/mitigations/{incident_id}/simulate",
                {"action_id": action, "parameters": params},
            )
            st.json(result)

        if st.button("Execute"):
            result = api_post(
                f"/mitigations/{incident_id}/execute",
                {"action_id": action, "parameters": params},
            )
            st.json(result)
    else:
        st.info("No mitigations yet.")
else:
    st.info("No incidents yet. Run the pipeline first.")

st.divider()

st.subheader("Audit Trail")
if not health:
    st.info("API offline.")
elif incidents:
    audit = api_get(f"/audit/{incident_id}") or []
    st.dataframe(audit, use_container_width=True)
else:
    st.info("No audit entries yet.")
