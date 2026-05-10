#!/usr/bin/env bash
# verify-signing.sh - code-signing verification for macOS binaries / bundles.
# Output is YAML for the IS Review Record.
#
# Usage:
#   ./verify-signing.sh <path-to-binary-or-bundle>

set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "usage: $0 <path-to-binary-or-bundle>" >&2
    exit 64
fi

TARGET="$1"

if [ ! -e "$TARGET" ]; then
    echo "error: target not found: $TARGET" >&2
    exit 66
fi

if ! command -v codesign >/dev/null 2>&1; then
    echo "error: codesign not available; this script targets macOS" >&2
    exit 69
fi

WHEN_UTC=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

CS_OUTPUT=$(codesign -dv --verbose=4 "$TARGET" 2>&1 || true)
CS_STATUS=$?

# Apple notarization / Gatekeeper assessment.
SP_OUTPUT=$(spctl --assess --type execute --verbose "$TARGET" 2>&1 || true)
SP_STATUS=$?

# Best-effort field extraction.
TEAM_ID=$(echo "$CS_OUTPUT"   | awk -F'TeamIdentifier=' 'NF>1 {print $2; exit}')
AUTHORITY=$(echo "$CS_OUTPUT" | awk -F'Authority=' 'NF>1 {print $2}' | tr '\n' '|' | sed 's/|$//')
HARDENED=$(echo "$CS_OUTPUT"  | awk '/CodeDirectory/ {print}' | head -n1)

cat <<EOF
signing:
  target: "$TARGET"
  platform: "macos"
  captured_at_utc: "$WHEN_UTC"
  team_identifier: "${TEAM_ID:-unknown}"
  authority_chain: "${AUTHORITY:-unknown}"
  code_directory: "${HARDENED:-unknown}"
  codesign_exit_code: ${CS_STATUS:-unknown}
  spctl_assess: |
$(echo "$SP_OUTPUT" | sed 's/^/    /')
  spctl_exit_code: ${SP_STATUS:-unknown}
  raw_codesign: |
$(echo "$CS_OUTPUT" | sed 's/^/    /')
EOF
