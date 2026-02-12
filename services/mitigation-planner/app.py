"""Mitigation planner service."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from core.storage import read_jsonl
from core.pipeline import propose_mitigations
from core import config


def main() -> None:
    incidents = read_jsonl(config.INCIDENT_FILE)
    if not incidents:
        print("[mitigation] no incidents to propose actions for")
        return

    incident_id = incidents[-1]["event_id"]
    proposals = propose_mitigations(incident_id)
    print(f"[mitigation] proposed {len(proposals)} actions")


if __name__ == "__main__":
    main()
