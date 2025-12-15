#!/usr/bin/env bash
set -euo pipefail

# Writes a Keychain secret into .env (ignored by git) and prints only a sha256 fingerprint.
#
# Usage:
#   ./scripts/keychain_to_env.sh OPENROUTER_API_KEY
#   ./scripts/keychain_to_env.sh ROUTER_API_KEY
#
# Optional:
#   KEYCHAIN_SERVICE=openrouter ./scripts/keychain_to_env.sh OPENROUTER_API_KEY
#   KEYCHAIN_ACCOUNT=you@example.com KEYCHAIN_SERVICE=openrouter ./scripts/keychain_to_env.sh OPENROUTER_API_KEY

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

VAR="${1:-OPENROUTER_API_KEY}"

if ! command -v security >/dev/null 2>&1; then
  echo "Missing 'security' (macOS Keychain CLI)." >&2
  exit 1
fi

service="${KEYCHAIN_SERVICE:-}"
account="${KEYCHAIN_ACCOUNT:-}"

try_services=()
if [[ -n "${service}" ]]; then
  try_services+=("${service}")
else
  # Common service names people use in Keychain.
  try_services+=("${VAR}")
  try_services+=("openrouter")
  try_services+=("OpenRouter")
  try_services+=("openrouter.ai")
  try_services+=("router")
  try_services+=("openai")
  try_services+=("OpenAI")
  try_services+=("OPENAI_API_KEY")
fi

secret=""
found_service=""

for s in "${try_services[@]}"; do
  if [[ -n "${account}" ]]; then
    secret="$(security find-generic-password -s "${s}" -a "${account}" -w 2>/dev/null || true)"
  else
    secret="$(security find-generic-password -s "${s}" -w 2>/dev/null || true)"
  fi
  if [[ -n "${secret}" ]]; then
    found_service="${s}"
    break
  fi
done

if [[ -z "${secret}" ]]; then
  echo "No key found in Keychain for ${VAR}." >&2
  echo "Tried services: ${try_services[*]}" >&2
  echo "" >&2
  echo "Fix:" >&2
  echo "  KEYCHAIN_SERVICE='<service-name>' ./scripts/keychain_to_env.sh ${VAR}" >&2
  echo "  KEYCHAIN_SERVICE='<service-name>' KEYCHAIN_ACCOUNT='<account>' ./scripts/keychain_to_env.sh ${VAR}" >&2
  exit 2
fi

# Normalize: strip CR, and if the secret is multiline, take the first non-empty line.
secret="$(printf "%s" "${secret}" | tr -d '\r')"
case "${secret}" in
*$'\n'*)
  first="$(printf "%s" "${secret}" | awk 'NF{print; exit}')"
  if [[ -n "${first}" ]]; then
    secret="${first}"
  fi
  ;;
esac

OE_VAR="${VAR}" OE_SECRET="${secret}" OE_SERVICE="${found_service}" python3 - <<'PY'
import os, pathlib, shlex, hashlib, re

root = pathlib.Path(".").resolve()
env_path = root / ".env"
var = os.environ.get("OE_VAR", "OPENROUTER_API_KEY")
val = os.environ.get("OE_SECRET", "")
svc = os.environ.get("OE_SERVICE", "")

def set_line(lines, key, value):
    def render(v: str) -> str:
        if re.fullmatch(r"[A-Za-z0-9_./+=:-]{20,}", v or ""):
            return v
        return shlex.quote(v)

    out = []
    setit = False
    for line in lines:
        if line.strip().startswith(key + "="):
            out.append(f"{key}={render(value)}\n")
            setit = True
        else:
            out.append(line)
    if not setit:
        if out and not out[-1].endswith("\n"):
            out[-1] += "\n"
        out.append(f"{key}={render(value)}\n")
    return out

lines = []
if env_path.exists():
    lines = env_path.read_text(encoding="utf-8").splitlines(True)

lines = set_line(lines, var, val)
env_path.write_text("".join(lines), encoding="utf-8")

fp = hashlib.sha256(val.encode("utf-8")).hexdigest()[:12]
print(f"Wrote .env: {env_path}")
print(f"{var}=(set sha256_12={fp} service={svc})")
PY
