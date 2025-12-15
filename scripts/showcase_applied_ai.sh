#!/usr/bin/env bash
set -euo pipefail

# Showcase: queue multiple long-ish runs async, monitor completion via receipts, and emit a single evidence bundle.
#
# Runs:
# - demo.wait (progress ticks)
# - wiki.generate (produces a view URL)
# - meta3.build (real build; depends on META3_PATH)
#
# Output:
# - runs/showcase/<ts>/SHOWCASE.md + SHOWCASE.json

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

require() { command -v "$1" >/dev/null 2>&1 || { echo "Missing required command: $1" >&2; exit 2; }; }
require curl
require jq

ts="$(date +%Y%m%d-%H%M%S)"
out_dir="runs/showcase/${ts}"
mkdir -p "${out_dir}"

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

start_engine=0
engine_pid=""
cleanup() {
  if [[ "${start_engine}" == "1" ]] && [[ -n "${engine_pid}" ]]; then
    kill "${engine_pid}" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

if ! curl -fsS "${ORIGIN}/health" >/dev/null 2>&1; then
  echo "Starting one-engine (debug) ..."
  cargo build --bin one-engine >/dev/null
  RUST_LOG=info ./target/debug/one-engine > "runs/_tmp_showcase_server.${ts}.log" 2>&1 &
  engine_pid="$!"
  start_engine=1
  for _ in {1..100}; do
    if curl -fsS "${ORIGIN}/health" >/dev/null 2>&1; then
      break
    fi
    sleep 0.1
  done
fi

curl -fsS "${ORIGIN}/health" | grep -q "ok"

public_url=""
if [[ -f runs/_tmp_tunnel.log ]]; then
  public_url="$(python3 - <<'PY'
import re, pathlib
text = pathlib.Path('runs/_tmp_tunnel.log').read_text('utf-8', errors='ignore')
m = re.search(r'https://[a-zA-Z0-9-]+\.trycloudflare\.com', text)
print(m.group(0) if m else '')
PY
  )"
fi

mk_id() { echo "r-showcase-$1-$(uuidgen | tr '[:upper:]' '[:lower:]')"; }

queue_run() {
  local goal_id="$1"
  local run_id="$2"
  local inputs_json="$3"
  local policy_json="$4"

  local body
  body="$(jq -c -n \
    --arg gid "${goal_id}" \
    --arg rid "${run_id}" \
    --argjson inp "${inputs_json}" \
    --argjson pol "${policy_json}" \
    '{goal_id:$gid, inputs:$inp, policy:$pol, run_id:$rid}')"

  curl -fsS -X POST "${ORIGIN}/run.async" -H 'content-type: application/json' -d "${body}" \
    | jq -c '.'
}

policy_fast="$(jq -c -n '{gamma_gate:0.5,time_ms:600000,max_risk:0.3,tiny_diff_loc:120}')"

run_wait="$(mk_id wait)"
run_wiki="$(mk_id wiki)"
run_build="$(mk_id build)"

echo "Queueing runs:"
echo "  demo.wait   ${run_wait}"
echo "  wiki.generate ${run_wiki}"
echo "  meta3.build ${run_build}"

queue_run "demo.wait" "${run_wait}" "$(jq -c -n '{seconds:45,tick_ms:1000,label:"applied-ai-showcase"}')" "${policy_fast}" >"${out_dir}/run_wait.queued.json"
queue_run "wiki.generate" "${run_wiki}" "$(jq -c -n '{}')" "${policy_fast}" >"${out_dir}/run_wiki.queued.json"
queue_run "meta3.build" "${run_build}" "$(jq -c -n '{}')" "${policy_fast}" >"${out_dir}/run_build.queued.json"

wait_done() {
  local run_id="$1"
  local deadline_s="$2"
  local start
  start="$(date +%s)"
  while true; do
    if [[ -f "runs/receipts/${run_id}/response.json" ]]; then
      local v
      v="$(jq -r '.manifest.evidence.actual_success // empty' "runs/receipts/${run_id}/response.json" 2>/dev/null || true)"
      if [[ "${v}" == "true" || "${v}" == "false" ]]; then
        return 0
      fi
    fi
    now="$(date +%s)"
    if (( now - start >= deadline_s )); then
      return 1
    fi
    sleep 0.5
  done
}

echo "Waiting for completion (this is the point of async)..."
wait_done "${run_wiki}" 180 || echo "WARN: wiki.generate did not complete within 180s"
wait_done "${run_wait}" 90 || echo "WARN: demo.wait did not complete within 90s"
wait_done "${run_build}" 600 || echo "WARN: meta3.build did not complete within 600s"

summarize_run() {
  local run_id="$1"
  if [[ ! -f "runs/receipts/${run_id}/response.json" ]]; then
    jq -c -n --arg rid "${run_id}" '{run_id:$rid,status:"missing_response"}'
    return
  fi
  jq -c '{
    run_id: .manifest.run_id,
    goal_id: .manifest.goal_id,
    actual_success: (.manifest.evidence.actual_success // null),
    view: (.manifest.evidence.static_html_url // .manifest.evidence.index_html_url // null),
    log_path: (.manifest.evidence.log_path // null),
    deliverables: (.manifest.deliverables // []),
    receipt_url: ("/runs/receipts/" + .manifest.run_id + "/RECEIPT.md")
  }' "runs/receipts/${run_id}/response.json"
}

jq -n \
  --arg ts "${ts}" \
  --arg origin "${ORIGIN}" \
  --arg public_url "${public_url}" \
  --arg run_wait "${run_wait}" \
  --arg run_wiki "${run_wiki}" \
  --arg run_build "${run_build}" \
  --argjson wait "$(summarize_run "${run_wait}")" \
  --argjson wiki "$(summarize_run "${run_wiki}")" \
  --argjson build "$(summarize_run "${run_build}")" \
  '{
    ts: $ts,
    origin: $origin,
    public_url: ($public_url | if .=="" then null else . end),
    runs: {wait: $wait, wiki: $wiki, build: $build}
  }' > "${out_dir}/SHOWCASE.json"

{
  echo "# Showcase: async applied-ai loop"
  echo ""
  echo "- ts: \`${ts}\`"
  echo "- origin: \`${ORIGIN}\`"
  if [[ -n "${public_url}" ]]; then
    echo "- public_terminal: \`${public_url}/terminal\`"
  fi
  echo ""
  echo "## Evidence bundle"
  echo ""
  echo "### demo.wait"
  echo "- run_id: \`${run_wait}\`"
  echo "- receipt: \`/runs/receipts/${run_wait}/RECEIPT.md\`"
  echo ""
  echo "### wiki.generate"
  echo "- run_id: \`${run_wiki}\`"
  echo "- receipt: \`/runs/receipts/${run_wiki}/RECEIPT.md\`"
  if [[ -f "runs/receipts/${run_wiki}/response.json" ]]; then
    view="$(jq -r '.manifest.evidence.static_html_url // .manifest.evidence.index_html_url // empty' "runs/receipts/${run_wiki}/response.json" 2>/dev/null || true)"
    if [[ -n "${view}" ]]; then
      echo "- view: \`${view}\`"
    fi
  fi
  echo ""
  echo "### meta3.build"
  echo "- run_id: \`${run_build}\`"
  echo "- receipt: \`/runs/receipts/${run_build}/RECEIPT.md\`"
  if [[ -f "runs/receipts/${run_build}/response.json" ]]; then
    log_path="$(jq -r '.manifest.evidence.log_path // empty' "runs/receipts/${run_build}/response.json" 2>/dev/null || true)"
    if [[ -n "${log_path}" ]]; then
      echo "- build_log: \`${log_path}\`"
    fi
  fi
  echo ""
  echo "## Summary JSON"
  echo ""
  echo "\`${out_dir}/SHOWCASE.json\`"
} > "${out_dir}/SHOWCASE.md"

echo ""
echo "Wrote:"
echo "  ${out_dir}/SHOWCASE.md"
echo "  ${out_dir}/SHOWCASE.json"

