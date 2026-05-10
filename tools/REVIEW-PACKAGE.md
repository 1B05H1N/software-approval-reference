# Review package (EXE, MSI, browser extension)

> **Note:** Optional automation only. No warranty. Get local approval before running on sensitive hosts or before enabling third-party APIs. Full terms: [DISCLAIMER.md](../DISCLAIMER.md).

`review-package.py` builds a single output folder with hashes, optional Windows code signing, optional KEV/NVD and VirusTotal (hash-only) lookups, and optional browser extension manifest review. Use it as the mechanical first pass before human IS review - **after** you adapt the workflow to your org.

Example `--vendor` / `--product` strings below are **placeholders** (understated nods to fiction, not real publishers).

## Prerequisites

- **Python 3.11+** on PATH (`python3` or `python`). **3.12 or newer is recommended** (older CPython releases are unsupported by the Python project on a predictable schedule).
- **Linux and macOS**: full support for hashing, KEV/NVD, optional VT, and extension review. **Windows**: same, plus optional Authenticode via `verify-signing.ps1` when you run the bundle on Windows.
- **Windows wrappers**: `review-package.ps1` tries `python3`, then `python`, then the `py` launcher with `-3`.
- **Bash wrapper**: `review-package.sh` tries `python3`, then `python`.
- **Windows binaries (EXE, MSI, DLL, SYS)**: Authenticode verification runs only on Windows when `verify-signing.ps1` can run (`signtool` or `Get-AuthenticodeSignature`).
- **Browser extensions**: path to an unpacked folder, or a `.zip` / `.crx` / `.xpi` archive. Extraction rejects zip-slip paths. The tool finds `manifest.json` at the archive root **or** under a single top-level folder inside the zip (common when you zip a folder).

## Optional API keys (stub via env)

1. Copy [`env.example`](env.example) to **`tools/.env`** (same directory as the scripts).
2. Fill keys your org allows. Empty values are fine; optional steps are skipped.
3. Prefer **environment variables** over passing secrets on the command line. The orchestrator passes keys to child scripts via the process environment, not `ps` argv.

| Variable | Used for | Notes |
|----------|----------|--------|
| `NVD_API_KEY` | NIST NVD API | Recommended for quota; see [NVD API key](https://nvd.nist.gov/developers/request-an-api-key). |
| `VIRUSTOTAL_API_KEY` | VirusTotal v3 file report **by SHA-256 only** | No file upload. Route through Legal if needed. |

`tools/.env` is listed in `tools/.gitignore` so it is not committed by default.

## How to run

From anywhere, pass absolute or relative paths to the artifact.

**Python**

```bash
python3 tools/review-package.py --path /path/to/setup.msi \
  --vendor "Galley-La Company" --product "Shipwright Patch" --version "1.2.3"
```

**Bash** (loads `tools/.env` if present)

```bash
./tools/review-package.sh --path ./MyApp.exe --vendor "Sunset Forest Trust" --product "Boundary Index" --version "2.0"
```

**PowerShell** (loads `tools/.env` if present)

```powershell
.\tools\review-package.ps1 -Path .\extension.zip -Type extension -Product "MyExt" -Version "1.0"
```

### Common flags

- `--type extension` | `windows_binary` - Override auto-detection.
- `--out ./my-review` - Output directory (default: `./review-out-<UTC timestamp>`).
- `--no-vt` - Skip VirusTotal even if `VIRUSTOTAL_API_KEY` is set.

## Outputs

Written under `--out`:

| File | Content |
|------|---------|
| `provenance.json` | Path, SHA-256, size, detected type, timestamps |
| `signing.json` | Authenticode summary (Windows, when verification runs) |
| `kev-nvd.json` | Subprocess output from `kev-nvd-lookup.py` |
| `virustotal.json` | VT file report by hash (if key present and not `--no-vt`) |
| `extension-review.json` | Manifest permissions + JS pattern scan (extension only) |
| `SUMMARY.md` | Short human-readable rollup |

## Standalone pieces

- `virustotal-lookup.py` - VT hash lookup only.
- `kev-nvd-lookup.py` - KEV + NVD (same as invoked by the orchestrator).
- `extension-manifest-review.py` - Extension-only review (also used internally).

## Legal and data handling

- KEV/NVD are public metadata queries.
- VirusTotal uses **hash-only** lookup; binaries are not uploaded by these scripts. If you change that behavior, get approval first.

## Further reading

- [Cryptography and integrity](../cryptography-and-integrity.md) - hashes, TLS, signing, key handling.
