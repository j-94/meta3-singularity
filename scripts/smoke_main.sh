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

start_engine=0
engine_pid=""

cleanup() {
  if [[ "${start_engine}" == "1" ]] && [[ -n "${engine_pid}" ]]; then
    kill "${engine_pid}" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

# Load .env if present (do not echo secrets)
if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

export META3_ROOT="${META3_ROOT:-${ROOT}}"
if [[ -z "${META3_PATH:-}" ]]; then
  if [[ -d "${ROOT}/../meta3-monorepo" ]]; then
    export META3_PATH="$(cd "${ROOT}/../meta3-monorepo" && pwd)"
  elif [[ -d "${ROOT}/meta3-monorepo" ]]; then
    export META3_PATH="$(cd "${ROOT}/meta3-monorepo" && pwd)"
  fi
fi

ORIGIN="${ORIGIN:-http://127.0.0.1:8080}"

echo "== one-engine smoke_main =="
echo "ORIGIN=${ORIGIN}"
echo "META3_ROOT=${META3_ROOT}"
echo "META3_PATH=${META3_PATH:-}"

if ! curl -fsS "${ORIGIN}/health" >/dev/null 2>&1; then
  echo "Starting one-engine (debug) ..."
  cargo build --bin one-engine >/dev/null
  RUST_LOG=info ./target/debug/one-engine > runs/_tmp_smoke_server.log 2>&1 &
  engine_pid="$!"
  start_engine=1
  for _ in {1..80}; do
    if curl -fsS "${ORIGIN}/health" >/dev/null 2>&1; then
      break
    fi
    sleep 0.1
  done
fi

curl -fsS "${ORIGIN}/health" | grep -q "ok"
echo "OK /health"

curl -fsS -I "${ORIGIN}/" | grep -qi "location: /terminal"
curl -fsS -I "${ORIGIN}/terminal" | grep -qi "location: /ui/terminal.html"
echo "OK redirects"

curl -fsS "${ORIGIN}/api-docs/openapi.json" | jq -e '.paths | has("/run.async")' >/dev/null
echo "OK openapi /run.async"

echo "== chat loop_mode =="
chat_run_id="r-smoke-chat-$(uuidgen | tr '[:upper:]' '[:lower:]')"
chat_body="$(jq -c -n --arg m 'do something quick' --arg rid "${chat_run_id}" '{message:$m,run_id:$rid,loop_mode:true}')"
chat_resp="$(curl -fsS -X POST "${ORIGIN}/users/demo/chat" -H 'content-type: application/json' -H 'x-api-key: demo-key-123' -d "${chat_body}")"
echo "${chat_resp}" | jq -e '.run_payload.goal_id | type=="string" and length>0' >/dev/null
echo "${chat_resp}" | jq -r '{run_id, thread, run_payload}' | jq .
test -f "runs/receipts/${chat_run_id}/RECEIPT.md"
echo "OK chat receipt"

echo "== run.async wiki.generate =="
run_id="r-smoke-async-wiki-$(uuidgen | tr '[:upper:]' '[:lower:]')"
async_body="$(jq -c -n --arg rid "${run_id}" '{goal_id:"wiki.generate",inputs:{},policy:{gamma_gate:0.5,time_ms:60000,max_risk:0.3,tiny_diff_loc:120},run_id:$rid}')"
async_resp="$(curl -fsS -X POST "${ORIGIN}/run.async" -H 'content-type: application/json' -d "${async_body}")"
echo "${async_resp}" | jq -e '.status=="queued"' >/dev/null
test -f "runs/receipts/${run_id}/RECEIPT.md"
echo "OK queued + receipt stub"

ok=""
for _ in {1..80}; do
  if [[ -f "runs/receipts/${run_id}/response.json" ]]; then
    ok="$(jq -r '.manifest.evidence.actual_success // empty' "runs/receipts/${run_id}/response.json" 2>/dev/null || true)"
    if [[ "${ok}" == "true" ]] || [[ "${ok}" == "false" ]]; then
      break
    fi
  fi
  sleep 0.1
done
test "${ok}" = "true"
echo "OK wiki.generate completed"

echo "== local SSE keepalive =="
out="$(mktemp)"
(curl -sS -N --max-time 20 "${ORIGIN}/progress.sse?run_id=r-any" > "${out}" 2>/dev/null || true) &
sleep 16
grep -q "event: keepalive" "${out}"
rm -f "${out}"
echo "OK SSE keepalive"

if [[ "${SKIP_META3_BUILD:-0}" != "1" ]]; then
  echo "== run.async meta3.build =="
  build_id="r-smoke-meta3-build-$(uuidgen | tr '[:upper:]' '[:lower:]')"
  build_body="$(jq -c -n --arg rid "${build_id}" '{goal_id:"meta3.build",inputs:{},policy:{gamma_gate:0.5,time_ms:60000,max_risk:0.3,tiny_diff_loc:120},run_id:$rid}')"
  curl -fsS -X POST "${ORIGIN}/run.async" -H 'content-type: application/json' -d "${build_body}" | jq -e '.status=="queued"' >/dev/null
  # Wait for response.json to appear; success depends on local repo state, so only assert it finishes.
  for _ in {1..240}; do
    if [[ -f "runs/receipts/${build_id}/response.json" ]]; then
      got="$(jq -r '.manifest.evidence.actual_success // empty' "runs/receipts/${build_id}/response.json" 2>/dev/null || true)"
      if [[ "${got}" == "true" ]] || [[ "${got}" == "false" ]]; then
        echo "meta3.build finished actual_success=${got}"
        break
      fi
    fi
    sleep 0.25
  done
  test -f "runs/receipts/${build_id}/response.json"
  echo "OK meta3.build finished (see receipt for details)"
fi

echo "== ALL OK =="

