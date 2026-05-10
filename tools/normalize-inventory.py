#!/usr/bin/env python3
"""
normalize-inventory.py - turn raw CSV exports into the canonical inventory schema.

Standard library only. Python 3.11+ (3.12+ recommended).

Supported source formats (declared by --source):
  crowdstrike   - Falcon Discover application inventory CSV
  mde           - Microsoft Defender for Endpoint Advanced Hunting export
                  (DeviceTvmSoftwareInventory)
  kace          - endpoint inventory tool (for example KACE) software inventory report
  lookout       - Lookout app inventory export
  intune        - Intune detected apps (CSV from console or Graph dump)
  entra         - Entra service principals export

Each source has a default column mapping; override with --map "src=dst,...".

Usage:
  ./normalize-inventory.py --source mde --in mde-export.csv --out canonical.csv
  ./normalize-inventory.py --source kace --in kace.csv --out canonical.csv
  ./normalize-inventory.py --source crowdstrike --in cs.csv --out canonical.csv \
      --map "Hostname=asset_name,Vendor=publisher"

The output schema is documented in inventory-reconciliation.md.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

_MIN_PY = (3, 11)

CANONICAL_COLUMNS = [
    "record_id", "source_system", "asset_id", "asset_name", "asset_owner",
    "platform", "publisher", "publisher_normalized", "product",
    "product_normalized", "version", "version_normalized", "hash_sha256",
    "install_path", "install_date", "last_seen", "category", "entra_app_id",
    "extension_id", "inventory_record_id", "tier_assigned", "triage_status", "disposition",
    "ticket_id",
]

DEFAULT_MAPS: dict[str, dict[str, str]] = {
    "crowdstrike": {
        "aid": "asset_id",
        "host_name": "asset_name",
        "vendor": "publisher",
        "product": "product",
        "version": "version",
        "installed_on": "install_date",
        "last_seen": "last_seen",
    },
    "mde": {
        "DeviceId": "asset_id",
        "DeviceName": "asset_name",
        "OSPlatform": "platform",
        "SoftwareVendor": "publisher",
        "SoftwareName": "product",
        "SoftwareVersion": "version",
    },
    "kace": {
        "machine_name": "asset_name",
        "assigned_user": "asset_owner",
        "publisher": "publisher",
        "display_name": "product",
        "display_version": "version",
        "install_date": "install_date",
    },
    "lookout": {
        "device_id": "asset_id",
        "user": "asset_owner",
        "os": "platform",
        "package_id": "extension_id",  # mobile package id reused as identifier
        "app_name": "product",
        "version": "version",
    },
    "intune": {
        "deviceId": "asset_id",
        "deviceName": "asset_name",
        "osPlatform": "platform",
        "publisher": "publisher",
        "displayName": "product",
        "version": "version",
    },
    "entra": {
        "id": "asset_id",
        "appId": "entra_app_id",
        "displayName": "product",
        "publisherName": "publisher",
        "servicePrincipalType": "category",
    },
}

PUBLISHER_SUFFIXES = [
    r"\s*,?\s*inc\.?$", r"\s*,?\s*llc\.?$", r"\s*,?\s*l\.l\.c\.?$",
    r"\s*corporation$", r"\s*corp\.?$", r"\s*gmbh$", r"\s*ltd\.?$",
    r"\s*limited$", r"\s*co\.\s*,?\s*ltd\.?$", r"\s*plc$", r"\s*ag$",
    r"\s*sa$", r"\s*s\.a\.?$",
]

PUBLISHER_ALIASES = {
    "microsoft corporation": "microsoft",
    "microsoft": "microsoft",
    "google llc": "google",
    "alphabet inc.": "google",
    "apple inc.": "apple",
    "amazon web services, inc.": "amazon",
}

PRODUCT_ARCH_SUFFIX = re.compile(r"\s*\((x64|x86|arm64|amd64)\)\s*$", re.IGNORECASE)
SEMVER_RE = re.compile(r"\b(\d+\.\d+(?:\.\d+){0,2})")


def normalize_publisher(value: str) -> str:
    if not value:
        return ""
    v = value.strip().lower()
    if v in PUBLISHER_ALIASES:
        return PUBLISHER_ALIASES[v]
    for pattern in PUBLISHER_SUFFIXES:
        v = re.sub(pattern, "", v, flags=re.IGNORECASE)
    return v.strip()


def normalize_product(value: str) -> str:
    if not value:
        return ""
    v = PRODUCT_ARCH_SUFFIX.sub("", value).strip().lower()
    return v


def normalize_version(value: str) -> str:
    if not value:
        return ""
    m = SEMVER_RE.search(value)
    return m.group(1) if m else value.strip()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Normalize inventory CSVs into canonical schema")
    p.add_argument("--source", required=True, choices=sorted(DEFAULT_MAPS.keys()))
    p.add_argument("--in", dest="infile", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--map", default="",
                   help='extra column overrides as "src=dst,src=dst"')
    p.add_argument("--category", default="",
                   help="default category if source does not provide one")
    return p.parse_args()


def merge_map(source: str, override: str) -> dict[str, str]:
    out = dict(DEFAULT_MAPS[source])
    if override:
        for pair in override.split(","):
            if "=" in pair:
                src, dst = pair.split("=", 1)
                out[src.strip()] = dst.strip()
    return out


def main() -> int:
    if sys.version_info < _MIN_PY:
        print(
            f"error: Python {_MIN_PY[0]}.{_MIN_PY[1]}+ required (this is {sys.version.split()[0]})",
            file=sys.stderr,
        )
        return 2
    args = parse_args()
    column_map = merge_map(args.source, args.map)
    now_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")

    in_path = Path(args.infile)
    out_path = Path(args.out)

    rows_out: list[dict[str, str]] = []
    with in_path.open(newline="", encoding="utf-8-sig", errors="replace") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            mapped: dict[str, str] = {c: "" for c in CANONICAL_COLUMNS}
            mapped["record_id"]    = str(uuid.uuid4())
            mapped["source_system"] = args.source
            mapped["last_seen"]    = mapped["last_seen"] or now_utc
            mapped["category"]     = args.category or mapped["category"]

            for src_col, dst_col in column_map.items():
                if src_col in row and dst_col in mapped:
                    mapped[dst_col] = (row.get(src_col) or "").strip()

            mapped["publisher_normalized"] = normalize_publisher(mapped.get("publisher", ""))
            mapped["product_normalized"]   = normalize_product(mapped.get("product", ""))
            mapped["version_normalized"]   = normalize_version(mapped.get("version", ""))

            rows_out.append(mapped)

    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CANONICAL_COLUMNS)
        writer.writeheader()
        writer.writerows(rows_out)

    print(f"normalized {len(rows_out)} rows -> {out_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
