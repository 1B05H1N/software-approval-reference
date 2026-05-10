#!/usr/bin/env bash
# review-package.sh - load tools/.env and run review-package.py
#
# Usage:
#   ./review-package.sh --path ./setup.msi --vendor "Galley-La Company" --product ShipwrightPatch --version 1.0.0
#   ./review-package.sh --path ./ext.zip --type extension --out ./out
#
# Requires: python3 (or python) on PATH

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${SCRIPT_DIR}/.env"

if [[ -f "$ENV_FILE" ]]; then
  while IFS= read -r line || [[ -n "$line" ]]; do
    [[ -z "${line//[[:space:]]/}" ]] && continue
    [[ "$line" =~ ^[[:space:]]*# ]] && continue
    key="${line%%=*}"
    key="${key// /}"
    val="${line#*=}"
    val="${val#\"}"
    val="${val%\"}"
    val="${val#\'}"
    val="${val%\'}"
    [[ -z "$key" ]] && continue
    if ! printenv "$key" >/dev/null 2>&1; then
      export "${key}=${val}"
    fi
  done < "$ENV_FILE"
fi

PY=""
for cand in python3.13 python3.12 python3.11 python3 python; do
  if command -v "$cand" >/dev/null 2>&1; then
    PY="$cand"
    break
  fi
done
if [[ -z "$PY" ]]; then
  echo "error: Python 3.11+ not found on PATH (tried python3.13, python3.12, python3.11, python3, python)" >&2
  exit 9009
fi

exec "$PY" "${SCRIPT_DIR}/review-package.py" "$@"
