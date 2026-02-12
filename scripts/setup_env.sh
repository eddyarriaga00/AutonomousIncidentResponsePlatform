#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="$ROOT_DIR/.venv"

if [[ ! -d "$VENV" ]]; then
  echo "[setup] creating venv at $VENV"
  python3 -m venv "$VENV"
fi

"$VENV/bin/pip" install -r "$ROOT_DIR/requirements.txt"

echo "[setup] done"
