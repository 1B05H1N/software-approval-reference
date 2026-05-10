#!/usr/bin/env python3
"""
review-package.py - one-shot IS triage bundle for EXE, MSI, or browser extension.

Runs local steps (hash, optional Windows Authenticode) and optional external
lookups (KEV/NVD, VirusTotal by hash only). Does not upload binaries to VT.

Requirements:
  - Python 3.11+ (3.12 or newer recommended; 3.9 is end-of-life)
  - On Windows: PowerShell for verify-signing.ps1 (Authenticode)
  - Optional env: NVD_API_KEY, VIRUSTOTAL_API_KEY (see env.example)

Usage:
  ./review-package.py --path ./setup.msi --vendor "Galley-La Company" --product "Shipwright Patch" --version "1.2.3"
  ./review-package.py --path ./app.exe --vendor "Speedwagon Foundation" --product "Surveyor Console" --version "4.0" --out ./out
  ./review-package.py --path ./ext.zip --type extension --out ./out
  ./review-package.py --path ./unpacked-ext/ --type extension

Outputs under --out (default: ./review-out-<timestamp>):
  - provenance.json
  - signing.json (Windows only when verify-signing.ps1 succeeds)
  - kev-nvd.json
  - virustotal.json (only if VIRUSTOTAL_API_KEY set and not --no-vt)
  - extension-review.json (extension type only)
  - SUMMARY.md
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_MIN_PY = (3, 11)


def load_env_file(path: Path) -> None:
    """Load KEY=VALUE lines into os.environ if not already set. No dependencies."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_type(path: Path) -> str:
    suf = path.suffix.lower()
    if path.is_dir():
        return "extension"
    if suf in {".exe", ".msi", ".dll", ".sys"}:
        return "windows_binary"
    if suf in {".zip", ".crx", ".xpi"}:
        return "extension"
    return "windows_binary"


def run_subprocess(
    cmd: list[str],
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
) -> tuple[int, str, str]:
    p = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    return p.returncode, p.stdout or "", p.stderr or ""


def run_kev_nvd(
    tools_dir: Path,
    vendor: str | None,
    product: str | None,
    version: str | None,
    nvd_key: str | None,
) -> dict:
    if not product:
        return {"skipped": True, "reason": "no --product for KEV/NVD lookup"}
    cmd = [
        sys.executable,
        str(tools_dir / "kev-nvd-lookup.py"),
        "--product",
        product,
        "--json",
    ]
    if vendor:
        cmd.extend(["--vendor", vendor])
    if version:
        cmd.extend(["--version", version])
    child_env = {**os.environ, **({"NVD_API_KEY": nvd_key} if nvd_key else {})}
    code, out, err = run_subprocess(cmd, env=child_env)
    if code != 0:
        return {"error": True, "exit_code": code, "stderr": err[:2000], "stdout": out[:2000]}
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return {"error": True, "parse_error": True, "raw": out[:4000]}


def run_virustotal(tools_dir: Path, sha256: str, api_key: str | None) -> dict:
    if not api_key:
        return {"skipped": True, "reason": "VIRUSTOTAL_API_KEY not set"}
    child_env = {**os.environ, "VIRUSTOTAL_API_KEY": api_key}
    cmd = [
        sys.executable,
        str(tools_dir / "virustotal-lookup.py"),
        "--json",
        sha256,
    ]
    code, out, err = run_subprocess(cmd, env=child_env)
    if code != 0:
        return {"error": True, "exit_code": code, "stderr": err[:2000], "stdout": out[:2000]}
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return {"error": True, "parse_error": True, "raw": out[:4000]}


def run_extension_review(tools_dir: Path, ext_path: Path) -> dict:
    cmd = [sys.executable, str(tools_dir / "extension-manifest-review.py"), "--json", str(ext_path)]
    code, out, err = run_subprocess(cmd)
    if code != 0:
        return {"error": True, "exit_code": code, "stderr": err[:2000], "stdout": out[:2000]}
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return {"error": True, "parse_error": True, "raw": out[:4000]}


def run_windows_signing(tools_dir: Path, target: Path) -> dict:
    if platform.system() != "Windows":
        return {
            "skipped": True,
            "reason": "Authenticode verification requires Windows (use review-package.ps1 or a Windows VM).",
        }
    ps1 = tools_dir / "verify-signing.ps1"
    cmd = [
        "powershell.exe",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(ps1),
        "-Path",
        str(target.resolve()),
    ]
    code, out, err = run_subprocess(cmd)
    result: dict = {"exit_code": code, "stdout": out, "stderr": err}
    if code == 0 and out.strip():
        result["yaml_snippet"] = out[:8000]
    return result


def write_summary(
    out_dir: Path,
    path: Path,
    artifact_type: str,
    sha256: str,
    provenance: dict,
    signing: dict,
    kev_nvd: dict,
    vt: dict,
    ext: dict | None,
) -> None:
    lines = [
        "# Package review summary",
        "",
        f"- Generated: {datetime.now(timezone.utc).isoformat()}",
        f"- Host: {platform.node()} ({platform.system()} {platform.release()})",
        f"- Artifact: `{path}`",
        f"- Detected type: **{artifact_type}**",
        f"- SHA-256: `{sha256}`",
        "",
        "## Files written",
        "",
        "- `provenance.json`",
        "- `signing.json`",
        "- `kev-nvd.json`",
        "- `virustotal.json`",
    ]
    if ext is not None:
        lines.append("- `extension-review.json`")
    lines.extend(
        [
            "",
            "## Next steps (manual)",
            "",
            "1. Attach `SUMMARY.md` and JSON artifacts to your IS ticket.",
            "2. Run CrowdStrike Falcon Sandbox (or approved sandbox) and add PDFs.",
            "3. If VT returned `not_found`, that is normal for new or internal builds.",
            "4. Confirm Legal allows use of VirusTotal before relying on VT in regulated environments.",
            "",
        ]
    )
    (out_dir / "SUMMARY.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    if sys.version_info < _MIN_PY:
        print(
            f"error: Python {_MIN_PY[0]}.{_MIN_PY[1]}+ required (this is {sys.version.split()[0]})",
            file=sys.stderr,
        )
        return 2
    tools_dir = Path(__file__).resolve().parent
    load_env_file(tools_dir / ".env")

    p = argparse.ArgumentParser(description="IS triage bundle for EXE/MSI/extension")
    p.add_argument("--path", required=True, help="Path to .exe, .msi, extension zip/crx, or unpacked dir")
    p.add_argument("--type", choices=["auto", "windows_binary", "extension"], default="auto")
    p.add_argument("--vendor", help="Vendor for KEV filter / record")
    p.add_argument("--product", help="Product name for NVD/KEV keyword search")
    p.add_argument("--version", help="Version string for NVD")
    p.add_argument("--out", help="Output directory (default: ./review-out-UTC)")
    p.add_argument("--no-vt", action="store_true", help="skip VirusTotal lookup")
    p.add_argument("--no-signing", action="store_true", help="skip Windows Authenticode step")
    args = p.parse_args()

    path = Path(args.path).expanduser().resolve()
    if not path.exists():
        print(f"error: path not found: {path}", file=sys.stderr)
        return 66

    if args.type == "auto":
        artifact_type = detect_type(path)
    else:
        artifact_type = args.type

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = Path(args.out) if args.out else Path.cwd() / f"review-out-{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    nvd_key = os.environ.get("NVD_API_KEY", "")
    vt_key = os.environ.get("VIRUSTOTAL_API_KEY", "")

    provenance: dict = {
        "path": str(path),
        "artifact_type": artifact_type,
        "size_bytes": path.stat().st_size if path.is_file() else None,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    }

    ext_review: dict | None = None
    sha256 = ""

    if artifact_type == "extension":
        ext_review = run_extension_review(tools_dir, path)
        (out_dir / "extension-review.json").write_text(
            json.dumps(ext_review, indent=2), encoding="utf-8"
        )
        if path.is_file():
            sha256 = sha256_file(path)
            provenance["sha256"] = sha256
        else:
            provenance["sha256"] = None
            provenance["note"] = "Unpacked directory - hash N/A at package level; hash specific files if needed."
    else:
        if not path.is_file():
            print("error: windows_binary expects a file", file=sys.stderr)
            return 64
        sha256 = sha256_file(path)
        provenance["sha256"] = sha256

    (out_dir / "provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")

    signing: dict = {}
    if artifact_type == "windows_binary" and not args.no_signing:
        signing = run_windows_signing(tools_dir, path)
    elif artifact_type == "windows_binary":
        signing = {"skipped": True, "reason": "--no-signing"}
    else:
        signing = {"skipped": True, "reason": "not applicable for extension workflow"}

    (out_dir / "signing.json").write_text(json.dumps(signing, indent=2), encoding="utf-8")

    kev_nvd = run_kev_nvd(tools_dir, args.vendor, args.product, args.version, nvd_key or None)
    (out_dir / "kev-nvd.json").write_text(json.dumps(kev_nvd, indent=2), encoding="utf-8")

    vt: dict = {"skipped": True, "reason": "disabled"}
    if artifact_type == "windows_binary" and sha256 and not args.no_vt:
        vt = run_virustotal(tools_dir, sha256, vt_key or None)
    elif artifact_type == "extension" and sha256 and not args.no_vt:
        vt = run_virustotal(tools_dir, sha256, vt_key or None)
    elif args.no_vt:
        vt = {"skipped": True, "reason": "--no-vt"}
    else:
        vt = {"skipped": True, "reason": "no file hash computed"}

    (out_dir / "virustotal.json").write_text(json.dumps(vt, indent=2), encoding="utf-8")

    write_summary(out_dir, path, artifact_type, sha256 or "(see extension-review.json)", provenance, signing, kev_nvd, vt, ext_review)

    print(f"Wrote bundle under: {out_dir.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
