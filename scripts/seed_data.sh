#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="$ROOT_DIR/.venv"

if [[ ! -x "$VENV/bin/python" ]]; then
  "$ROOT_DIR/scripts/setup_env.sh"
fi

"$VENV/bin/python" "$ROOT_DIR/scripts/simulate_stream.py"
"$VENV/bin/python" "$ROOT_DIR/scripts/run_pipeline.py"

echo "[seed] done"
