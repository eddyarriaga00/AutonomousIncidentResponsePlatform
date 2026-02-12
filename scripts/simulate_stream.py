"""Simulated telemetry stream.

Generates raw events into data/raw_events.jsonl for ingestion.
"""

import json
import random
import time
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from core.utils import now_iso, new_id

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
RAW_FILE = DATA_DIR / "raw_events.jsonl"

SERVICES = ["checkout-api", "payments-service", "inventory-service"]
SEVERITIES = ["info", "warn", "error", "critical"]


def generate_event() -> dict:
    service = random.choice(SERVICES)
    severity = random.choices(SEVERITIES, weights=[70, 20, 8, 2])[0]
    return {
        "event_id": new_id("raw"),
        "event_type": "log",
        "timestamp": now_iso(),
        "service": service,
        "env": "dev",
        "severity": severity,
        "source": "simulator",
        "payload": {
            "message": "simulated log message",
            "latency_ms": random.randint(20, 1200),
            "status": 200 if severity == "info" else 500,
        },
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print("[simulator] writing raw events to data/raw_events.jsonl")
    events = [generate_event() for _ in range(10)]
    # Guarantee at least one error signal for a meaningful demo.
    events[0]["severity"] = "error"
    events[0]["payload"]["status"] = 500
    for event in events:
        with RAW_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
        time.sleep(0.1)


if __name__ == "__main__":
    main()
