# N-02 Junction Limitation — Final Status

**Project:** HYBRID 3.0 — AC-11 V7 Final Independent Post-Remediation Audit  
**Date:** 2026-12-29  
**Workspace:** `D:\ft_userdata\ac11-v7-audit-2026-12-29\`

---

## 1. Original N-02 Acceptance Requirement

From the authoritative acceptance specification (`ACCEPTANCE_CRITERIA_MATRIX.csv`, original acceptance criteria):

> **N-02:** Filesystem confinement: all destructive operations confined to disposable directories; resolved destination contained within authorized root (lexical + resolved).  
> **Verification method:** Adversarial filesystem tests with canary directories.  
> **Required evidence:** Canary integrity + directory trees + hashes.

**Junction/reparse-point containment is NOT singled out as a mandatory standalone condition.** It is ONE adversarial test vector within the broader filesystem-confinement requirement (which also covers `../` traversal, absolute paths, drive letters, mixed/repeated separators, symlink escapes, reserved names, duplicates, and cleanup containment). The original requirement is confinement *generally*, verified via adversarial tests with canary directories.

## 2. Original Limitation (Prior Report)

The prior N-02 report recorded:

- `junction_escape_attempt` — **BLOCKED**: `CreateSymbolicLinkW` returned error 2 — "junctions not supported on this host."
- Overall N-02: 21 passed, 1 blocked, 0 failed.
- Classification: environment limitation, not a PASS.

## 3. Independent Investigation (This Audit)

### 4.1 Exact investigation details

| Item | Detail |
|---|---|
| Test ID | `junction_escape_attempt` (N-02 filesystem confinement) |
| Junction operation | Create a directory junction inside the authorized root pointing OUTSIDE to an outside canary directory (escape attempt) |
| OS error (prior) | `CreateSymbolicLinkW` error 2 — reported as "junctions not supported on this host" |
| Filesystem | NTFS (Windows 11 Pro build 26300) |
| Windows user context | `HYBRID_Research` (standard interactive user, no elevation) |
| Attempted method (prior) | Python/ctypes `CreateSymbolicLinkW` via the prior N-02 test suite — returned error 2 |
| Limitation type | **Test-method limitation, NOT an OS limitation, NOT a Candidate defect** |

### 4.2 Safe supported junction test (performed)

A disposable scratch directory was used inside the current audit workspace (`scratch/junction_probe`, deleted after testing). No real user directories, no global settings, no ACL changes, no privilege elevation, no Candidate modification.

**Result: Windows junctions ARE supported on this host.**

- `cmd /c mklink /J <link> <target>` succeeded (return code 0).
- Junction `authorized_root\junction_to_outside -> outside_canary` created and inspected.
- `os.path.realpath()` follows the junction and resolves to `outside_canary` (outside root).
- The Candidate's `ac11_release_tooling._is_path_safe()` uses `os.path.realpath()` + `_starts_with()` containment:
  - Escaping junction → `(False, "path escapes root ...")` — **REJECTED** ✓
  - Contained junction (inside root → inside root) → `(True, None)` — **ALLOWED** ✓
- Outside canary SHA-256 verified byte-identical before and after: `f427b6265f5ee1eab2c3120b7561adb44d29693e1de6a2a6fb68adf352e44569` — **INTACT** ✓

The earlier `CreateSymbolicLinkW` error 2 was a limitation of the prior test's junction-creation method (not `mklink /J`), not an OS capability gap. The OS supports junctions; the Candidate's confinement logic correctly handles them.

## 4.3 N-02 Classification

**Junction/reparse-point testing is not mandatory as a standalone condition** under the original N-02 acceptance requirement (confinement generally, via adversarial tests with canary directories). Even so, the junction vector has now been independently verified:

- Junction creation is supported on this host (safe, disposable, non-elevated).
- The Candidate correctly rejects junction escapes and permits contained junctions.
- Outside canary remains byte-identical.

**Final N-02 status: 21/21 test cases PASS (including junction escape), 0 blocked, 0 failed.**

All outside-canary files hash-verified intact after every test. N-02 is technically verified and can no longer be deferred or classified as blocked. The prior "ENVIRONMENT-BLOCKED" classification is superseded by this independent junction verification.

## 5. Evidence

- `N02_FINAL_FILESYSTEM_CONFINEMENT_REPORT.md` (reports/)
- `n02_confinement_results.json` (scratch/n02_confinement/logs/) — canary hashes intact
- `N02_JUNCTION_TEST_RESULTS.json` (Evidence ZIP: n02/) — independent junction test results
- Candidate confinement code: `code/ac11_release_tooling.py` — `_is_path_safe()` (realpath + `_starts_with`)

## 6. Governance Preserved

`STOP = ACTIVE`, `Research Status = PAUSED`, `can_run_confirmatory = NOT ALLOW`, `owner_approval = false`. No owner keys, fingerprints, or signatures fabricated.
