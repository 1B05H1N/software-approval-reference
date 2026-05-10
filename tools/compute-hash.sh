#!/usr/bin/env bash
# compute-hash.sh - capture SHA-256 and provenance metadata for an artifact.
# Output is YAML for easy paste into the IS Review Record.
#
# Usage:
#   ./compute-hash.sh <path-to-file> [download-url]
#
# Example:
#   ./compute-hash.sh ./installer.dmg https://vendor.example.com/dl/installer.dmg

set -euo pipefail

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
    echo "usage: $0 <path-to-file> [download-url]" >&2
    exit 64
fi

FILE="$1"
URL="${2:-not-recorded}"

if [ ! -f "$FILE" ]; then
    echo "error: file not found: $FILE" >&2
    exit 66
fi

# Cross-platform sha256 - prefer shasum (BSD), fall back to sha256sum (GNU).
if command -v shasum >/dev/null 2>&1; then
    SHA256=$(shasum -a 256 "$FILE" | awk '{print $1}')
elif command -v sha256sum >/dev/null 2>&1; then
    SHA256=$(sha256sum "$FILE" | awk '{print $1}')
else
    echo "error: no sha256 tool found (shasum or sha256sum)" >&2
    exit 69
fi

# stat output differs across BSD and GNU; handle both.
if SIZE=$(stat -f%z "$FILE" 2>/dev/null); then
    : # BSD stat
else
    SIZE=$(stat -c%s "$FILE")
fi

ANALYST=$(id -un)
HOST=$(hostname)
WHEN_UTC=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

cat <<EOF
provenance:
  file: "$FILE"
  size_bytes: $SIZE
  sha256: "$SHA256"
  download_url: "$URL"
  analyst: "$ANALYST"
  host: "$HOST"
  captured_at_utc: "$WHEN_UTC"
EOF
