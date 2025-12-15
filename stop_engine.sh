#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$ROOT/.oneengine/one-engine.pid"
if [[ -f "$PID_FILE" ]]; then
  PID=$(cat "$PID_FILE")
  if kill -0 "$PID" 2>/dev/null; then
    kill "$PID"
    echo "Stopped one-engine (pid $PID)"
  else
    echo "PID $PID not running"
  fi
else
  echo "No pid file at $PID_FILE"
fi
