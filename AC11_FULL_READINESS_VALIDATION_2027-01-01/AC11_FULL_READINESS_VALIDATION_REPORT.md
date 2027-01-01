# AC-11 V7 Full Readiness Validation Report

**Date:** 2027-01-01  
**Task:** HYBRID AC-11 V7 — Option B Implementation + Full Readiness Validation  
**Mode:** EXPLORATORY_ONLY; read-only validation; no confirmatory execution  
**Repository:** https://github.com/Mark1l888/GITHUB

---

## Executive Summary

This report presents the results of two connected tasks:

**Task A — F-M02 Option B:** Implemented the owner-selected Option B for the F-F03-01 evidence-authority conflict. Created a new, immutable, versioned Evidence package (`F03_FM02_OPTION_B_EVIDENCE_V4_2027-01-01.zip`) using the corrected P-ID mutation evidence as the authoritative mutation record. The historical V3.2 Evidence ZIP remains immutable and unchanged.

**Task B — AC-11 V7 Full Readiness Validation:** Independently validated the current AC-11 V7 implementation, preregistration, evidence, statistical protocol, source identity, seed provenance, governance state, and outstanding acceptance requirements.

**Bottom line: AC-11 is NOT ready for confirmatory execution.** D9 is NOT VERIFIED (PENDING), STOP=ACTIVE, Research Status=PAUSED, can_run_confirmatory=NOT ALLOW. Multiple governance blockers remain unresolved.

---

## Six Verdicts

| Verdict | Status |
|---------|--------|
| **F-M02 OPTION B** | VERIFIED (technical) — new versioned Evidence package created, validated, with detached SHA-256 sidecar; pending owner acceptance as authoritative |
| **F-F03-01 TECHNICAL STATUS** | VERIFIED — F-F03-01 technical findings CLOSED—VERIFIED; evidence authority conflict resolved via Option B (technically) |
| **D9 STATUS** | NOT VERIFIED — independent critic signoff PENDING, not APPROVED |
| **AC-11 TECHNICAL READINESS** | PARTIALLY VERIFIED — evidence integrity and F-F03-01/F-M01–F-M04 verified; source code hash mismatches prevent full technical verification |
| **AC-11 CONFIRMATORY READINESS** | NOT AUTHORIZED — D9 not APPROVED, STOP=ACTIVE, Research Status=PAUSED, can_run_confirmatory=NOT ALLOW |
| **AC-11 FORMAL COMPLETION STATUS** | NOT AUTHORIZED — formal completion requires D9 APPROVED, all governance preconditions met, owner approval, and confirmatory authorization |

---

## 1. Starting and Final main HEAD

- **Expected starting HEAD:** `89f9fd0e664ef9c9b5431e8e4679296ec3d8f362`
- **Actual starting HEAD (local clone):** `34b09da9c02dbbb31525dc773af8bba39a71ac3f` — HEAD had moved
- **Remote origin/main:** `89f9fd0e664ef9c9b5431e8e4679296ec3d8f362` — matches expected
- **Fresh clone HEAD:** `89f9fd0e664ef9c9b5431e8e4679296ec3d8f362` — confirmed correct

HEAD had moved from the expected value in the local clone. A fresh clone was made to obtain the expected HEAD `89f9fd0e`. No commits were made to the repository; no prior files were modified.

---

## 2. Owner Decision — Option B

**Owner instruction (2027-01-01):** "я все принимаю"

**Selected:** F-M02 Option B — create a new versioned Evidence package with corrected P-ID mutation evidence.

**Scope authorized:**
- New versioned Evidence package with corrected P-ID CSV as authoritative mutation record
- V3.2 Evidence ZIP preserved unchanged as immutable predecessor
- New package references V3.2 as predecessor
- New package has its own verifiable identity, manifest, and provenance

**NOT authorized:**
- D9 approval or external critic signoff
- Creation of owner trust anchors, private keys, signatures, or VALID_LOCK
- Changes to STOP, Research Status, or can_run_confirmatory
- Confirmatory research or Gate execution
- Treating the new package as formally accepted before validation

---

## 3. Historical V3.2 ZIP Identity

| Field | Value |
|-------|-------|
| Filename | `AC11_V7_V3_2_TARGETED_REMEDIATION_EVIDENCE_2026-12-29.zip` |
| SHA-256 | `e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff` |
| Size | 162,011 bytes |
| Status | VERIFIED — byte-identical to immutable source |

The V3.2 Evidence ZIP contains the historical M-ID CSV (`F03_MUTATION_EVIDENCE.csv`) with 5 UNDETECTED and 3 SKIP results. It is preserved unchanged.

---

## 4. New Option B Package Identity

| Field | Value |
|-------|-------|
| Filename | `F03_FM02_OPTION_B_EVIDENCE_V4_2027-01-01.zip` |
| SHA-256 | `AF264F2149D02646E9A4B2DFE9B83509BE0D362FC1B03994E8020019A99FA32A` |
| Size | 388,536 bytes |
| Detached sidecar | `F03_FM02_OPTION_B_EVIDENCE_V4_2027-01-01.zip.sha256` |
| Archive hash embedded in ZIP? | NO — external detached manifest/sidecar used |

The ZIP contains: README.md, PACKAGE_INVENTORY.txt, corrected P-ID CSV, 56 execution records, records manifest, SHA-256 manifests, evidence pipeline (validator, CSV generator, capture script), 8 canonical patches, 5 reports, immutable V3.2 Evidence ZIP reference, baseline/mutant/neutral control logs, owner decision material.

---

## 5. P-ID CSV and Execution-Record Verification

| Check | Result |
|-------|--------|
| P-ID CSV SHA-256 | `f2db000d34557c43fdf6d6c31e2fedee836bea4882767b5b1ac368132e686f71` — VERIFIED |
| P-ID CSV size | 9,130 bytes — VERIFIED |
| Execution records | 56 files, all hash-verified against manifest — PASS |
| CSV-referenced run IDs | 27 unique IDs, all present — PASS |
| Record content vs CSV | 9 rows cross-checked, all consistent — PASS |
| Canonical patches | 8 patches, all hash-verified — PASS |
| Evidence validator | 13/13 adversarial tests PASS — PASS |

---

## 6. Mutation-by-Mutation Outcome

| P-ID | Variant | Status | Designated test |
|------|---------|--------|-----------------|
| P-01 | baseline | VALID_KILL | test_anchor_fingerprint_mismatch_rejected |
| P-02 | baseline | VALID_KILL | test_invalid_root_signature_rejected |
| P-03 | baseline | VALID_KILL | test_self_signed_root_trust_rejected |
| P-04 | baseline | VALID_KILL | test_invalid_bootstrap_signature_rejected |
| P-05 | baseline | VALID_KILL | test_runtime_hash_mismatch_rejected |
| P-06 | baseline | VALID_KILL | test_no_sys_executable_fallback |
| P-07 | python_launcher_hash | VALID_KILL | test_python_launcher_hash_mismatch_rejected |
| P-07 | ps_launcher_file_hash | VALID_KILL | test_ps_launcher_hash_mismatch_rejected |
| P-11 | baseline | VALID_KILL | test_import_shadowing_detected |

**8 mutation IDs, 9 VALID_KILL rows.** P-07 has two distinct variants.

**Limitations:**
- P-06: helper-level verification (`_default_python_exe()`), not full launcher chain
- P-07 PowerShell runtime: NOT EXECUTED / NOT VERIFIED

---

## 7. Existing F-F03-01 Findings Status

From `F03_V3_1_3_1_FINDINGS_STATUS.md`:

| Category | Total | CLOSED—VERIFIED | OWNER DECISION REQUIRED |
|----------|-------|-----------------|------------------------|
| D-01 to D-06 (V3.1.3.1 packaging) | 6 | 6 | 0 |
| A-01 to A-14 (post-audit) | 14 | 13 | 1 (A-13: F-M02 owner decision) |
| P-ID mutations | 9 | 9 | 0 |
| Governance | 5 | 0 | 3 + 2 |

All correctable technical defects from V3.1.3 are CLOSED—VERIFIED. A-13 (F-M02 owner decision) is resolved by Option B implementation (technically verified, pending owner acceptance).

---

## 8. AC-11 Preregistration and Canonical Code Identity

### Preregistration

| Check | Result |
|-------|--------|
| Path | `01_PREREGISTRATION/AC11_PREREGISTRATION_V1_4_0_AC11.md` |
| Expected SHA-256 | `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` |
| Actual (LF-normalized) | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` — MATCH |
| Actual (CRLF checkout at HEAD 89f9fd0e) | `0914CD53B682AC253317A4A3B6F9A59F3354AE8DB7AE6658A58BD23F08AA4E29` — line-ending artifact |
| Git blob | Identical at commit 34b09da9 and HEAD 89f9fd0e |
| Status | PARTIALLY VERIFIED — content matches; checkout hash differs due to CRLF/LF normalization |

The normative content of the preregistration is verified. The SHA-256 discrepancy between working-directory checkouts is due to line-ending normalization (`core.autocrlf` difference between clones), not content changes.

**§20 governance preconditions** (from owner decisions log): 12 preconditions listed; D9 (critic signoff) is PENDING; Research Status is PAUSED (not lifted); can_run_confirmatory is NOT ALLOW (not ALLOW).

**Required A/B two-series design:** Series A seed 555774268 allocated (unused); Series B seed 2026112704 reserved (unused). Neither series executed.

### Canonical Code Identity

| Check | Result |
|-------|--------|
| Designated track | RC2 (per owner decision D1) |
| Source manifest | `AC11_SOURCE_MANIFEST_SHA256.json` |
| Source file hashes vs manifest | ALL 9 files MISMATCH |
| experiment_gate.py | UNMANIFESTED (not in source manifest, per OD-13) |
| Status | NOT VERIFIED — source code integrity cannot be confirmed against manifest |

All 9 source files in `02_SOURCE_CODE/` have hash mismatches against the source manifest. `experiment_gate.py` exists in `gate/` subdirectory but is not in the source manifest. This is a critical integrity issue (OD-13).

---

## 9. D9 Status

| Field | Value |
|-------|-------|
| D9 definition | Independent critic signoff = APPROVED before confirmatory execution |
| Current status | NOT VERIFIED (PENDING) |
| critic_id | None |
| Independent APPROVED review | None |
| Previous R3 verdict | D9_NOT_APPROVED_FOR_AC11 |
| Gate enforcement | `experiment_gate.py` requires `critic_signoff == "APPROVED"` + `critic_id` + matching approved review |

**Exact missing approval evidence:** No genuinely external independent critic has provided an APPROVED review. No critic_id exists. The R3 critic verdict was D9_NOT_APPROVED_FOR_AC11 and has not been superseded by a genuine APPROVED review.

---

## 10. Owner-Decision Conflicts

- **Historical owner-log copies:** Multiple copies exist (01_PREREGISTRATION/, 04_GOVERNANCE/) with identical SHA-256 for AC11_OWNER_DECISIONS_LOG.md
- **Addendum REV2:** `AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md` verified (SHA-256 `50c4b87f...`), exists in workspace root but NOT in GitHub repository
- **OD-8 through OD-15:** Documented scope-limited decisions; DQ-1 RECORDED; DQ-2 through DQ-5 OPEN; D9 PENDING; confirmatory NOT authorized
- **No conflict resolved by choosing newest filename:** All decision documents reviewed; canonical source identified as governance/AC11_OWNER_DECISIONS_LOG.md

---

## 11. Seed Provenance Status

| Seed | Purpose | Status |
|------|---------|--------|
| 555774268 | Series A confirmatory | ALLOCATED, UNUSED, FRESH |
| 2026112704 | Series B confirmatory | RESERVED, UNUSED |
| 2026112703 | Consumed confirmatory | PHYSICALLY USED (26/304 computations), prohibited |

- No collisions detected among base seeds
- comp_seed derivation documented (v1.4.0-AC11 §2 elements 19–20)
- No confirmatory seed consumed by this task
- Series A and B seeds generate independent per-DGP×method RNG streams (153 cells verified)

---

## 12. Statistical Implementation Review

Reviewed against frozen preregistration v1.4.0-AC11:

| Item | Status |
|------|--------|
| DGP definitions | Documented (AC-N1..N11 negative, AC-P1..P8 positive; 19 unique configurations) |
| CI construction | HAC, bootstrap, wild-bootstrap, subsampling methods documented |
| Bootstrap/wild-bootstrap | Implemented in stats_ac.py / stats_ac_ci.py |
| Subsampling block length | Documented blocker: no single block length achieves coverage at n=300 (OD-10/D5) |
| RNG hierarchy / seed derivation | Documented (derive_dgp_seed, comp_seed) |
| Per-computation seed uniqueness | Verified (153 distinct comp_seed values per series) |
| Missing/invalid replication handling | Defined (invalid = non-covered) |
| Denominator integrity | E_cell from membership list, not manifest row count |
| Multiplicity correction | NOT FROZEN (OD-11); per-cell Bonferroni, global IUT (p_global = max p_cell) |
| Power/MDE assumptions | Delta and global power UNRESOLVED (OD-12) |
| HAC Inf SE defect | hac_confidence_intervals accepts Inf SE — defect requires fix |
| stop_invalid_fraction_max | Not confirmed wired into runtime |

**Code hash mismatches:** All 9 source files mismatch the source manifest, preventing full verification that the executable implementation matches the frozen preregistration.

---

## 13. Confirmatory Readiness Verdict

**AC-11 CONFIRMATORY READINESS: NOT AUTHORIZED**

Reason: D9, STOP, PAUSED, owner approval, and can_run_confirmatory conditions remain unresolved. Per the task specification:

> If D9, STOP, PAUSED, owner approval, or other mandatory conditions remain unresolved, the final verdict for confirmatory execution MUST be: `AC-11 CONFIRMATORY STATUS: NOT AUTHORIZED`

---

## 14. Every Test Executed and Exact Exit Code

### Task A tests (source integrity and validation)

| Test | Command | Exit Code | Result |
|------|---------|-----------|--------|
| A.1 V3.2 ZIP hash | Get-FileHash SHA256 | 0 | PASS |
| A.2 P-ID CSV hash | Get-FileHash SHA256 | 0 | PASS |
| A.3 Execution records vs manifest | PowerShell verification script | 0 | PASS (56/56) |
| A.4 CSV-referenced run IDs | PowerShell verification script | 0 | PASS (27/27) |
| A.5 Record content vs CSV | PowerShell verification script | 0 | PASS |
| A.6 Canonical patches vs manifest | PowerShell verification script | 0 | PASS (8/8) |
| A.7 CSV vs manifest | PowerShell verification script | 0 | PASS |
| A.8 Evidence validator | python3 validate_records.py | 0 | PASS (13/13) |
| A.9 Historical M-ID CSV inspection | File read | 0 | DOCUMENTED |
| A.10 P-ID vs M-ID comparison | Analysis | 0 | DOCUMENTED |
| A.11 P-07 PowerShell runtime | Documentation review | 0 | NOT EXECUTED/NOT VERIFIED |
| A.12 P-06 scope limitation | Documentation review | 0 | DOCUMENTED |

### Task B tests (static inspection only)

| Test | Method | Exit Code | Result |
|------|--------|-----------|--------|
| B.1 Preregistration hash | Get-FileHash SHA256 | 0 | PARTIALLY VERIFIED |
| B.2 Source code vs manifest | Get-FileHash SHA256 | 0 | NOT VERIFIED (all 9 mismatch) |
| B.3 Owner decisions log | File read | 0 | VERIFIED |
| B.4 Owner decisions addendum | Get-FileHash SHA256 | 0 | VERIFIED |
| B.5 D9 critic signoff | Document review | 0 | NOT VERIFIED |
| B.6 Seed provenance | Document review | 0 | VERIFIED |
| B.7 Governance flags | Stop file read | 0 | VERIFIED |
| B.8 Gate eligibility | Static inspection (not invoked) | N/A | NOT AUTHORIZED |
| B.9 Holdout restrictions | Document review | 0 | VERIFIED |

---

## 15. Skipped or Unavailable Tests

| Test | Reason |
|------|--------|
| Confirmatory computation | Prohibited (EXPLORATORY_ONLY; STOP=ACTIVE) |
| Gate invocation | Static inspection only (gate not invoked) |
| Protected Holdout access | Prohibited (H-09 = BLOCKED BY OWNER) |
| Monte Carlo | Prohibited |
| Registry invocation/mutation | Prohibited |
| Series A / Series B execution | Seeds unused; confirmatory not authorized |
| Production changes | Prohibited |
| experiment_gate.py execution | Not invoked (static inspection of code only) |

---

## 16. Exact Limitations

1. **Source code integrity:** All 9 source files in `02_SOURCE_CODE/` have hash mismatches against `AC11_SOURCE_MANIFEST_SHA256.json`. Technical implementation cannot be fully verified against the frozen preregistration.

2. **Preregistration checkout hash:** The expected SHA-256 `f79afaf6...` matches the LF-normalized content, but the fresh clone at HEAD `89f9fd0e` checks out with CRLF line endings (autocrlf difference), giving SHA-256 `0914cd53...`. The git blob is identical — this is a line-ending artifact, not a content change.

3. **D9 critic signoff:** NOT VERIFIED (PENDING). No genuinely external independent critic has provided an APPROVED review. No critic_id exists.

4. **Multiplicity specification:** NOT FROZEN until candidate-method universe is pinned with exact implementation hashes and DQ2 successor membership list is approved.

5. **Delta and global power:** UNRESOLVED. No validated delta; no 90% global power claim.

6. **HAC Inf SE defect:** `hac_confidence_intervals` accepts Inf SE (infinite bounds counted as valid/covered). Requires canonical source fix + tests.

7. **stop_invalid_fraction_max:** Not confirmed wired into runtime.

8. **No confirmatory computation performed:** By design (EXPLORATORY_ONLY mode; STOP=ACTIVE).

---

## 17. Conclusion

**F-M02 Option B** is technically implemented and validated. The new versioned Evidence package is ready for owner acceptance as the authoritative F-F03-01 evidence package.

**AC-11 is NOT ready for confirmatory execution.** The following conditions must be met before confirmatory execution can be authorized:

1. D9 independent critic signoff = APPROVED (with critic_id)
2. STOP changed from ACTIVE
3. Research Status lifted from PAUSED
4. can_run_confirmatory changed to ALLOW
5. Owner approval = true
6. VALID_LOCK provisioned
7. Source code hash mismatches reconciled
8. Multiplicity specification frozen
9. Delta and global power established

Until all conditions are met, `AC-11 CONFIRMATORY STATUS: NOT AUTHORIZED`.
