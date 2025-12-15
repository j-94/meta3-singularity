#!/usr/bin/env bash
set -euo pipefail

# Load .env if present
if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi

export META3_ROOT="${META3_ROOT:-$(pwd)}"
if [[ -z "${META3_PATH:-}" ]]; then
  if [[ -d "../meta3-monorepo" ]]; then
    export META3_PATH="$(cd ../meta3-monorepo && pwd)"
  elif [[ -d "./meta3-monorepo" ]]; then
    export META3_PATH="$(cd ./meta3-monorepo && pwd)"
  fi
fi

echo "Env:"; echo "  OPENAI_API_URL=${OPENAI_API_URL}"
echo "  OPENAI_API_KEY=${OPENAI_API_KEY:+(set)}"  # don't echo secret
echo "  OPENROUTER_API_KEY=${OPENROUTER_API_KEY:+(set)}"
echo "  ROUTER_API_KEY=${ROUTER_API_KEY:+(set)}"
echo "  META3_ROOT=${META3_ROOT}"
echo "  META3_PATH=${META3_PATH:-}"
echo
echo "Starting One Engine at http://127.0.0.1:8080 ..."
RUST_LOG=info cargo run
