#!/usr/bin/env python3
"""
virustotal-lookup.py - fetch VirusTotal file report by SHA-256 (no upload).

Uses GET https://www.virustotal.com/api/v3/files/{hash} per VT API v3.
Requires VIRUSTOTAL_API_KEY in the environment or --api-key.

This does not upload your binary. It only queries the hash. If VT has never
seen the file, the API returns 404 and this script reports that clearly.

Legal / procurement: confirm your org may use VirusTotal before enabling.

Standard library only. Python 3.11+ (3.12+ recommended).

Prefer VIRUSTOTAL_API_KEY in the environment instead of --api-key so the key is
less likely to appear in process listings.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

_MIN_PY = (3, 11)
import urllib.error
import urllib.request

VT_URL = "https://www.virustotal.com/api/v3/files"
USER_AGENT = "software-approval-reference/1.0 virustotal-lookup"


def fetch_file_report(sha256: str, api_key: str, timeout: int = 60) -> dict:
    sha256 = sha256.strip().lower()
    if len(sha256) != 64 or any(c not in "0123456789abcdef" for c in sha256):
        raise ValueError("sha256 must be 64 hex characters")

    url = f"{VT_URL}/{sha256}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "x-apikey": api_key,
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code == 404:
            return {"_not_found": True, "http_status": 404, "detail": body[:500]}
        raise RuntimeError(f"HTTP {e.code}: {body[:800]}") from e


def summarize_report(raw: dict) -> dict:
    if raw.get("_not_found"):
        return {
            "status": "not_found",
            "message": "No report for this hash in VirusTotal (file may be unknown to VT).",
        }
    data = raw.get("data") or {}
    attrs = data.get("attributes") or {}
    stats = attrs.get("last_analysis_stats") or {}
    return {
        "status": "found",
        "meaningful_name": attrs.get("meaningful_name"),
        "first_submission_date": attrs.get("first_submission_date"),
        "last_analysis_date": attrs.get("last_analysis_date"),
        "last_analysis_stats": stats,
        "reputation": attrs.get("reputation"),
        "type_description": attrs.get("type_description"),
    }


def main() -> int:
    if sys.version_info < _MIN_PY:
        print(
            f"error: Python {_MIN_PY[0]}.{_MIN_PY[1]}+ required (this is {sys.version.split()[0]})",
            file=sys.stderr,
        )
        return 2
    p = argparse.ArgumentParser(description="VirusTotal file report by SHA-256 (no upload)")
    p.add_argument("sha256", help="SHA-256 hash (64 hex chars)")
    p.add_argument(
        "--api-key",
        default=os.environ.get("VIRUSTOTAL_API_KEY", ""),
        help="VT API key; prefer env VIRUSTOTAL_API_KEY to avoid argv exposure",
    )
    p.add_argument("--raw", action="store_true", help="print full API JSON (large)")
    p.add_argument("--json", action="store_true", help="print JSON summary (default)")
    args = p.parse_args()

    if not args.api_key:
        print(
            "error: no API key. Set VIRUSTOTAL_API_KEY or pass --api-key.",
            file=sys.stderr,
        )
        return 78

    try:
        raw = fetch_file_report(args.sha256, args.api_key)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.raw:
        json.dump(raw, sys.stdout, indent=2)
        print()
        return 0

    summary = summarize_report(raw)
    if args.json:
        json.dump(summary, sys.stdout, indent=2)
        print()
    else:
        for k, v in summary.items():
            print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
