# Driver and Kernel-Mode Review

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Why drivers are their own category

A user-mode application that misbehaves can be killed. A driver loaded into the kernel that misbehaves takes the box with it - and historically takes the data the box can reach. The same Bring-Your-Own-Vulnerable-Driver pattern that operators use to disable EDR is available to anyone who installs a poorly chosen driver.

Drivers also load on every boot and run with maximum privilege. Treat them as the highest-friction approval class.

---

## Default posture

- All third-party drivers in scope, including peripheral, security, virtualization, filter, and storage drivers.
- T4 minimum.
- CISO approval mandatory.
- Microsoft Vulnerable Driver Blocklist enforced in policy and on endpoints.
- HVCI / Memory Integrity enabled fleet-wide on supported Windows endpoints.
- Reassess on every version change.

---

## Intake fields specific to drivers

In addition to the standard intake fields:

- Driver type (PnP, filesystem filter, network filter, miniport, kernel-mode service, etc.).
- WHQL signed (Y/N).
- Vendor's driver release notes URL.
- HVCI compatibility claim from vendor (Y/N).
- Bundle context - standalone install or bundled with an application.

---

## Step-by-step review

### Step 1 - Provenance and signing

1. Verify the source is the vendor's official channel.
2. Compute SHA-256.
3. WHQL verification: confirm the signing chain terminates at a Microsoft Windows Hardware Compatibility Publisher certificate, not a generic vendor-signed cert. WHQL is the only signing class that survives default Windows driver-load policy on modern installs.
4. Capture: subject CN, issuer CN, serial, thumbprint, validity, EV.
5. If the driver is signed only with a vendor cert (no WHQL), it will fail to load on default Windows 11 - that is itself a flag, but a real one if the vendor relies on a workaround.

### Step 2 - Cross-check published vulnerable-driver lists

- [Microsoft Vulnerable Driver Blocklist](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/microsoft-recommended-driver-block-rules) - published as a list of file names, hashes, and rules. Cross-check by file name and by signing thumbprint.
- [LOLDrivers](https://www.loldrivers.io/) - community catalog of drivers known to be abused by attackers. Cross-check by hash and signing identity.
- The vendor's own CVE history - has this vendor's drivers had elevation-of-privilege CVEs in the past 24 months?

If the driver appears on either list, the request is denied. Period.

### Step 3 - HVCI and memory integrity compatibility

Test in a lab VM:

1. Enable HVCI / Memory Integrity in Windows Security -> Device Security -> Core Isolation.
2. Install the driver.
3. Boot the VM and confirm:
   - The driver loads.
   - Memory Integrity reports no incompatibilities.
   - Event Viewer shows no Code Integrity (event source `CodeIntegrity`) errors related to the driver.
4. If HVCI cannot be enabled with the driver loaded, the driver is HVCI-incompatible. Either deny or require CISO sign-off plus a documented compensating control plan.

### Step 4 - IOCTL surface review (when triggered)

For T4 review, especially if the driver exposes IOCTL handlers that callers can reach from user mode:

- Open the driver in Ghidra.
- Locate `DriverEntry`, `IRP_MJ_DEVICE_CONTROL` dispatch routine, and the IOCTL switch table.
- For each IOCTL code, identify the operation, the parameter validation, and whether user-supplied addresses are dereferenced without `ProbeForRead` / `ProbeForWrite`.
- Look for arbitrary read / arbitrary write / arbitrary MSR access primitives - these are the patterns abused by BYOVD.

This is the most expensive step in the runbook. Do not trigger lightly; do not skip when triggered.

### Step 5 - Dynamic behavior in lab

- Install in the lab VM. Reboot.
- Capture: services created, registry keys created, files deployed under `\Windows\System32\drivers`.
- Run the application that needs the driver and capture the IOCTL traffic with [WinDbg](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/) or [DriverMon (Sysinternals legacy)](https://learn.microsoft.com/en-us/sysinternals/) equivalents.
- Confirm the driver does not load earlier than its declared start type or escalate privilege beyond what the documentation describes.

### Step 6 - Update channel and lifecycle

- How are updates delivered? Vendor installer? Windows Update? Vendor-managed agent?
- Is the driver still supported by the vendor for the OS versions in your fleet?
- If updates push silently, you need a TPRM contract clause that requires advance notice - without it, the vendor can roll a new kernel driver to your fleet without review.

### Step 7 - Approval

- Verdict: Approve / Approve with conditions / Deny.
- Conditions are typically: pinned version in allowlist, post-deploy monitoring for the IOCTL surface, scheduled re-test on every vendor release.
- Approver: CISO.
- inventory record: per (vendor, product, version, hash, signing thumbprint).

---

## Reassessment

- Every version change.
- On any update to the Microsoft Vulnerable Driver Blocklist that affects the vendor or signing identity.
- On any LOLDrivers update that affects the driver.
- On any vendor security advisory.

---

## Endpoint enforcement

The review is the first line. Endpoint controls are the second:

- WDAC or AppLocker driver allowlisting on managed endpoints.
- HVCI / Memory Integrity enabled fleet-wide on supported endpoints.
- Microsoft Vulnerable Driver Blocklist enforced (Windows 11 / Server 2022 default-on; older OS via [WDAC policy](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/microsoft-recommended-driver-block-rules#deploy-the-blocklist-using-wdac)).
- Smart App Control where the fleet permits.

---

## What this catches that allowlisting alone does not

Allowlisting catches sideloads and silent driver installs. The review catches drivers that are signed and would pass allowlisting but expose attack surface or are themselves a known BYOVD primitive. Both controls are needed.
