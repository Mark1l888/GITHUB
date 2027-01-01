# HYBRID AC-11 V7 — Final Source-of-Truth Reconciliation Report

**Task:** HYBRID AC-11 V7 — Canonical RC2 Source-of-Truth Reconciliation + Validation Bundle Errata  
**Date:** 2027-01-01  
**Mode:** EXPLORATORY_ONLY — diagnostic, documentation, and read-only verification. No confirmatory execution.  
**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Commit analyzed:** `974f318e30ab97d70ef60326244c350f025ba5ac` (verified `git ls-remote` and fresh clone `git rev-parse HEAD` both equal this value)  
**Tree analyzed:** exact committed blobs via `git cat-file blob <sha>` — never local working-tree files  

---

## 1. Scope and method

- All hashes are full SHA-256 (never truncated) computed from exact committed blob bytes.
- Git blob SHA = `git rev-parse HEAD:<path>` (the git object ID of the committed blob).
- Size = `git cat-file -s <blob>` (committed byte count).
- LF/CRLF variants computed byte-wise from committed bytes (LF = CRLF→LF normalization; CRLF = LF→CRLF normalization) strictly to diagnose line-ending effects.
- All repository blobs are LF-only (`CRLF_in_repo = false` for every file examined).
- No source file was modified. No git history was rewritten. No confirmatory code, Gate, Registry, Holdout, or official seeds were invoked.

## 2. Final verdicts (required by task specification)

| # | Question | Verdict | Basis |
|---|----------|---------|-------|
| 1 | Canonical RC2 source identity resolved? | PARTIALLY RESOLVED — D1 designates RC2 unambiguously; the RC2 code package and its manifest exist in the repo and match 8/8, but the RC2 ZIP archive identity claimed by D1 (SHA-256 `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c`) matches NO zip in the current commit. | D1 entry; `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/`; full-zip scan of 135 zips in commit |
| 2 | Nine source files match the correct canonical manifest? | NO against the D1-designated RC2 manifest (`_manifest_hash 28913cf6…`, 8 of 8 expected; 4 content mismatches vs committed root tree; `hypothesis_registry.py` not covered by RC2 manifest). YES against committed root `02_SOURCE_CODE/` vs root `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` (`_manifest_hash e86c052e…`, 9/9 match). The bundle's "ALL 9 files MISMATCH" claim is a CRLF working-tree checkout artifact vs LF manifest hashes, not a content defect. | SOURCE_FILE_HASH_RECONCILIATION.csv; bundle SOURCE_INVENTORY_SHA256.csv lists exact CRLF variants |
| 3 | Operative Gate source identified and manifested? | IDENTIFIED, NOT MANIFESTED. Both in-repo copies (`02_SOURCE_CODE/gate/experiment_gate.py`, `04_GOVERNANCE/experiment_gate.py`) are byte-identical (blob `7361ea9d…`, SHA-256 `84312022f25be588b9927ad76bcce95a8c93ae0a391eeab0746908619ea61cfd`). Neither is in any source manifest (OD-13). The runners import the gate from `research_platform/experiment_engine/experiment_gate.py` by path-dependent relative path; that target is ABSENT from the committed tree, so as committed the D9-enforcing gate cannot be loaded from repository sources. Tests refer to `02_SOURCE_CODE/gate/experiment_gate.py` — a different path from the runner's import. | GATE_SOURCE_IDENTITY.csv |
| 4 | HAC Inf SE defect present in canonical candidate? | YES — PRESENT. `stats_ac.py` `hac_confidence_intervals` (canonical RC2: `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/stats_ac.py`, lines 1371–1399; validity mask at line 1383: `valid = (~np.isnan(se)) & (se > 0)`) accepts +Inf/-Inf SE (Inf > 0 is true, not NaN), so infinite CI bounds are computed and counted as valid/covered. Byte-identical in root tree (same blob `cdcf5795…`). Required behavior (per OD-13): NaN SE → invalid; ±Inf SE → invalid; non-finite lo/hi → non-covered/invalid. Fix required in canonical source + tests before pinning; not implemented in this task. | STATISTICAL_BLOCKERS.csv |
| 5 | `stop_invalid_fraction_max` wired into runtime? | NO — NOT CONFIRMED WIRED. `quality_validate_results(all_results, ..., stop_invalid_fraction_max=None)` exists at RC2 `ac11_runner_common.py:367–368` (root tree: line 424) with default `None`; zero enforcement call sites; no `enforce_invalid_fraction_stop()` invocation in the runner path. Confirmed unwired in both candidates. | STATISTICAL_BLOCKERS.csv |
| 6 | Multiplicity frozen? | NO — NOT FROZEN. OD-11: multiplicity specification classified NOT FROZEN until the candidate-method universe is pinned with exact implementation hashes and a DQ2 successor membership list is approved. Symbolic procedure defined (v1.5.0 DRAFT): p_cell = min(1, E_cell × min_w p_w), p_global = max p_cell, E_cell from membership list (never manifest row count). Distinction: this is an owner-reserved decision, not a technical implementation gap — the gate code already accepts `multiplicity_method`/`family_size_m` params, but no frozen family/denominator/witness universe exists. | STATISTICAL_BLOCKERS.csv; OWNER_DECISION_SOURCE_MAP.csv |
| 7 | Delta and global power resolved? | NO — UNRESOLVED. OD-12: delta at each confidence level and global power left explicitly unresolved; audit's illustrative deltas not adopted; no 90% global power claim. Gate code accepts `n_eff`/`mde`/`expected_power` params but no validated values exist. Owner-reserved decision. | STATISTICAL_BLOCKERS.csv; OWNER_DECISION_SOURCE_MAP.csv |
| 8 | Owner-decision source map coherent? | CONFLICTED — documented below. Root and `04_GOVERNANCE` copies of the owner log are byte-identical (blob `337bae45…`, SHA-256 `3A4198EB2AA2A2EB3A401471476BA48859F74AF0F0B2FFB265BB4855EE191C26`, 29,120 bytes) and contain D1–D9 only; D9 = PENDING, D2 = In progress, D7 = In progress (preserved). Addendum REV2 (REV2, 2026-12-21) exists ONLY in nested package copies (correct path: `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/regression/v32_clean_extract/AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md`; blob `9e80b78c…`, size 17,386, SHA-256 `50c4b87fc021e5d52da4361430cc8d5e12983e7e119ad30b9dad42433d2990e0`; inventory size 17,385 is off by one) and contains OD-8 through OD-15 and DQ-1 through DQ-5. CONFLICT: the addendum claims Entry DQ-1 was appended to the controlling log with pre-append SHA-256 `0E07655EE85DA379D23FA65527E914F1E13C0DB9115AC1EE49DD1746A27B073F` and post-append `0BDA9F27F4060B9189D33A03B55F014C50DD2D5D6429DB0197561952DF182844` — the current committed log matches NEITHER hash and contains no DQ-1 or OD-8…OD-15 entries (git grep found none). OD-8…OD-15 and DQ-1…DQ-5 therefore exist only in the Addendum REV2, not in the current committed controlling log. | OWNER_DECISION_SOURCE_MAP.csv |
| 9 | New Option B archive byte-identical to verified SHA? | YES. `AC11_FULL_READINESS_VALIDATION_2027-01-01/F03_FM02_OPTION_B_EVIDENCE_V4_2027-01-01.zip`: blob `70052f4f9b8ecb9ddd17f1da802c834e232b38ae`, size 388,536 bytes, SHA-256 `AF264F2149D02646E9A4B2DFE9B83509BE0D362FC1B03994E8020019A99FA32A` — matches expected value exactly. | fetch-back from `git cat-file blob` |
| 10 | Validation bundle manifest defects corrected? | NOT IN THE PUBLISHED BUNDLE (existing files preserved unmodified per task D.5). Defects documented and corrected in this additive errata directory (`VALIDATION_BUNDLE_ERRATA.md`, corrected `MANIFEST-SHA256.txt` + detached sidecar below). Defects: stale manifest self-entry; manifest totals include stale entry; sidecar records 1,790 bytes vs actual 1,771 (SHA-256 `ed797ba3…`); README.md and AC11_GOVERNANCE_BLOCKERS.csv hashes swapped in MANIFEST-SHA256.txt; manifest entry for its own sidecar wrong (96 bytes / `733221b7…` vs actual 95 bytes / `c9969c33…`); SOURCE_INVENTORY_SHA256.csv sidecar row repeats ZIP hash with size 89 (actual 122 bytes / `829b9ec0…`); `F03_OWNER_DECISION_REQUIRED.md` row has truncated hash (`2B63C28A729862B80C9DBA1B1FD2C219D54E037A`) and wrong size 8,254 (actual 4,632 bytes / `2b63c28a729862b8022e529f4d4a85486191349c29d761c457c847b0972e9f80`). | VALIDATION_BUNDLE_ERRATA.md |
| 11 | F-M02 separate owner acceptance received? | NO — PENDING. F-M02 Option B owner decision record (2027-01-01, "я все принимаю") states: "Owner acceptance — PENDING (owner must explicitly accept)". Technical validation complete (package SHA-256 verified; validator 13/13 PASS; predecessor documented); formal acceptance is a separate step and has not occurred. | F-M02_OPTION_B_OWNER_DECISION_RECORD.md |
| 12 | D9 APPROVED? | NO — PENDING. Owner decision D9 requires independent critic signoff = APPROVED with critic_id; no critic_id exists; previous R3 verdict `D9_NOT_APPROVED_FOR_AC11` not superseded. This report does not and cannot approve D9. | Owner Decisions Log Entry D9; experiment_gate.py critic_signoff_approved enforcement |

## 3. RC2 source identity (Task A.2)

D1 (Owner Decisions Log, Entry D1 — Canonical code, DEFECT-008) designates:

- **Canonical RC2:** `AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` (release candidate RC2, consistency respin of RC1) as the sole canonical code base.
- **Canonical RC2 source manifest:** `_manifest_hash` `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`, containing the correct hash for `run_ac11_confirmatory_parallel.py` (`88e1d4f4…`) and byte-consistent with `code\SHA256_MANIFEST.json`.
- **RC2 ZIP SHA-256** claimed verified by D1: `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c` — matches NO zip blob in commit `974f318e` (scan of all 135 zips in the commit). ZIP identity NOT re-verifiable from the current commit.
- **RC2 identity covers 8 executable modules:** `ac11_runner_common.py`, `dgp_ac.py`, `stats_ac.py`, `stats_ac_ci.py`, `dev_tasks.py`, `run_main_wrapper.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`. `hypothesis_registry.py` and `make_manifest.py` are excluded (legacy helper; hypothesis_registry absent from the RC2 package).

**In-repo RC2 realization:** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/` (8 modules + `make_manifest.py` + `SHA256_MANIFEST.json`, blob `0aefbcf6fc41d51870408435f7aff50a0d642714`, content SHA-256 `1161912e93a1e11161e434c78e516e124dd3e7b4ace64c71a61f05479fee133a`, `_manifest_hash 28913cf6…`). All 8 modules match the 28913cf6 manifest. Identical content also exists at D10 hand-off manifests `AC11_SOURCE_MANIFEST_SHA256_RC2_837.json` and `SHA256_MANIFEST_RC2_code_835.json` (both `_manifest_hash 28913cf6…`).

**Root `02_SOURCE_CODE/` is NOT RC2:** it matches `_manifest_hash e86c052e…` (root `AC11_SOURCE_MANIFEST_SHA256.json`, `05_SEEDS_AND_MANIFESTS/SHA256_MANIFEST.json`, and D10 `SHA256_MANIFEST_RC3_921.json` / `SHA256_MANIFEST_RC3_932.json` — all byte-identical content) on 9/9 committed bytes. Four files differ from RC2 (`ac11_runner_common.py`, both runners, `stats_ac_ci.py`); `hypothesis_registry.py` exists only in the root tree. DIFF_RC2_TO_RC3 documents RC3 governance additions to the runners; the root tree is RC3-aligned/staging code, not the D1-designated RC2.

**Cause of the bundle's mismatch claim:** the bundle's `SOURCE_INVENTORY_SHA256.csv` records the nine source files as their **CRLF working-tree hashes** (e.g. `ac11_runner_common.py` = `41AEED660C1B5CA62C…`) and compares them to LF manifest hashes (e.g. `444338FD…`). All nine "mismatches" are line-ending-only (core.autocrlf checkout artifact), exactly analogous to the bundle's own documented preregistration CRLF artifact (`f79afaf6…` LF vs `0914cd53…` CRLF, same blob). At committed-byte level against the root manifest: ZERO mismatches. Against the D1-designated RC2 manifest: 4 content mismatches out of 8 covered modules (version-level, not line-ending).

## 4. Gate source identity (Task A.3)

- `02_SOURCE_CODE/gate/experiment_gate.py`: blob `7361ea9d5da197e2e112d01523f0f5faa3fed5d3`, size 54,218, SHA-256 `84312022f25be588b9927ad76bcce95a8c93ae0a391eeab0746908619ea61cfd`.
- `04_GOVERNANCE/experiment_gate.py`: byte-identical (same blob, same SHA-256).
- Runner import path (both RC2 canonical runner and root-tree runner): `_GATE_MODULE_PATH = abspath(join(dirname(runner), "..","..","..", "research_platform", "experiment_engine", "experiment_gate.py"))` with fallback `from research_platform.experiment_engine.experiment_gate import ...`. Path-dependent; as committed at `974f318e`, no `research_platform` directory exists in the tree, so the gate module the runner actually imports is NOT loadable from committed sources; D9 enforcement (`can_run_confirmatory`: requires `critic_signoff == "APPROVED"` + non-empty `critic_id` matching an APPROVED independent review, fail-closed otherwise) cannot be demonstrated to load from this commit.
- Existing tests (`06_TESTS/test_experiment_gate.py`) import `experiment_gate` from a `GATE_DIR` pointing at `02_SOURCE_CODE/gate/experiment_gate.py` — a different path from the runner's import; tests do not cover the runner's import path.
- `experiment_gate.py` is UNMANIFESTED in every source manifest (OD-13): not in the 9-file root manifest, not in the 8-module RC2 manifest. OD-13 recommends adding it to the source manifest or explicitly de-manifesting with rationale; it also flags hard-coded `multiplicity_family_size == 441` as a placeholder governance assertion to be replaced by `E_cell` from the frozen membership list.

## 5. Statistical implementation blockers (Task B)

All inspections against the canonical RC2 candidate (`AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/`); where noted, identical bytes exist in the root tree.

| Blocker | Present in canonical candidate? | Exact location / call chain | Expected behavior (frozen preregistration v1.4.0-AC11 + owner decisions) | Owner-reserved vs technical gap |
|---|---|---|---|---|
| HAC CI accepts infinite SE | YES | `stats_ac.py:1371–1399`, `hac_confidence_intervals`; validity mask line 1383 `valid = (~np.isnan(se)) & (se > 0)`; downstream coverage counts `lo <= theta <= hi` with `lo/hi = ±Inf` as covered | NaN SE → invalid; ±Inf SE → invalid; non-finite lo/hi → non-covered/invalid; invalid replicate handled per preregistered rule; no infinite interval silently counts as successful coverage | Technical gap — fix required in canonical source + tests before pinning |
| `stop_invalid_fraction_max` wiring | NOT WIRED | `ac11_runner_common.py:367–368` (RC2) / root tree line 424: `quality_validate_results(..., stop_invalid_fraction_max=None)`; zero call sites enforce it | Invalid-fraction stop enforced at runtime fail-closed before any confirmatory run (prereg §8: >50% NaN → stop) | Technical gap — wiring + test required |
| Multiplicity specification | NOT FROZEN | OD-11; gate `can_run_confirmatory` accepts `multiplicity_method`/`family_size_m` but no frozen family/denominator/witness universe | Witness universe frozen before observing confirmatory outcomes; per-cell Bonferroni over frozen witness set; global IUT `p_global = max p_cell`; E_cell from membership list, not manifest row count | Owner-reserved decision (multiplicity family/denominator not for this task to select) |
| Delta and global power | UNRESOLVED | OD-12; gate accepts `n_eff`/`mde`/`expected_power` but no validated values | Null coverage threshold nominal defined; delta per level and global power target require a separate non-confirmatory simulation study (not started) | Owner-reserved decision |

## 6. Owner-decision source map (Task C)

| Decision | Status (preserved) | Location |
|---|---|---|
| D1 Canonical RC2 | DONE (RC2 designated) | Owner Decisions Log Entry D1 |
| D2 Preregistration v1.4.0-AC11 | In progress | Owner Decisions Log Entry D2 + governance table |
| D7 SHA-256 code+preregistration | In progress | Owner Decisions Log Entry D7 + governance table |
| D8 Confirmatory authorization | DONE (conditional) | Owner Decisions Log Entry D8 |
| D9 Independent critic signoff | PENDING | Owner Decisions Log Entry D9; OD-15 |
| OD-8 DQ1 authority/scope | Approved (scope-limited) | Addendum REV2 |
| OD-9 Beta equivalence class | Taken | Addendum REV2 |
| OD-10 DGP-wide claim | Option A taken | Addendum REV2 |
| OD-11 Multiplicity | NOT FROZEN | Addendum REV2 |
| OD-12 Delta/power | UNRESOLVED | Addendum REV2 |
| OD-13 Source lineage | Recommendation only; not finalized | Addendum REV2 |
| OD-14 DQ2 successor | DRAFT, NOT APPROVED | Addendum REV2 |
| OD-15 No fabricated approvals | Taken; state unchanged | Addendum REV2 |
| DQ-1 | RECORDED (scope-limited) | Addendum REV2 |
| DQ-2…DQ-5 | OPEN / UNRESOLVED | Addendum REV2 |

Controlling owner log: `01_PREREGISTRATION/AC11_OWNER_DECISIONS_LOG.md` (also byte-identical duplicate at `04_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md`; blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`, SHA-256 `3A4198EB2AA2A2EB3A401471476BA48859F74AF0F0B2FFB265BB4855EE191C26`, 29,120 bytes). Contains D1–D9 only; no DQ-1 / OD-8…OD-15 entries.

Addendum REV2: correct nested path `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/regression/v32_clean_extract/AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md` (also identical copies under `immutable_source_references/V3_2_Candidate_Extracted/` in other package versions); blob `9e80b78ce69517db30a6e070678f8074c4bc661f`, size 17,386 bytes, SHA-256 `50c4b87fc021e5d52da4361430cc8d5e12983e7e119ad30b9dad42433d2990e0`. Root-level path `AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md` does NOT exist (confirmed absent from `git ls-tree`).

Conflict: addendum claims DQ-1 appended to controlling log (pre-append `0E07655EE85DA379D23FA65527E914F1E13C0DB9115AC1EE49DD1746A27B073F`, post-append `0BDA9F27F4060B9189D33A03B55F014C50DD2D5D6429DB0197561952DF182844`) — current committed log matches neither hash. OD-8…OD-15/DQ-1…DQ-5 exist only in Addendum REV2.

## 7. Validation bundle metadata corrections (Task D)

Published bundle files are preserved unmodified (task D.5). Corrections are published here additively (`VALIDATION_BUNDLE_ERRATA.md` + corrected `MANIFEST-SHA256.txt` + detached sidecar).

- **D.1 Manifest self-reference:** `MANIFEST-SHA256.txt` includes a stale self-entry `4702afe3e1207f46701255ba69844306c7573f66888e1490100461fce9d867d1  1351  MANIFEST-SHA256.txt` (actual file: 1,771 bytes, SHA-256 `ef2a3802cd9dc9528711473cd211e058864ce4789e20b9bc552f02d85c1777a7`); its detached sidecar records `ed797ba381412e51c8cd804ab0872de7480f4e133dab0da5544e1869f3e05c64  1790` (size mismatch: 1,790 vs 1,771); the manifest entry for its own sidecar is wrong (`733221b7…  96` vs actual 95 bytes / `c9969c338a04ebf94e3ce65a01cd64e273f6df159abfb0b3a0117375627f8b64`); README.md and AC11_GOVERNANCE_BLOCKERS.csv hashes are swapped; totals ("Total files: 12", "Total bytes: 442,866") include the stale self-entry. Correction: new manifest excludes itself and its detached sidecar, lists the other 9 files with correct hashes/sizes, recalculated totals; detached sidecar identifies the manifest.
- **D.2 ZIP sidecar inventory:** `SOURCE_INVENTORY_SHA256.csv` row for `F03_FM02_OPTION_B_EVIDENCE_V4_2027-01-01.zip.sha256` repeats the ZIP's hash `AF264F21…` with size 89; actual sidecar: 122 bytes, SHA-256 `829b9ec0cf65126526a8bc2bfc40e97e9fe06ee7d0a6bfa4053bee449c14820f`.
- **D.3 Owner-decision source inventory:** path `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/owner_decision_material/F03_OWNER_DECISION_REQUIRED.md` EXISTS in HEAD (all six package versions byte-identical); blob `301705885e03d20ce1b134fe945c97d94d799a0e`, size 4,632, SHA-256 `2b63c28a729862b8022e529f4d4a85486191349c29d761c457c847b0972e9f80`. Inventory row states truncated hash `2B63C28A729862B80C9DBA1B1FD2C219D54E037A` and size 8,254 — hash truncated and size wrong; inventory NOT verified until exact path/bytes match (now matched).
- **D.4 Addendum path:** correct nested path recorded above (section 6); root-level path absent.
- **D.5 Preserved:** V3.2 Evidence ZIP, V4 Option B ZIP, V4 detached sidecar, and all published `AC11_FULL_READINESS_VALIDATION_2027-01-01/` files unmodified.

## 8. Staleness of the validation report's Section 1

The report states expected/remote/actual starting HEAD `89f9fd0e664ef9c9b5431e8e4679296ec3d8f362`. The current `origin/main` HEAD is `974f318e30ab97d70ef60326244c350f025ba5ac` (verified by `git ls-remote` and fresh clone). `89f9fd0e…` is the previous publication parent, not the current HEAD. This report is based on commit `974f318e…`.

## 9. Reproduction commands

From the fresh clone at commit `974f318e30ab97d70ef60326244c350f025ba5ac`:

```
git rev-parse HEAD                                  # 974f318e30ab97d70ef60326244c350f025ba5ac
git rev-parse HEAD:02_SOURCE_CODE/ac11_runner_common.py   # 17c6a58963ee1b3bac733afc28afde6fc36316ee
git cat-file -s 17c6a58963ee1b3bac733afc28afde6fc36316ee   # 50041
git cat-file blob 17c6a58963ee1b3bac733afc28afde6fc36316ee > %TEMP%\raw.bin
Get-FileHash %TEMP%\raw.bin -Algorithm SHA256   # 444338fd6741f55c0ac32a1e70df0683fed795e2a51f1de775acaf094b2b1e03
```

Equivalent fetch-back verification for every published errata file:

```
git -C <repo> rev-parse HEAD:AC11_SOURCE_OF_TRUTH_RECONCILIATION_2027-01-01/<file>
git -C <repo> cat-file -s <blob>
git -C <repo> cat-file blob <blob> > <file>.fetched && Get-FileHash <file>.fetched -Algorithm SHA256
```

## 10. Final confirmatory authorization state

All normative preconditions for confirmatory execution remain unmet (STOP = ACTIVE; Research Status = PAUSED; `can_run_confirmatory` = NOT ALLOW; `owner_approval` = false; D9 = PENDING; VALID_LOCK NOT PROVISIONED; source lineage unreconciled; multiplicity not frozen; delta/power unresolved; HAC Inf SE defect present; `stop_invalid_fraction_max` unwired; F-M02 owner acceptance pending).

`AC-11 CONFIRMATORY STATUS: NOT AUTHORIZED`

No Gate was invoked. No Registry or Holdout was accessed. No seeds were consumed. No production configuration was changed. This report does not approve D9 and does not authorize confirmatory execution.

## 11. Accompanying files in this directory

1. `FINAL_SOURCE_OF_TRUTH_RECONCILIATION.md` — this report
2. `RC2_CANDIDATE_COMPARISON.csv` — RC2 candidate comparison (manifests, ZIP identity)
3. `SOURCE_FILE_HASH_RECONCILIATION.csv` — nine-file hash reconciliation vs both candidate manifests
4. `GATE_SOURCE_IDENTITY.csv` — experiment_gate.py copies, runner import path, manifest coverage
5. `OWNER_DECISION_SOURCE_MAP.csv` — decision statuses, paths, blob SHAs, sizes, conflicts
6. `STATISTICAL_BLOCKERS.csv` — HAC Inf SE, stop_invalid_fraction_max, multiplicity, delta/power
7. `VALIDATION_BUNDLE_ERRATA.md` — Task D corrections (D.1–D.5)
8. `REMEDIATION_ACTION_MATRIX.csv` — required remediation actions with owners and statuses
9. `TEST_RESULTS.txt` — read-only reproduction results (PASS/FAIL per check)
10. `MANIFEST-SHA256.txt` — corrected manifest (manifest and sidecar excluded from payload)
11. `MANIFEST-SHA256.txt.sha256` — detached sidecar identifying the manifest

Status key used throughout: VERIFIED / PARTIALLY VERIFIED / NOT VERIFIED / CONFLICTED / BLOCKED BY OWNER / NOT AUTHORIZED.
