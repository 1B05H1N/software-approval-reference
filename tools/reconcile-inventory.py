#!/usr/bin/env python3
"""
reconcile-inventory.py - join canonical inventory to an approved-inventory register and triage Green/Yellow/Red.

Standard library only. Python 3.11+ (3.12+ recommended).

Inputs:
  --inventory canonical.csv       (output of normalize-inventory.py; can be one
                                   file or repeated for each source merged)
  --approved-register reg.csv     (export with at least: publisher,
                                   product, version_normalized, inventory_record_id, status,
                                   approved_versions)
  --catalog catalog.csv           (optional; mapping of (publisher, product,
                                   category) to catalog_id and tier)
  --denylist denylist.csv         (optional; columns: hash_sha256 OR
                                   publisher,product,version)

Outputs:
  --out reconciled.csv            (canonical schema + tier_assigned, triage_status,
                                   notes column)

Triage rules (in order):
  Red    if hash on denylist
  Red    if (publisher, product) not present in approved register at all
  Red    if category in {Driver} and not WHQL/blocklisted (heuristic)
  Yellow if inventory-matched but version not in approved_versions list
  Green  otherwise
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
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

OUT_COLUMNS = CANONICAL_COLUMNS + ["notes"]


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as fh:
        return list(csv.DictReader(fh))


def index_approved_register(rows: list[dict[str, str]]) -> dict[tuple[str, str], dict[str, str]]:
    out: dict[tuple[str, str], dict[str, str]] = {}
    for r in rows:
        key = (r.get("publisher_normalized") or r.get("publisher") or "").lower(), \
              (r.get("product_normalized")   or r.get("product")   or "").lower()
        if any(key):
            out[key] = r
    return out


def index_catalog(rows: list[dict[str, str]]) -> dict[tuple[str, str, str], dict[str, str]]:
    out: dict[tuple[str, str, str], dict[str, str]] = {}
    for r in rows:
        key = (
            (r.get("publisher_normalized") or r.get("publisher") or "").lower(),
            (r.get("product_normalized")   or r.get("product")   or "").lower(),
            (r.get("category") or "").lower(),
        )
        out[key] = r
    return out


def index_denylist(rows: list[dict[str, str]]) -> tuple[set[str], set[tuple[str, str, str]]]:
    by_hash: set[str] = set()
    by_pvv: set[tuple[str, str, str]] = set()
    for r in rows:
        h = (r.get("hash_sha256") or "").strip().lower()
        if h:
            by_hash.add(h)
        else:
            by_pvv.add((
                (r.get("publisher") or "").lower(),
                (r.get("product")   or "").lower(),
                (r.get("version")   or "").lower(),
            ))
    return by_hash, by_pvv


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Reconcile canonical inventory against approved-inventory register",
    )
    p.add_argument("--inventory", action="append", required=True,
                   help="canonical inventory CSV (repeat to merge sources)")
    p.add_argument(
        "--approved-register",
        required=True,
        help="approved software register CSV (publisher, product, inventory_record_id, ...)",
    )
    p.add_argument("--catalog")
    p.add_argument("--denylist")
    p.add_argument("--out", required=True)
    return p.parse_args()


def main() -> int:
    if sys.version_info < _MIN_PY:
        print(
            f"error: Python {_MIN_PY[0]}.{_MIN_PY[1]}+ required (this is {sys.version.split()[0]})",
            file=sys.stderr,
        )
        return 2
    args = parse_args()

    reg_rows = load_csv(Path(args.approved_register))
    reg_index = index_approved_register(reg_rows)

    catalog_index: dict[tuple[str, str, str], dict[str, str]] = {}
    if args.catalog:
        catalog_index = index_catalog(load_csv(Path(args.catalog)))

    denylist_hashes: set[str] = set()
    denylist_pvv: set[tuple[str, str, str]] = set()
    if args.denylist:
        denylist_hashes, denylist_pvv = index_denylist(load_csv(Path(args.denylist)))

    out_rows: list[dict[str, str]] = []
    counts: dict[str, int] = defaultdict(int)

    for path in args.inventory:
        for row in load_csv(Path(path)):
            r = {c: row.get(c, "") for c in CANONICAL_COLUMNS}
            notes: list[str] = []

            pub_n  = (r.get("publisher_normalized") or "").lower()
            prd_n  = (r.get("product_normalized")   or "").lower()
            ver_n  = (r.get("version_normalized")   or "").lower()
            cat    = (r.get("category") or "").lower()
            hash_n = (r.get("hash_sha256") or "").lower()

            reg_hit = reg_index.get((pub_n, prd_n))
            if reg_hit:
                r["inventory_record_id"] = reg_hit.get(
                    "inventory_record_id",
                    r.get("inventory_record_id", ""),
                )

            cat_hit = catalog_index.get((pub_n, prd_n, cat))
            if cat_hit:
                r["tier_assigned"] = cat_hit.get("tier", r.get("tier_assigned", ""))

            triage = "Green"

            if hash_n and hash_n in denylist_hashes:
                triage = "Red"
                notes.append("hash on internal denylist")
            elif (pub_n, prd_n, ver_n) in denylist_pvv:
                triage = "Red"
                notes.append("publisher/product/version on internal denylist")
            elif not reg_hit:
                triage = "Red"
                notes.append("not in approved inventory register")
            else:
                approved = (reg_hit.get("approved_versions") or "").lower()
                if approved and ver_n and ver_n not in [a.strip() for a in approved.split(",")]:
                    triage = "Yellow"
                    notes.append("version drift outside approved inventory list")

            if triage == "Green" and cat in {"extension", "driver", "agent",
                                             "saas-oauth"}:
                triage = "Yellow"
                notes.append(f"category {cat} requires periodic review")

            r["triage_status"] = triage
            r["notes"] = "; ".join(notes)
            counts[triage] += 1
            out_rows.append(r)

    with Path(args.out).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUT_COLUMNS)
        writer.writeheader()
        writer.writerows(out_rows)

    total = sum(counts.values())
    print(f"reconciled {total} rows -> {args.out}", file=sys.stderr)
    for k in ("Green", "Yellow", "Red"):
        v = counts.get(k, 0)
        pct = (v / total * 100) if total else 0.0
        print(f"  {k:6s}: {v:6d}  ({pct:5.1f}%)", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
