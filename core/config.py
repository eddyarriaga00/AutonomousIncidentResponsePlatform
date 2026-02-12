"""Configuration defaults for the platform."""

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
DB_PATH = Path(os.getenv("DB_PATH", DATA_DIR / "platform.db"))
USE_SQLITE = os.getenv("USE_SQLITE", "").lower() in {"1", "true", "yes"}

# Storage files
RAW_FILE = DATA_DIR / "raw_events.jsonl"
STREAM_FILE = DATA_DIR / "stream.jsonl"
ANOMALY_FILE = DATA_DIR / "anomalies.jsonl"
INCIDENT_FILE = DATA_DIR / "incidents.jsonl"
ROOT_CAUSE_FILE = DATA_DIR / "root_causes.jsonl"
MITIGATIONS_FILE = DATA_DIR / "mitigations.jsonl"
AUDIT_FILE = DATA_DIR / "audit.jsonl"

# Correlation window (seconds)
CORRELATION_WINDOW_SEC = 300

# Risk thresholds
RISK_LOW = 0.3
RISK_MED = 0.6

# Default services
DEFAULT_SERVICES = ["checkout-api", "payments-service", "inventory-service"]
