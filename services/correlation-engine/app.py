"""Correlation engine service."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from core.pipeline import correlate_incidents


def main() -> None:
    incidents = correlate_incidents()
    print(f"[correlation] created {len(incidents)} incident candidates")


if __name__ == "__main__":
    main()
