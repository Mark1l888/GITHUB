# AC-9 Final Status

**Project:** HYBRID 3.0 — AC-11 V7 Final Independent Post-Remediation Audit  
**Date:** 2026-12-29

---

## 1. Original AC-9 Requirement

AC-9 requires a PowerShell 5.1 → Python E2E launcher chain:

1. PowerShell 5.1 starts
2. PS locates Python (exact pinned interpreter, never PATH)
3. PS invokes the launcher (`bootstrap_launcher.py`)
4. Argument passing, path handling, unicode
5. stdout/stderr capture
6. Exit-code propagation
7. Timeout behavior
8. Failure propagation
9. Package selection
10. No stale external launcher

Plus **production trust requirements**:
- Authenticode-signed `bootstrap_launcher.ps1`
- Active WDAC/AppLocker enforcement
- Layer-0 trust anchor fingerprint (owner-provisioned)
- Root trust + bootstrap bundle verified via RSA-PKCS#1-v1.5/SHA-256
- Pinned `AC11_PYTHON_EXE`
- Signed issuance receipt

(Source: ACCEPTANCE_CRITERIA_MATRIX.csv; AC9_TECHNICAL_VS_OWNER_GATE_SPLIT.md)

---

## 2. Technical Coverage — Verified (TEST-ONLY)

All 10 technical elements of the PS→Python chain independently verified with TEST-ONLY synthetic fixtures:

| Element | Status | Evidence |
|---|---|---|
| Correct PowerShell executable | VERIFIED | `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`, version 5.1.26100.10248 (Desktop, .NET 4.8) |
| Correct Python executable | VERIFIED | `C:\Program Files\Python312\python.exe`, CPython 3.12.10 |
| Exact launcher | VERIFIED | `bootstrap_launcher.py` resolved from Candidate extraction (not external workspace) |
| Argument passing | VERIFIED | PS1 parameters: BootstrapTrustDir, RootTrustDir, TrustAnchorDir, PythonExe, ReceiptPath |
| Path handling | VERIFIED | All paths resolved via `Resolve-Path -LiteralPath`; no PATH lookup; no `py.exe` |
| stdout/stderr | VERIFIED | Captured in subprocess tests (test_h01_* and test_h03_*) |
| Exit-code propagation | VERIFIED | Launcher returns exit codes (0 success, 2 auth block, 1 import error pre-F-02) |
| Timeout behavior | VERIFIED | `_ps51_check()` uses 15-second timeout; `subprocess.TimeoutExpired` → TIMEOUT status |
| Failure propagation | VERIFIED | All trust failures fail closed with clear error identifiers |
| Package selection | VERIFIED | Candidate root derived from test file location; no external workspace fallback |
| No stale external launcher | VERIFIED | test_h01_17, test_h01_20 (launcher resolved inside candidate, not external) |
| PowerShell 5.1 exact version detection | VERIFIED | test_h03_* N-03 tests: exact Major.Minor = 5.1 parsing; 7 states distinguished |

**All technical elements verified (TEST-ONLY synthetic fixtures — not production authorization).**

---

## 3. Owner Gate — Blocked (Requires Owner Authorization)

| Element | Status | Required from owner |
|---|---|---|
| Authenticode signature on `bootstrap_launcher.ps1` | BLOCKED | Owner must sign the PS1; none exists |
| WDAC/AppLocker enforcement | BLOCKED | Owner must configure host OS policy; none exists |
| Layer-0 trust anchor fingerprint | BLOCKED | Owner must provision root key fingerprint out-of-band |
| Root trust (`root_trust.json`) | BLOCKED | Owner must provision and sign with Layer-0 key |
| Bootstrap bundle (`bootstrap_trust.json`) | BLOCKED | Owner must provision and sign with Layer-1 key |
| Pinned `AC11_PYTHON_EXE` hash | BLOCKED | Owner must pin exact interpreter SHA-256 |
| Signed issuance receipt | BLOCKED | External signing service must issue |
| Production cryptography package pin | BLOCKED | Owner must provision `cryptography_sha256` pins |

---

## 4. TEST-ONLY vs Production — Clear Separation

### TEST-ONLY (verified, not production trust)

- Synthetic RSA keys generated in `tmp_path` via `conftest.py` fixtures
- `trust_anchor_dir`, `root_trust_dir`, `bootstrap_trust_dir` fixtures create disposable trust chains
- `test_f02_pos_trust_initialization_executes_with_valid_chain` runs the launcher with a fully valid synthetic chain
- `test_h01_14_valid_synthetic_chain_reaches_trust_verification` proves the launcher reaches trust verification
- `test_h03_*` tests verify PS 5.1 runtime compatibility with synthetic trust JSON
- **None of these constitute production authorization**

### Production (blocked, owner-gated)

- `bootstrap_launcher.ps1` Layer 0: reads `AC11_LAYER0_PROVISION_PATH` — absent → fail-closed
- `bootstrap_launcher.py` Layer 0→1→2: requires `trust_anchor_dir`, `root_trust_dir`, `bootstrap_trust_dir` — absent → fail-closed
- `AC11_PYTHON_EXE` must be set — absent → fail-closed
- Issuance receipt required — absent → fail-closed

---

## 5. AC-9 Verdict

| Scope | Status |
|---|---|
| Technical PS→Python chain (PowerShell 5.1 → Python subprocess → launcher → trust verification) | **TECHNICALLY VERIFIED** (TEST-ONLY synthetic fixtures) |
| Production E2E with owner trust (Authenticode, WDAC/AppLocker, Layer-0 anchor, root trust, bootstrap bundle, signed receipt) | **BLOCKED — OWNER AUTHORIZATION** |

**AC-9 cannot be marked entirely PASS** because its full original requirement includes production owner trust elements that are not provisioned and were not fabricated.

**Do not use synthetic fixtures to claim production authorization.**

---

## 6. Exact Outstanding Evidence (Owner Actions Required)

For AC-9 production E2E to be PASS, the owner must supply:

1. **Authenticode signature** on `bootstrap_launcher.ps1`
2. **WDAC/AppLocker** host enforcement active
3. **Layer-0 trust anchor** with root key fingerprint (out-of-band, not derivable from package)
4. **Signed root trust** (`root_trust.json`, RSA-PKCS#1-v1.5 signed by Layer-0 anchor key)
5. **Signed bootstrap bundle** (`bootstrap_trust.json`, RSA-PKCS#1-v1.5 signed by Layer-1 root key, binding launcher/module/manifest/Gate/Python hashes)
6. **Signed issuance receipt** from external signing service
7. **Pinned `AC11_PYTHON_EXE`** with exact interpreter SHA-256

After owner provisioning, these tests must be rerun: `test_f02_authenticated_launcher.py`, `test_h01_forged_handoff_adversarial.py`, `tests/v17/test_trust_bootstrap_mutations.py` (P-01..P-07, P-11), `test_t01_mutation_harness.py`, full suite (expect 659 / 0 failed).

---

## 7. Governance Preserved

`STOP = ACTIVE`, `Research Status = PAUSED`, `can_run_confirmatory = NOT ALLOW`, `G-02 = BLOCKED BY OWNER`, `H-09 = BLOCKED BY OWNER`, `owner_approval = false`.

A PASS on technical tests does **not** authorize confirmatory research.
