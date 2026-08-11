# Browser Extension Review

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Why extensions are their own category

Browser extensions execute inside the user's authenticated session, on every site the user visits, with whatever permissions the user grants at install time. A single extension with broad permissions can read every form field, every cookie, and every page the user opens. They are also commonly bought, sold, and silently updated by their publishers, which means a clean extension today can be a malicious extension next month after an ownership change.

Extensions historically slip past application allowlisting and TPRM. Treat them as in scope from the start.

---

## Default posture

- Default-deny via enterprise browser policy: [Chrome](https://support.google.com/chrome/a/answer/9296680), [Edge](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-manage-extensions-policies), [Firefox](https://support.mozilla.org/en-US/kb/customizing-firefox-using-policiesjson).
- Allowlist by **extension ID and pinned version** - never wildcard.
- inventory record per (extension ID, version).
- Reassess on every version change. Annual minimum.
- Deny `nativeMessaging` and remote-fetched code by default; require CISO approval to permit.

---

## Intake fields specific to extensions

In addition to the standard intake fields:

- Extension ID (32-character ID from the store URL).
- Store URL.
- Browser scope (Chrome, Edge, Firefox, Safari, all).
- Manifest version (V2 or V3 - V3 mandatory for new approvals on Chromium).
- Permissions requested (free-text from the store listing).
- Native host or external messaging required (Y/N).
- Sites the extension will operate on (if scoped).

---

## Step-by-step review

### Step 1 - Pull the extension

Two paths:

- **Store install in an isolated browser profile**, then copy the unpacked extension folder from the user data directory.
- **Direct download** of the `.crx` (Chromium) or `.xpi` (Firefox) using a tool like [crx-downloader](https://github.com/gentle-code/crx-downloader) or by constructing the Chrome Web Store URL pattern.

Capture: extension ID, version, file size, SHA-256 of the package.

### Step 2 - Manifest review

Open `manifest.json` and review:

- `manifest_version` - V3 expected on Chromium for new approvals.
- `permissions` and `host_permissions`.
- `content_scripts` - which sites and which scripts.
- `background` - service worker (V3) or background page (V2).
- `externally_connectable` - what other extensions or sites can talk to this one.
- `web_accessible_resources` - what pages can load extension assets.
- `update_url` - should be the official store unless the extension is private.

A reference helper that parses a manifest and emits a permission risk map: [`tools/extension-manifest-review.py`](tools/extension-manifest-review.py).

### Step 3 - Permission risk map

Flag and require justification for any of the following:

| Permission | Why it matters |
|---|---|
| `<all_urls>` | Read and modify every page the user visits |
| `cookies` | Read session cookies for any site in scope |
| `webRequest`, `webRequestBlocking` | Intercept or modify network requests |
| `debugger` | Attach the Chrome DevTools Protocol - full page control |
| `nativeMessaging` | Speak to a native binary on the host |
| `tabs` | Read tab metadata across the browser |
| `proxy` | Configure browser proxy settings |
| `clipboardRead` | Read the system clipboard |
| `management` | Enumerate and control other extensions |
| `scripting` (V3) with broad host patterns | Inject scripts into many sites |
| `downloads` | Trigger downloads to disk |
| `bookmarks`, `history`, `topSites` | Read browsing history surface |
| `storage` with `unlimitedStorage` | Indicates large-data exfiltration possible |

Reject anything that requests permissions disproportionate to its stated purpose (e.g., a "dictionary" extension requesting `<all_urls>` and `cookies`).

### Step 4 - JavaScript audit

Unzip the extension and search the bundled JS for:

- `eval(` and `new Function(` - dynamic code execution.
- `chrome.scripting.executeScript({code: ...})` - V3 dynamic injection.
- `fetch(` or `XMLHttpRequest` to any host that is not the vendor's documented backend - possible remote-fetched code or telemetry.
- Hard-coded bearer tokens, API keys, or webhook URLs.
- Obfuscated code (high entropy, non-ASCII identifiers, `_0x` minifier patterns).
- Imports from `chrome.runtime.connectNative` - host-binary contact.

### Step 5 - Sandbox detonation when warranted

If the extension uses `nativeMessaging`, fetches remote code, or shows obfuscation, escalate to T4 and run the host binary (and the extension's network interactions) through the approved sandbox. Manifest-only review is not enough at that point.

### Step 6 - Publisher and history check

- Publisher name in the store and on the publisher's website. Mismatch -> concern.
- Publisher's other extensions - has this account shipped suspicious extensions before?
- Ownership changes (Chrome Web Store does not always disclose ownership transfers; rely on third-party trackers and user reviews).
- Manifest update URL points to the official store, not a vendor-controlled URL (private extensions are an exception that requires CISO approval).
- Privacy policy URL - present and reviewed where the extension processes user content.

### Step 7 - Pin and allowlist

Pin to a specific version in the enterprise allowlist. The relevant policy keys:

- Chrome: [`ExtensionInstallForcelist`](https://chromeenterprise.google/policies/#ExtensionInstallForcelist) with the `;<update_url>` suffix and version pinning where feasible.
- Edge: same key (Edge respects Chrome enterprise policy).
- Firefox: `policies.json` `Extensions.Install`, `Extensions.Locked`, with version pinning via the manifest's installed version.
- Safari: managed via MDM extension allowlist.

Create the inventory record entry per (extension ID, version). Set the next reassessment date to the version-bump trigger.

---

## Reassessment on version change

Every version change re-runs the manifest review and the JS audit. Permissions can grow silently between versions. Pin the version in the allowlist; do not allow auto-update to silently roll the fleet to a new version.

---

## What about CRXcavator?

[CRXcavator](https://crxcavator.io/) was a free permission-scoring service from Cisco Duo. It was sunset in 2023. Treat references to it in older documentation as historical; the manifest review and JS audit described here cover the same ground.

[Spin.AI](https://spin.ai/) and [LayerX](https://layerxsecurity.com/) offer commercial extension management. They are useful at scale (thousands of users, many browsers); they are not required to start. Use the [purchase justification template](purchase-justification-template.md) before recommending procurement.

---

## What this catches that pure allowlisting does not

Default-deny by extension ID stops sideloads and unsanctioned installs. It does not stop a previously-approved extension from going bad after an ownership change or after a malicious update. The manifest review and JS audit, repeated on every version, are what catch that.
