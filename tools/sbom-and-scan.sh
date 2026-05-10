#!/usr/bin/env bash
# sbom-and-scan.sh - generate an SBOM and scan it with multiple OSS scanners.
#
# Wraps Syft (SBOM), Grype (CVE scan), Trivy (CVE scan), and OSV-Scanner.
# Each scanner uses a different feed; running them together reduces single-feed
# blind spots.
#
# Usage:
#   ./sbom-and-scan.sh <artifact> [output-dir]
#
# Where <artifact> can be:
#   - a path to an installer / archive / directory
#   - a container image reference (e.g., docker.io/library/nginx:1.27)
#
# Output-dir defaults to ./sbom-out-<timestamp>.

set -euo pipefail

ARTIFACT="${1:-}"
OUT="${2:-./sbom-out-$(date -u +%Y%m%dT%H%M%SZ)}"

if [ -z "$ARTIFACT" ]; then
    echo "usage: $0 <artifact-or-image> [output-dir]" >&2
    exit 64
fi

mkdir -p "$OUT"
cd "$OUT"

require() {
    if ! command -v "$1" >/dev/null 2>&1; then
        echo "warn: $1 not found on PATH; skipping $1 step" >&2
        return 1
    fi
    return 0
}

echo "[1/4] Syft - generate SBOM (CycloneDX + SPDX)"
if require syft; then
    syft "$ARTIFACT" -o cyclonedx-json="sbom.cdx.json" \
                     -o spdx-json="sbom.spdx.json" \
                     -o table="sbom.table.txt" || true
fi

echo "[2/4] Grype - scan SBOM for CVEs"
if require grype; then
    if [ -f "sbom.cdx.json" ]; then
        grype "sbom:sbom.cdx.json" -o table > grype.table.txt || true
        grype "sbom:sbom.cdx.json" -o json  > grype.json       || true
    else
        grype "$ARTIFACT" -o table > grype.table.txt || true
        grype "$ARTIFACT" -o json  > grype.json       || true
    fi
fi

echo "[3/4] Trivy - scan artifact"
if require trivy; then
    # filesystem scan when artifact is a directory; image scan otherwise.
    if [ -d "$ARTIFACT" ]; then
        trivy fs --quiet --format table "$ARTIFACT" > trivy.table.txt || true
        trivy fs --quiet --format json  "$ARTIFACT" > trivy.json      || true
    else
        # image / file detection - trivy handles both
        trivy image --quiet --format table "$ARTIFACT" > trivy.table.txt 2>/dev/null \
            || trivy fs   --quiet --format table "$ARTIFACT" > trivy.table.txt || true
        trivy image --quiet --format json  "$ARTIFACT" > trivy.json 2>/dev/null \
            || trivy fs   --quiet --format json  "$ARTIFACT" > trivy.json || true
    fi
fi

echo "[4/4] OSV-Scanner - scan SBOM"
if require osv-scanner && [ -f "sbom.cdx.json" ]; then
    osv-scanner scan --sbom sbom.cdx.json --format table > osv.table.txt || true
    osv-scanner scan --sbom sbom.cdx.json --format json  > osv.json      || true
fi

cat > summary.md <<EOF
# SBOM and Scan Summary

- Artifact: \`$ARTIFACT\`
- Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ)
- Output: \`$(pwd)\`

## Files

- \`sbom.cdx.json\` - CycloneDX SBOM
- \`sbom.spdx.json\` - SPDX SBOM
- \`sbom.table.txt\` - Syft table view
- \`grype.json\` / \`grype.table.txt\` - Grype findings
- \`trivy.json\` / \`trivy.table.txt\` - Trivy findings
- \`osv.json\` / \`osv.table.txt\` - OSV-Scanner findings

## Reviewer notes

- Cross-reference KEV findings: see kev-nvd-lookup.py.
- Document any artifact format that Syft could not parse - that
  is itself a finding (no SBOM = reduced visibility).
EOF

echo "done - see $(pwd)/summary.md"
