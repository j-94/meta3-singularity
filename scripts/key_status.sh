#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

has_env() {
  local k="$1"
  if [[ -n "${!k:-}" ]]; then
    echo "${k}=(set)"
  else
    echo "${k}=(unset)"
  fi
}

has_in_file() {
  local f="$1"
  local k="$2"
  if [[ ! -f "${f}" ]]; then
    return 1
  fi
  if grep -Eq "^[[:space:]]*${k}=" "${f}"; then
    return 0
  fi
  return 1
}

show_sha=0
if [[ "${1:-}" == "--sha" ]]; then
  show_sha=1
fi

sha12() {
  if command -v shasum >/dev/null 2>&1; then
    printf "%s" "$1" | shasum -a 256 | awk '{print substr($1,1,12)}'
  elif command -v openssl >/dev/null 2>&1; then
    printf "%s" "$1" | openssl dgst -sha256 | awk '{print substr($2,1,12)}'
  else
    echo "no-sha-tool"
  fi
}

show_var() {
  local k="$1"
  if [[ -n "${!k:-}" ]]; then
    if [[ "${show_sha}" == "1" ]]; then
      echo "${k}=(set sha256_12=$(sha12 "${!k}"))"
    else
      echo "${k}=(set)"
    fi
  else
    echo "${k}=(unset)"
  fi
}

echo "== Runtime env (values redacted) =="
show_var OPENROUTER_API_KEY
show_var ROUTER_API_KEY
show_var OPENAI_API_KEY
show_var META3_ROOT

echo ""
echo "== Repo .env =="
if [[ -f .env ]]; then
  echo ".env exists"
  if has_in_file .env OPENROUTER_API_KEY; then echo "OPENROUTER_API_KEY present in .env"; else echo "OPENROUTER_API_KEY not found in .env"; fi
  if has_in_file .env ROUTER_API_KEY; then echo "ROUTER_API_KEY present in .env"; else echo "ROUTER_API_KEY not found in .env"; fi
else
  echo ".env missing (optional)"
  echo "Tip: add OPENROUTER_API_KEY to .env; scripts/tunnel_ui.sh and scripts/dev_up.sh will load it."
fi

echo ""
echo "== Cloudflared files =="
if [[ -f "${HOME}/.cloudflared/cert.pem" ]]; then
  echo "~/.cloudflared/cert.pem exists (named tunnels possible)"
else
  echo "~/.cloudflared/cert.pem missing (quick tunnels still work)"
fi
if [[ -f "${HOME}/.cloudflared/config.yml" ]] || [[ -f "${HOME}/.cloudflared/config.yaml" ]]; then
  echo "~/.cloudflared/config.yml(yaml) exists"
else
  echo "~/.cloudflared/config.yml(yaml) missing"
fi
