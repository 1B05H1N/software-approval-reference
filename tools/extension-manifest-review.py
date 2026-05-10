#!/usr/bin/env python3
"""
extension-manifest-review.py - browser extension permission risk map and JS audit.

Standard library only. Python 3.11+ (3.12+ recommended).

Usage:
  ./extension-manifest-review.py /path/to/extension/dir
  ./extension-manifest-review.py /path/to/extension.crx   (treat as zip)
  ./extension-manifest-review.py /path/to/extension.zip

Output is JSON. Findings are conservative by design; the reviewer is the final judge.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

_MIN_PY = (3, 11)

# Permissions whose presence requires explicit business justification.
HIGH_RISK_PERMISSIONS = {
    "<all_urls>": "Read and modify every page the user visits",
    "tabs": "Enumerate tab metadata across the browser",
    "cookies": "Read session cookies for any host in scope",
    "webRequest": "Intercept network requests",
    "webRequestBlocking": "Block or modify network requests",
    "debugger": "Attach the Chrome DevTools Protocol - full page control",
    "nativeMessaging": "Speak to a native binary on the host",
    "proxy": "Configure browser proxy settings",
    "clipboardRead": "Read the system clipboard",
    "management": "Enumerate and control other extensions",
    "downloads": "Trigger downloads to disk",
    "bookmarks": "Read browser bookmarks",
    "history": "Read browsing history",
    "topSites": "Read top-visited sites surface",
    "scripting": "Inject scripts into pages (V3) - scope by host_permissions",
    "unlimitedStorage": "Allows large local storage; can indicate exfil staging",
}

# Patterns that warrant a closer JS audit.
JS_PATTERNS = {
    "eval_call":            re.compile(r"\beval\s*\("),
    "new_function":         re.compile(r"\bnew\s+Function\s*\("),
    "executeScript_code":   re.compile(r"chrome\.scripting\.executeScript\s*\(\s*\{[^}]*code\s*:", re.DOTALL),
    "execute_script_v2":    re.compile(r"chrome\.tabs\.executeScript"),
    "fetch_remote":         re.compile(r"\bfetch\s*\(\s*['\"]https?://"),
    "xhr_remote":           re.compile(r"new\s+XMLHttpRequest"),
    "connect_native":       re.compile(r"chrome\.runtime\.connectNative"),
    "import_script":        re.compile(r"importScripts\s*\("),
    "set_innerHTML":        re.compile(r"\.innerHTML\s*="),
    "obfuscated_minifier":  re.compile(r"_0x[0-9a-fA-F]{2,}"),
}

JS_EXTENSIONS = {".js", ".mjs", ".cjs"}


def _read_manifest(root: Path) -> dict[str, Any]:
    p = root / "manifest.json"
    if not p.exists():
        raise SystemExit(f"manifest.json not found under {root}")
    with p.open("rb") as fh:
        return json.loads(fh.read().decode("utf-8", errors="replace"))


def _iter_js_files(root: Path):
    """Walk without following symlinks (avoids traversal out of root via symlink)."""
    root = root.resolve()
    stack = [root]
    while stack:
        d = stack.pop()
        try:
            with os.scandir(d) as it:
                for ent in it:
                    if ent.is_symlink():
                        continue
                    p = Path(ent)
                    if ent.is_dir(follow_symlinks=False):
                        stack.append(p)
                    elif (
                        ent.is_file(follow_symlinks=False)
                        and p.suffix.lower() in JS_EXTENSIONS
                    ):
                        yield p
        except OSError:
            continue


def _scan_js(root: Path) -> dict[str, list[dict[str, Any]]]:
    findings: dict[str, list[dict[str, Any]]] = {k: [] for k in JS_PATTERNS}
    root = root.resolve()
    for path in _iter_js_files(root):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = str(path.relative_to(root))
        for name, pattern in JS_PATTERNS.items():
            for m in pattern.finditer(text):
                line_no = text.count("\n", 0, m.start()) + 1
                findings[name].append({
                    "file": rel,
                    "line": line_no,
                    "snippet": text[max(0, m.start() - 40): m.end() + 40].replace("\n", " "),
                })
                if len(findings[name]) >= 25:
                    break
    return findings


def _safe_extract_zip(archive: Path) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="ext-review-"))
    dest = tmp.resolve()
    with zipfile.ZipFile(archive, "r") as zf:
        for info in zf.infolist():
            name = info.filename.replace("\\", "/")
            pn = PurePosixPath(name)
            if pn.is_absolute() or ".." in pn.parts:
                raise SystemExit(f"refusing unsafe zip member path: {info.filename!r}")
            out = (dest / name).resolve()
            try:
                out.relative_to(dest)
            except ValueError:
                raise SystemExit(f"refusing zip path outside extract dir: {name!r}") from None
        zf.extractall(dest)
    return tmp


def _resolve_extension_root(base: Path) -> Path:
    """manifest.json at base, or exactly one subfolder containing manifest.json."""
    if (base / "manifest.json").is_file():
        return base
    subdirs = [p for p in base.iterdir() if p.is_dir()]
    if len(subdirs) == 1 and (subdirs[0] / "manifest.json").is_file():
        return subdirs[0]
    raise SystemExit(
        f"manifest.json not found at root of {base} or under a single top-level folder"
    )


def _emit(payload: dict[str, Any]) -> None:
    json.dump(payload, sys.stdout, indent=2, default=str)
    print()


def main() -> int:
    if sys.version_info < _MIN_PY:
        print(
            f"error: Python {_MIN_PY[0]}.{_MIN_PY[1]}+ required (this is {sys.version.split()[0]})",
            file=sys.stderr,
        )
        return 2
    p = argparse.ArgumentParser(description="Browser extension manifest review")
    p.add_argument("target", help="path to unpacked extension directory or .crx / .zip")
    p.add_argument("--json", action="store_true", default=True,
                   help="(default) emit JSON; YAML emitter is omitted to keep deps zero")
    args = p.parse_args()

    target = Path(args.target).expanduser().resolve()
    if not target.exists():
        raise SystemExit(f"target not found: {target}")

    if target.is_file():
        if target.suffix.lower() not in {".crx", ".zip", ".xpi"}:
            raise SystemExit("file must be .crx / .zip / .xpi")
        extracted = _safe_extract_zip(target)
        root = _resolve_extension_root(extracted)
    else:
        root = _resolve_extension_root(target)

    manifest = _read_manifest(root)
    perms = list(manifest.get("permissions") or [])
    host_perms = list(manifest.get("host_permissions") or [])
    optional_perms = list(manifest.get("optional_permissions") or [])
    declared = set(perms + host_perms + optional_perms)

    permission_findings = []
    for p_name, why in HIGH_RISK_PERMISSIONS.items():
        if p_name in declared or any(p_name in str(x) for x in host_perms):
            permission_findings.append({
                "permission": p_name, "concern": why,
            })

    js_findings = _scan_js(root)

    payload = {
        "target": str(target),
        "manifest": {
            "name": manifest.get("name"),
            "version": manifest.get("version"),
            "manifest_version": manifest.get("manifest_version"),
            "description": manifest.get("description"),
            "background": manifest.get("background"),
            "content_scripts_count": len(manifest.get("content_scripts") or []),
            "externally_connectable": manifest.get("externally_connectable"),
            "web_accessible_resources_count": len(manifest.get("web_accessible_resources") or []),
            "update_url": manifest.get("update_url"),
            "permissions": perms,
            "optional_permissions": optional_perms,
            "host_permissions": host_perms,
        },
        "high_risk_permissions": permission_findings,
        "js_audit": {k: v for k, v in js_findings.items() if v},
        "summary": {
            "high_risk_permission_count": len(permission_findings),
            "js_findings_categories": [k for k, v in js_findings.items() if v],
            "manifest_v3": manifest.get("manifest_version") == 3,
        },
    }

    _emit(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
