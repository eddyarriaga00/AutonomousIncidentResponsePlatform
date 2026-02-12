#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="$ROOT_DIR/.venv"

if [[ ! -x "$VENV/bin/python" ]]; then
  "$ROOT_DIR/scripts/setup_env.sh"
fi

"$VENV/bin/python" "$ROOT_DIR/scripts/simulate_stream.py"
"$VENV/bin/python" "$ROOT_DIR/scripts/run_pipeline.py"

"$VENV/bin/uvicorn" services.api.app:app --reload --port 8080 &
API_PID=$!

"$VENV/bin/streamlit" run dashboard/app.py &
DASH_PID=$!

trap "kill $API_PID $DASH_PID" EXIT
wait
