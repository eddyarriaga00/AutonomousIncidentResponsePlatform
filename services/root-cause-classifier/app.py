"""Root cause classifier service."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from core.pipeline import classify_root_cause


def main() -> None:
    results = classify_root_cause()
    print(f"[root-cause] wrote {len(results)} root cause entries")


if __name__ == "__main__":
    main()
