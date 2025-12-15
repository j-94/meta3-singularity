#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

# Load .env if present (do not echo secrets).
# Use shell sourcing so quoted values work.
if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8080}"
ORIGIN="http://${HOST}:${PORT}"
ONE_ENGINE_MODE="${ONE_ENGINE_MODE:-debug}" # debug | release-fast | release

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

require_cmd cloudflared
require_cmd curl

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

started_engine=0
engine_pid=""

cleanup() {
  if [[ "${started_engine}" == "1" ]] && [[ -n "${engine_pid}" ]]; then
    kill "${engine_pid}" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

if ! curl -fsS "${ORIGIN}/health" >/dev/null 2>&1; then
  if [[ ! -x "${bin_path}" ]]; then
    echo "Building ${bin_path} (mode=${ONE_ENGINE_MODE})..."
    export BUILD_TOKEN="${BUILD_TOKEN:-$(uuidgen 2>/dev/null || true)}"
    "${cargo_build_cmd[@]}"
  fi

  echo "Starting one-engine on ${ORIGIN}"
export META3_ROOT="${META3_ROOT:-${ROOT}}"
if [[ -z "${META3_PATH:-}" ]]; then
  if [[ -d "${ROOT}/../meta3-monorepo" ]]; then
    export META3_PATH="${ROOT}/../meta3-monorepo"
  elif [[ -d "${ROOT}/meta3-monorepo" ]]; then
    export META3_PATH="${ROOT}/meta3-monorepo"
  fi
fi
export BUILD_TOKEN="${BUILD_TOKEN:-$(uuidgen 2>/dev/null || true)}"
nohup "./${bin_path}" > "/tmp/one-engine.${PORT}.log" 2>&1 &
engine_pid="$!"
started_engine=1

  for _ in {1..120}; do
    if curl -fsS "${ORIGIN}/health" >/dev/null 2>&1; then
      break
    fi
    sleep 0.1
  done
fi

echo "Starting cloudflared quick tunnel -> ${ORIGIN}"
echo "Press Ctrl-C to stop the tunnel."

url=""
cloudflared tunnel --no-autoupdate --url "${ORIGIN}" 2>&1 | while IFS= read -r line; do
  echo "${line}"
  if [[ -z "${url}" ]] && [[ "${line}" =~ https://[a-zA-Z0-9-]+\.trycloudflare\.com ]]; then
    url="${BASH_REMATCH[0]}"
    echo ""
    echo "PUBLIC_URL=${url}"
    echo "Terminal: ${url}/terminal"

    if [[ "${NO_OPEN:-0}" != "1" ]]; then
      if command -v open >/dev/null 2>&1; then
        open "${url}/terminal" >/dev/null 2>&1 || true
      elif command -v xdg-open >/dev/null 2>&1; then
        xdg-open "${url}/terminal" >/dev/null 2>&1 || true
      fi
    fi

    if command -v python3 >/dev/null 2>&1; then
      python3 - <<PY >/dev/null 2>&1 || {
import socket
socket.getaddrinfo("${url#https://}", 443)
PY
        if command -v dig >/dev/null 2>&1; then
          host="${url#https://}"
          ip="$(dig +short "${host}" | head -n 1 || true)"
          if [[ -n "${ip}" ]]; then
            echo ""
            echo "Note: this machine's system resolver may not resolve trycloudflare hostnames."
            echo "If your browser also can’t load it, a quick workaround is a temporary /etc/hosts entry:"
            echo "  sudo sh -c 'echo \"${ip} ${host}\" >> /etc/hosts'"
          fi
        fi
      }
    fi
  fi
done
