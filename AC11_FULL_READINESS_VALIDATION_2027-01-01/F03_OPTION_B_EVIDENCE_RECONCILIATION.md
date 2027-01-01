# F-F03-01 Option B — Evidence Reconciliation: Historical M-ID vs Corrected P-ID

**Package:** F03_FM02_OPTION_B_EVIDENCE_V4_2027-01-01  
**Date:** 2027-01-01  
**Purpose:** Reconcile the historical M-ID evidence (V3.2 Evidence ZIP) with the corrected P-ID evidence (new Option B package)

---

## 1. Overview

The F-F03-01 evidence-authority conflict arose because the V3.2 Evidence ZIP's README describes F-F03-01 as "fixed and verified" while the historical M-ID CSV inside it contains 5 UNDETECTED and 3 SKIP results — an internal contradiction.

The owner selected Option B on 2027-01-01: create a new versioned Evidence package with the corrected P-ID CSV as the authoritative mutation record, preserving the historical V3.2 Evidence ZIP unchanged.

This document explains:
- Why the historical M-ID evidence contains 5 UNDETECTED and 3 SKIP
- What the corrected P-ID evidence measures
- Why the two records differ
- Which mutation IDs and variants are represented
- Which exact tests kill each mutation
- What the new package establishes and what it does not establish

---

## 2. Historical M-ID Evidence (V3.2 Evidence ZIP)

**Source:** `immutable_source_references/AC11_V7_V3_2_TARGETED_REMEDIATION_EVIDENCE_2026-12-29.zip`  
**File:** `F03_MUTATION_EVIDENCE.csv` (16,009 bytes)  
**Status:** Immutable, preserved unchanged

### 2.1 M-ID results summary

| M-ID | Maps to | Result | Reason |
|------|---------|--------|--------|
| M-01 | P-01 | UNDETECTED | Test PASSED with mutant (return code 0); expected BootstrapTrustError for fingerprint mismatch but mutant accepted it |
| M-02 | P-04 | SKIP | `old_text_not_found: mutation target text not present in source` |
| M-03 | P-05 | UNDETECTED | Test PASSED with mutant (return code 0); mutant not killed |
| M-04 | P-11 | UNDETECTED | Test PASSED with mutant (return code 0); mutant not killed |
| M-05 | (P-04 variant) | SKIP | `old_text_not_found: mutation target text not present in source` |
| M-06 | P-11 | UNDETECTED | Test PASSED with mutant (return code 0); mutant not killed |
| M-07 | P-04 | SKIP | `old_text_not_found: mutation target text not present in source` |
| M-08 | P-05 | UNDETECTED | Test PASSED with mutant (return code 0); mutant not killed |

**Totals: 5 UNDETECTED, 3 SKIP** (8 M-IDs, M-01 through M-08)

### 2.2 Why 5 UNDETECTED

The 5 UNDETECTED results (M-01, M-03, M-04, M-06, M-08) occurred because the V3.2 candidate code at the time had already been partially remediated, so some mutations either:
- Did not produce a behavioural change detectable by the designated test, or
- The test passed even with the mutant applied (return code 0)

These mutations were applied to the source (mutated SHA-256 differs from original), but the test suite did not detect the behavioural change.

### 2.3 Why 3 SKIP

The 3 SKIP results (M-02, M-05, M-07) occurred because `old_text_not_found: mutation target text not present in source` — the mutation patch target text was not found in the V3.2 candidate source, so the mutation could not be applied (mutated SHA-256 = NOT_APPLIED). These were skipped, not killed.

### 2.4 M-ID test invocation

M-ID test invocations included `--archive-path` and `--package-profile` flags pointing to a specific V3 candidate ZIP:
```
--archive-path=D:\ft_userdata\GITHUB\AC11_V7_FINAL_D9_HANDOFF_V3_1_2026-12-29\... --package-profile=ac11 --expected-phase=2.3.2.4.2
```

---

## 3. Corrected P-ID Evidence (Option B Package)

**Source:** `generated_evidence/F03_MUTATION_EVIDENCE_REGENERATED.csv`  
**SHA-256:** `f2db000d34557c43fdf6d6c31e2fedee836bea4882767b5b1ac368132e686f71`  
**Size:** 9,130 bytes  
**Status:** Corrected, authoritative (pending owner acceptance)

### 3.1 P-ID results summary

| P-ID | Variant | Result | Designated test |
|------|---------|--------|-----------------|
| P-01 | baseline | VALID_KILL | tests/v17/...::TestP01_IndependentlyPinnedTrustAnchor::test_anchor_fingerprint_mismatch_rejected |
| P-02 | baseline | VALID_KILL | tests/v17/...::TestP02_AnchorToRootAuthentication::test_invalid_root_signature_rejected |
| P-03 | baseline | VALID_KILL | tests/v17/...::TestP03_RejectSelfSignedRootTrust::test_self_signed_root_trust_rejected |
| P-04 | baseline | VALID_KILL | tests/v17/...::TestP04_BootstrapTrustSignatureVerification::test_invalid_bootstrap_signature_rejected |
| P-05 | baseline | VALID_KILL | tests/v17/...::TestP05_ExactPythonRuntimeHashPin::test_runtime_hash_mismatch_rejected |
| P-06 | baseline | VALID_KILL | tests/v17/...::TestP06_RejectPathSelectedInterpreter::test_no_sys_executable_fallback |
| P-07 | python_launcher_hash | VALID_KILL | tests/v17/...::TestP07_LauncherHashVerification::test_python_launcher_hash_mismatch_rejected |
| P-07 | ps_launcher_file_hash | VALID_KILL | tests/v17/...::TestP07_LauncherHashVerification::test_ps_launcher_hash_mismatch_rejected |
| P-11 | baseline | VALID_KILL | tests/v17/...::TestP11_ImportShadowingProtection::test_import_shadowing_detected |

**Totals: 8 mutation IDs, 9 VALID_KILL rows** (P-07 has two distinct variants)

### 3.2 Why all 9 are VALID_KILL

The corrected P-ID evidence uses remediated source code where:
- Each mutation produces a detectable behavioural change
- The designated test fails when the mutation is applied (return code 1)
- Baseline passes, mutant fails, neutral control passes
- Source hash, mutant hash, and patch hash all match
- Process return codes captured from subprocess API

---

## 4. Why the two records differ

| Factor | Historical M-ID | Corrected P-ID |
|--------|----------------|----------------|
| Code version | V3.2 candidate (partially remediated) | Corrected remediated code |
| Mutations applied | 5 applied + 3 not applicable | All 9 applied successfully |
| Test detection | 5 not detected + 3 skipped | All 9 detected |
| Test invocation | Includes --archive-path, --package-profile flags | Simple pytest invocation |
| Result type | UNDETECTED / SKIP | VALID_KILL |
| Record hashes | Empty (not populated) | Populated (baseline/mutant/neutral control record hashes) |
| P-ID namespace | M-01 through M-08 | P-01 through P-06, P-07 (x2), P-11 |

**Root cause:** The V3.2 candidate code had already undergone partial remediation, so some mutations could not be applied (target text not found → SKIP) and others were applied but not detected by the tests (UNDETECTED). The corrected P-ID evidence uses fully remediated code where every mutation is properly detected.

---

## 5. Mutation IDs and variants

**8 mutation IDs:** P-01, P-02, P-03, P-04, P-05, P-06, P-07, P-11

**P-07 has two variants:**
- `python_launcher_hash` — Python launcher hash check (EXECUTED_AND_VERIFIED)
- `ps_launcher_file_hash` — PowerShell launcher file hash check

**Distinction between 8 mutation IDs and 9 evidence rows:** P-07 appears twice with two distinct variants, giving 9 evidence rows for 8 mutation IDs.

---

## 6. Which exact tests kill each mutation

Each P-ID record specifies an `Exact test ID` and `Exact command`. All 9 tests are in `tests/v17/test_trust_bootstrap_mutations.py`:

| P-ID | Test class | Test method |
|------|-----------|-------------|
| P-01 | TestP01_IndependentlyPinnedTrustAnchor | test_anchor_fingerprint_mismatch_rejected |
| P-02 | TestP02_AnchorToRootAuthentication | test_invalid_root_signature_rejected |
| P-03 | TestP03_RejectSelfSignedRootTrust | test_self_signed_root_trust_rejected |
| P-04 | TestP04_BootstrapTrustSignatureVerification | test_invalid_bootstrap_signature_rejected |
| P-05 | TestP05_ExactPythonRuntimeHashPin | test_runtime_hash_mismatch_rejected |
| P-06 | TestP06_RejectPathSelectedInterpreter | test_no_sys_executable_fallback |
| P-07 (python) | TestP07_LauncherHashVerification | test_python_launcher_hash_mismatch_rejected |
| P-07 (ps) | TestP07_LauncherHashVerification | test_ps_launcher_hash_mismatch_rejected |
| P-11 | TestP11_ImportShadowingProtection | test_import_shadowing_detected |

---

## 7. What the new package establishes

- Corrected P-ID mutation evidence with 9 VALID_KILL rows across 8 mutation IDs
- All execution records are structurally valid and hash-verified against manifest
- CSV is deterministically derived from execution records
- Evidence validator (13 adversarial tests): 13 passed, 0 failed
- V3.2 Evidence ZIP remains byte-identical immutable predecessor
- Complete execution provenance for all mutation records (run IDs, timestamps, hashes, return codes)
- Canonical mutation patches (8 patches) verified against manifest

---

## 8. What the new package does NOT establish

- D9 approval or independent critic signoff (D9 = NOT VERIFIED)
- Formal owner acceptance of this package as authoritative (pending)
- Confirmatory research authorization
- Genuine PowerShell runtime execution (P-07 PowerShell runtime = NOT EXECUTED / NOT VERIFIED)
- AC-11 confirmatory readiness (AC-11 CONFIRMATORY READINESS = NOT AUTHORIZED)
- The P-06 limitation: tested `_default_python_exe()` helper behavior, not the entire launch chain

---

## 9. Historical evidence preservation

- The historical M-ID CSV (`F03_MUTATION_EVIDENCE.csv`) remains inside the immutable V3.2 Evidence ZIP
- The V3.2 Evidence ZIP is never modified, rewritten, or deleted
- The M-ID CSV is not represented as the active authoritative record in this package
- The new package references the V3.2 Evidence ZIP as its predecessor
- SHA-256 of V3.2 ZIP: `e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff`
- Size of V3.2 ZIP: 162,011 bytes

---

## 10. Governance invariants (unchanged)

| Invariant | Value |
|-----------|-------|
| STOP | ACTIVE |
| Research Status | PAUSED |
| can_run_confirmatory | NOT ALLOW |
| owner_approval | false |
| G-02 | BLOCKED BY OWNER |
| H-09 | BLOCKED BY OWNER |
