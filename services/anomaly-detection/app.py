"""Anomaly detection service."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from core.pipeline import detect_anomalies


def main() -> None:
    anomalies = detect_anomalies()
    print(f"[anomaly] emitted {len(anomalies)} anomalies")


if __name__ == "__main__":
    main()
