# AC-11 V7 V3.2 Targeted Remediation — Candidate README

**Project:** HYBRID 3.0 — Phase AC-11  
**Task:** AC-11 V7 — V3.2 Targeted Remediation After Independent D9 Adversarial Audit  
**Date:** 2026-12-29  
**Status:** Local deliverable only — NOT published to GitHub  
**Governance:** STOP=ACTIVE, Research Status=PAUSED, can_run_confirmatory=NOT ALLOW, G-02=BLOCKED BY OWNER, H-09=BLOCKED BY OWNER, owner_approval=false

---

## 1. Purpose

This document describes the AC-11 V7 V3.2 Targeted Remediation Candidate and its
Evidence package. V3.2 is a separate workspace traceable to V3.1. It addresses
the findings from the independent D9 adversarial audit (verdict: D9 PARTIALLY
VERIFIED) through targeted, evidence-driven remediation of safely actionable
defects.

V2 and V3.1 are immutable historical releases and were NOT modified.

---

## 2. Publication Status

**Nothing in this V3.2 package is published to GitHub.** This is a local
deliverable only. The project owner will make a separate publication decision
after reviewing the V3.2 report.

The V3.1 pre-publication README (in the V3.1 handoff) is a historical document
and is not rewritten here. This V3.2 README states the actual V3.2 publication
status: unpublished, local only.

---

## 3. Traceability

| Artifact | SHA-256 | Size | Source |
|----------|---------|------|--------|
| V3.1 Candidate ZIP | `b7243ff8...7320ac` | 605,668 bytes | `AC11_V7_FINAL_D9_HANDOFF_V3_1_2026-12-29` (immutable) |
| V3.1 Evidence ZIP | `0f0cbf4d...5907e3` | 95,408 bytes | `AC11_V7_FINAL_D9_HANDOFF_V3_1_2026-12-29` (immutable) |
| V3.2 Candidate ZIP | *(computed at packaging)* | — | Built from verified V3.2 working copy |
| V3.2 Evidence ZIP | *(computed at packaging)* | — | Built from V3.2 evidence artifacts |

The V3.2 Candidate is traceable to V3.1: it starts as a verified copy of the
V3.1 extraction and incorporates only justified, documented changes.

---

## 4. V3.2 Changes (vs V3.1)

| Finding | ID | Severity | Change | Status |
|---------|-----|----------|--------|--------|
| F-TAX-01 | Acceptance-ID taxonomy conflicts | HIGH | Created `ACCEPTANCE_ID_CROSSWALK.csv` (derived, NOT authoritative). AUTHORITATIVE ACCEPTANCE MATRIX NOT LOCATED. | DOCUMENTED |
| F-AC9-01 | AC-9 end-to-end chain not actually tested | HIGH | Added `test_ac9_ps1_to_python_exe_selection_end_to_end` and `test_ac9_ps1_argument_forwarding` to `tests/test_h03_powershell_51_runtime.py`. Production E2E remains BLOCKED_BY_OWNER. | TEST ADDED; PRODUCTION BLOCKED |
| F-N01-01 | N-01 false-positive test path | HIGH | Added positive stage markers (`H01_STRUCTURAL_STAGE_ENTERED`, `H01_TRUST_CHAIN_STAGE_ENTERED`) to `bootstrap_launcher.py`; strengthened N-01 tests with stage-marker assertions and negative controls. | FIXED_AND_VERIFIED |
| F-02-DEP-01 | Cryptography dependency authentication design flaw | HIGH | Added `_verify_cryptography_package_pre_import()` (stdlib hashlib before cryptography import), recursive package-tree coverage, fail-closed on missing pins, lazy cryptography import inside `_verify_trust_chain()`. Production requires owner `cryptography_sha256` pins (F-04 blocked). | FIXED (MECHANISM); PRODUCTION BLOCKED_BY_OWNER |
| F-F03-01 | Weak published mutation evidence | MEDIUM | Reproduced 8 independent mutations (M-01..M-08) with patches, raw output, return codes; regenerated `F03_MUTATION_EVIDENCE.csv` with proper CSV quoting and readback validation. DQ2 digest remains separate criterion. | FIXED_AND_VERIFIED |
| DQ2 membership digest | Separate unresolved criterion | — | `verify_dq2_membership.py` run: ALL 19 cells OK, totals 83+64=147, pin matches. VERIFIED (separate from P-mutations). | FIXED_AND_VERIFIED |
| F-N02-01 | Inconsistent N-02 evidence | MEDIUM | Reconciled `n02_confinement_results.json` (21 passed, 0 blocked, 0 blocked=0 total=21). Reproduced Windows junction test via `cmd /c mklink /J`; junctions ARE supported; `_is_path_safe()` correctly rejects escapes. | FIXED_AND_VERIFIED |
| F-DOC-01 | Checksum manifest mismatch | MEDIUM | Corrected `candidate_identity.json` sidecar_hash (was malformed with embedded space); corrected zip_member_count (95→96) with explicit payload_file_count/zip_member_count/extracted_file_count fields. New checksums computed from exact output bytes (LF line endings). | FIXED_AND_VERIFIED |
| F-BASE-01 | Missing V3 baseline artifacts | MEDIUM | V3 Candidate SHA-256 `18b7e71e...` and V3 Evidence SHA-256 `64a96df5...` verified locally. V3→V3.1 diff confirmed: 29 removed, 1 added, 0 common modified, 95 common files identical SHA-256. | FIXED_AND_VERIFIED |
| F-AC15-01 | Package file-count terminology | LOW | Precise fields: `payload_file_count`=95, `zip_member_count`=96, `extracted_file_count`=96. | FIXED_AND_VERIFIED |
| F-STAT-01 | Statistical warning documentation | LOW | `STATISTICAL_WARNING_RECONCILIATION.md`: 6 warning events, 3 distinct sites, JUnit has no warnings summary, warnings not suppressed. | FIXED_AND_VERIFIED |
| F-PUB-01 | Stale publication wording | LOW | This V3.2 README states actual publication status, distinguishes V3.1 pre-publication README, avoids stale self-reference. | FIXED_AND_VERIFIED |

---

## 5. Owner-Blocked Findings (Unchanged)

These findings require owner authorization and were NOT bypassed:

| Finding | ID | Status | Required From Owner |
|---------|-----|--------|---------------------|
| Owner trust bundle | F-04 | BLOCKED_BY_OWNER | Trust anchor, root trust, signed bootstrap bundle, signed receipt |
| AC-9 Production E2E | F-AC9-01 | BLOCKED_BY_OWNER | Authenticode signature, WDAC/AppLocker, Layer-0 anchor, root trust, bootstrap bundle, receipt, pinned AC11_PYTHON_EXE |
| Cryptography package pins | F-02-DEP-01 | BLOCKED_BY_OWNER (production) | `cryptography_sha256` pins in bootstrap trust (Layer 2) |

No owner keys, fingerprints, signatures, or trust material were generated,
inferred, or fabricated. Synthetic TEST-ONLY fixtures are used only in isolated
tests and are never production trust material.

---

## 6. Environment

- Host: Windows 11 Pro, build 26300
- PowerShell: 5.1.26100.10248 (Desktop, .NET Framework 4.8) — confirmed available
- Python: C:\Program Files\Python312\python.exe, CPython 3.12.10
- pytest: 9.2.0
- cryptography: 51.0.1

---

## 7. Acceptance Gates

| Gate | Status |
|------|--------|
| A — Artifact integrity | VERIFIED (SHA-256, ZIP CRC, manifest) |
| B — Acceptance-ID integrity | VERIFIED (namespaces preserved, no merging) |
| C — N-01 | VERIFIED (positive stage markers, negative controls fail) |
| D — F-02 dependency authentication | VERIFIED (mechanism); PRODUCTION BLOCKED_BY_OWNER |
| E — F-03 mutations | VERIFIED (8 independent mutations reproduced, CSV with readback validation) |
| F — N-02 | VERIFIED (21/21, junction escape rejected, canaries intact) |
| G — AC-9 | VERIFIED (technical PS→Python chain); PRODUCTION BLOCKED_BY_OWNER |
| H — Documentation and checksum integrity | VERIFIED (LF line endings, correct hashes, no stale wording) |
| I — Regression | VERIFIED (656 passed, 3 skipped, 0 failed, exit code 0) |

---

## 8. Governance Confirmation

- STOP = ACTIVE
- Research Status = PAUSED
- can_run_confirmatory = NOT ALLOW
- G-02 = BLOCKED BY OWNER
- H-09 = BLOCKED BY OWNER
- owner_approval = false

No prohibited action occurred: no confirmatory research, no protected holdout
access, no official seeds, no production changes, nothing deployed, nothing
published to GitHub.

---

## 9. Next Action

The project owner must review the V3.2 report and evidence package and
authorize any future publication separately. Owner trust material is required
to close F-04, AC-9 production E2E, and F-02 production dependency
authentication.
