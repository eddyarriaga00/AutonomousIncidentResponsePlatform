"""Ingestion service.

Reads raw events and normalizes them into the event stream.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from core.pipeline import ingest_raw_events


def main() -> None:
    ingested = ingest_raw_events()
    print(f"[ingestion] ingested {len(ingested)} raw events")


if __name__ == "__main__":
    main()
