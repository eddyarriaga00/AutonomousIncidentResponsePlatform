"""Run one full pipeline cycle on the latest raw events."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from core.pipeline import (
    classify_root_cause,
    correlate_incidents,
    detect_anomalies,
    ingest_raw_events,
)


def main() -> None:
    ingested = ingest_raw_events()
    anomalies = detect_anomalies()
    incidents = correlate_incidents()
    root = classify_root_cause()

    print(f"[pipeline] ingested={len(ingested)} anomalies={len(anomalies)} incidents={len(incidents)} root_causes={len(root)}")


if __name__ == "__main__":
    main()
