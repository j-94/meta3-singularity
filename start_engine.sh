#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
LOG_FILE="${LOG_FILE:-/tmp/one-engine.log}"
PORT=${PORT:-8080}
RUST_LOG=${RUST_LOG:-info}
cd "$ROOT"

# Load .env if present (do not echo secrets).
if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

export META3_ROOT="${META3_ROOT:-${ROOT}}"

ONE_ENGINE_MODE="${ONE_ENGINE_MODE:-release-fast}" # debug | release-fast | release
bin_path=""
cargo_build_cmd=()
case "${ONE_ENGINE_MODE}" in
  debug)
    bin_path="target/debug/one-engine"
    cargo_build_cmd=(cargo build --bin one-engine)
    ;;
  release-fast)
    bin_path="target/release-fast/one-engine"
    cargo_build_cmd=(cargo build --profile release-fast --bin one-engine)
    ;;
  release)
    bin_path="target/release/one-engine"
    cargo_build_cmd=(cargo build --release --bin one-engine)
    ;;
  *)
    echo "Invalid ONE_ENGINE_MODE='${ONE_ENGINE_MODE}' (expected debug|release-fast|release)" >&2
    exit 1
    ;;
esac

if [[ ! -x "${bin_path}" ]]; then
  echo "Building ${bin_path} (mode=${ONE_ENGINE_MODE})..."
  "${cargo_build_cmd[@]}"
fi

mkdir -p "$ROOT/.oneengine"
# background the engine
RUST_LOG="$RUST_LOG" "./${bin_path}" --addr 127.0.0.1:${PORT} >"$LOG_FILE" 2>&1 &
echo $! > "$ROOT/.oneengine/one-engine.pid"
echo "one-engine started on :${PORT} (pid $(cat "$ROOT/.oneengine/one-engine.pid")), log: $LOG_FILE"
