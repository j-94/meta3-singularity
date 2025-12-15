#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

require() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 2
  fi
}

require curl
require jq

ORIGIN="${ORIGIN:-http://127.0.0.1:8080}"
seconds="${1:-30}"
tick_ms="${2:-1000}"

run_id="r-demo-wait-$(uuidgen | tr '[:upper:]' '[:lower:]')"
body="$(jq -c -n --arg rid "${run_id}" --argjson s "${seconds}" --argjson t "${tick_ms}" \
  '{goal_id:"demo.wait",inputs:{seconds:$s,tick_ms:$t,label:"long-task-demo"},policy:{gamma_gate:0.5,time_ms:600000,max_risk:0.3,tiny_diff_loc:120},run_id:$rid}')"

echo "Queueing demo.wait run_id=${run_id} seconds=${seconds} tick_ms=${tick_ms}"
curl -fsS -X POST "${ORIGIN}/run.async" -H 'content-type: application/json' -d "${body}" | jq .

echo ""
echo "Streaming progress (Ctrl-C to stop):"
curl -sS -N "${ORIGIN}/progress.sse?run_id=${run_id}"

