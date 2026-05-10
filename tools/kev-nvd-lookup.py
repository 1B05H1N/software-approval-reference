#!/usr/bin/env python3
"""
kev-nvd-lookup.py - query CISA KEV and NIST NVD for a product or CPE.

Standard library only. No third-party dependencies. Python 3.11+ (3.12+ recommended).

KEV feed:  https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
NVD 2.0:   https://services.nvd.nist.gov/rest/json/cves/2.0

Usage:
  ./kev-nvd-lookup.py --product "log4j" --version "2.14.0"
  ./kev-nvd-lookup.py --cpe "cpe:2.3:a:apache:log4j:2.14.0:*:*:*:*:*:*:*"
  ./kev-nvd-lookup.py --product "openssl" --version "3.0.0" --json

Output is YAML by default; use --json for machine-readable.

Notes:
  - The NVD public API is rate-limited. Pass --api-key to use a key
    (https://nvd.nist.gov/developers/request-an-api-key) for higher
    quotas. Without a key, expect ~5 requests per 30s.
  - Submit nothing to this script that you would not paste into a
    support ticket. Product / version strings are not sensitive; do
    not modify the script to upload binaries or hashes to public
    services without Legal review.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from typing import Any, Iterable

_MIN_PY = (3, 11)

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
NVD_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
USER_AGENT = "software-approval-reference/1.0 kev-nvd-lookup"


def http_get_json(url: str, headers: dict[str, str] | None = None,
                  timeout: int = 30) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def kev_search(product: str | None, vendor: str | None) -> list[dict[str, Any]]:
    feed = http_get_json(KEV_URL)
    out: list[dict[str, Any]] = []
    needle_product = (product or "").lower().strip()
    needle_vendor  = (vendor or "").lower().strip()
    for v in feed.get("vulnerabilities", []):
        prod = (v.get("product") or "").lower()
        vend = (v.get("vendorProject") or "").lower()
        if needle_product and needle_product not in prod:
            continue
        if needle_vendor and needle_vendor not in vend:
            continue
        out.append({
            "cve_id":          v.get("cveID"),
            "vendor":          v.get("vendorProject"),
            "product":         v.get("product"),
            "vulnerability":   v.get("vulnerabilityName"),
            "date_added":      v.get("dateAdded"),
            "due_date":        v.get("dueDate"),
            "ransomware_use":  v.get("knownRansomwareCampaignUse"),
            "short_description": v.get("shortDescription"),
        })
    return out


def nvd_search(product: str | None, version: str | None,
               cpe: str | None, api_key: str | None,
               results_per_page: int = 50) -> list[dict[str, Any]]:
    headers = {"apiKey": api_key} if api_key else {}
    params: dict[str, str] = {"resultsPerPage": str(results_per_page)}
    if cpe:
        params["cpeName"] = cpe
    elif product:
        # Keyword search; NVD will match against descriptions and CPE.
        keyword = product if not version else f"{product} {version}"
        params["keywordSearch"] = keyword
    else:
        return []

    url = f"{NVD_URL}?{urllib.parse.urlencode(params)}"
    # Polite sleep to respect rate limit when no key is set.
    if not api_key:
        time.sleep(6)

    data = http_get_json(url, headers=headers, timeout=60)
    out: list[dict[str, Any]] = []
    for item in data.get("vulnerabilities", []):
        cve = item.get("cve", {})
        descs = cve.get("descriptions", [])
        en = next((d.get("value") for d in descs if d.get("lang") == "en"), "")
        metrics = cve.get("metrics", {})
        cvss31 = next(iter(metrics.get("cvssMetricV31", [])), None)
        score = (cvss31 or {}).get("cvssData", {}).get("baseScore")
        severity = (cvss31 or {}).get("cvssData", {}).get("baseSeverity")
        out.append({
            "cve_id":   cve.get("id"),
            "published": cve.get("published"),
            "modified":  cve.get("lastModified"),
            "score":     score,
            "severity":  severity,
            "summary":   en[:280],
        })
    return out


def emit_yaml(payload: dict[str, Any]) -> None:
    # Tiny inline YAML emitter sufficient for flat structures.
    def write_value(val: Any, indent: int) -> Iterable[str]:
        pad = "  " * indent
        if isinstance(val, list):
            if not val:
                yield f"{pad}[]"
                return
            for item in val:
                yield f"{pad}- "
                if isinstance(item, dict):
                    for k, v in item.items():
                        yield f'{pad}  {k}: {format_scalar(v)}'
                else:
                    yield f'{pad}  {format_scalar(item)}'
        elif isinstance(val, dict):
            for k, v in val.items():
                if isinstance(v, (list, dict)):
                    yield f"{pad}{k}:"
                    yield from write_value(v, indent + 1)
                else:
                    yield f"{pad}{k}: {format_scalar(v)}"
        else:
            yield f"{pad}{format_scalar(val)}"

    def format_scalar(v: Any) -> str:
        if v is None:
            return "null"
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, (int, float)):
            return str(v)
        s = str(v).replace('"', '\\"')
        return f'"{s}"'

    for line in write_value(payload, 0):
        print(line)


def main() -> int:
    if sys.version_info < _MIN_PY:
        print(
            f"error: Python {_MIN_PY[0]}.{_MIN_PY[1]}+ required (this is {sys.version.split()[0]})",
            file=sys.stderr,
        )
        return 2
    p = argparse.ArgumentParser(description="CISA KEV and NIST NVD lookup")
    p.add_argument("--product", help="product name (e.g., log4j)")
    p.add_argument("--vendor",  help="vendor name (KEV filter)")
    p.add_argument("--version", help="version string (used with --product)")
    p.add_argument("--cpe",     help="CPE 2.3 name (NVD only)")
    p.add_argument(
        "--api-key",
        default=os.environ.get("NVD_API_KEY"),
        help="NVD API key; prefer env NVD_API_KEY to avoid argv exposure (default: env)",
    )
    p.add_argument("--json", action="store_true", help="emit JSON instead of YAML")
    p.add_argument("--no-kev", action="store_true", help="skip KEV lookup")
    p.add_argument("--no-nvd", action="store_true", help="skip NVD lookup")
    args = p.parse_args()

    if not args.product and not args.cpe:
        p.error("--product or --cpe required")
        return 64

    out: dict[str, Any] = {
        "query": {"product": args.product, "vendor": args.vendor,
                  "version": args.version, "cpe": args.cpe},
        "kev": [],
        "nvd": [],
    }

    if not args.no_kev:
        try:
            out["kev"] = kev_search(args.product, args.vendor)
        except Exception as exc:
            out["kev_error"] = str(exc)

    if not args.no_nvd:
        try:
            out["nvd"] = nvd_search(args.product, args.version, args.cpe, args.api_key)
        except Exception as exc:
            out["nvd_error"] = str(exc)

    if args.json:
        json.dump(out, sys.stdout, indent=2)
        print()
    else:
        emit_yaml(out)

    return 0


if __name__ == "__main__":
    sys.exit(main())
