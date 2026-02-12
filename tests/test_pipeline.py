import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from core import config
from core.pipeline import (
    classify_root_cause,
    correlate_incidents,
    detect_anomalies,
    ingest_raw_events,
    propose_mitigations,
)


def write_raw(tmp_dir: Path, count: int = 5):
    raw_file = tmp_dir / "raw_events.jsonl"
    for i in range(count):
        payload = {
            "event_id": f"raw-{i}",
            "event_type": "log",
            "timestamp": "2026-02-11T12:00:00Z",
            "service": "checkout-api",
            "env": "dev",
            "severity": "error" if i % 2 == 0 else "info",
            "source": "test",
            "payload": {"message": "test"},
        }
        with raw_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload) + "\n")


def test_pipeline_end_to_end(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    monkeypatch.setattr(config, "DATA_DIR", data_dir)
    monkeypatch.setattr(config, "RAW_FILE", data_dir / "raw_events.jsonl")
    monkeypatch.setattr(config, "STREAM_FILE", data_dir / "stream.jsonl")
    monkeypatch.setattr(config, "ANOMALY_FILE", data_dir / "anomalies.jsonl")
    monkeypatch.setattr(config, "INCIDENT_FILE", data_dir / "incidents.jsonl")
    monkeypatch.setattr(config, "ROOT_CAUSE_FILE", data_dir / "root_causes.jsonl")
    monkeypatch.setattr(config, "MITIGATIONS_FILE", data_dir / "mitigations.jsonl")

    write_raw(data_dir, count=6)

    ingested = ingest_raw_events()
    assert len(ingested) == 6

    anomalies = detect_anomalies()
    assert len(anomalies) >= 1

    incidents = correlate_incidents()
    assert len(incidents) == 1

    root = classify_root_cause()
    assert len(root) == 1

    proposals = propose_mitigations(incidents[0].event_id)
    assert len(proposals) >= 1
