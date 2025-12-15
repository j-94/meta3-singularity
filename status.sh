#!/usr/bin/env bash
set -euo pipefail
PORT=${PORT:-8080}
ROOT="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$ROOT/.oneengine/one-engine.pid"
if [[ -f "$PID_FILE" ]]; then
  PID=$(cat "$PID_FILE")
  RUNNING=$(kill -0 "$PID" 2>/dev/null && echo yes || echo no)
  echo "PID file: $PID (running=$RUNNING)"
else
  echo "PID file: (none)"
fi
if command -v lsof >/dev/null 2>&1; then
  echo "Listening on :$PORT?"; lsof -i :$PORT -sTCP:LISTEN || true
fi
echo "Health:"; curl -sS http://127.0.0.1:${PORT}/health || true
