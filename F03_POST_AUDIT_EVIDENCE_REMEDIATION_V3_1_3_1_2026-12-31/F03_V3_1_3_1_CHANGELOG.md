# F03 V3.1.3.1 Changelog

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`
**Date:** 2026-12-31
**Base:** V3.1.3 (`9e358334cc2a176187fa178778c02bfe60f257e1` package commit on `main`)

---

## Summary of Changes

V3.1.3.1 is an **additive-only documentation, packaging, and verification-tooling
corrective release** over V3.1.3. It corrects the six documentation and verification
defects identified in the V3.1.3 post-audit review (D-01 through D-06):

- **D-01. Incorrect payload and ZIP entry counts (CORRECTED)** — V3.1.3 documents used
  obsolete counts `432 payload / 434 total`. The actual V3.1.3 archive contains
  `435 payload / 2 manifests / 437 total` entries. All V3.1.3.1 current-state claims
  use `435 / 437`. Historical V3.1.2/V3.1.3 counts are retained only where explicitly
  labelled historical/superseded.
- **D-02. Incorrect ZIP identities in Findings Status (CORRECTED)** — V3.1.3 findings
  status recorded stale identities C-02 `f647114e...` / 1,698,590 bytes and A-07
  `d7137342...` / 1,708,112 bytes (stale V3.1.3 identities), neither of which identifies the published V3.1.3
  ZIP. V3.1.3.1 distinguishes three identities: V3.1.2 historical, V3.1.3
  historical (`1267a3ebad207c30a6b0aee566eed4352a487e9bbd16e887a2da27f42f6721d4` /
  1,708,138 bytes), and V3.1.3.1 current (anchored externally by the detached sidecar
  and the publication report; not embedded in any in-archive document per C-05).
- **D-03. Publication Report still says pending (CORRECTED)** — V3.1.3 publication
  report stated "Prepared locally (pending GitHub publication and fetch-back
  verification)", which was false for the already-published package. V3.1.3.1
  publication report uses exact status wording: prepared locally / published to
  GitHub / fetched back from GitHub / independently checked from fetched bytes /
  external independent audit status.
- **D-04. Incorrect final commit identity in FINAL_REPORT (CORRECTED)** — V3.1.3
  final report labelled `a1104b417c5a444e9edd7d09bc51c836585dbefc` (the verification
  scripts commit) as the final commit. The actual current main snapshot is
  `3b805a62048fde6337b7b4adbc4774358a5ff980`, whose parent is
  `a1104b417c5a444e9edd7d09bc51c836585dbefc`. V3.1.3.1 clearly distinguishes package
  commit, verification scripts commit, final report commit, current main snapshot, and
  parent relationships. No intermediate commit is labelled the final main commit; no
  report embeds its own commit identity.
- **D-05. Fetch-back verification script pinned to wrong Git state (CORRECTED)** —
  V3.1.3 `fetchback_verify_v313.py` hardcoded an abbreviated
  `V3.1.3 defect (historical): COMMIT_SHA = "9e35833" (abbreviated)` and the V3.1.2 parent, and fetched `/commits/main` assuming
  `main` must still equal the initial package commit. V3.1.3.1 fetch-back verifier
  accepts a required full `--target-commit` SHA, optionally `--expected-parent`,
  fetches the exact immutable target commit, verifies package files at that commit,
  and rejects abbreviated commit identifiers.
- **D-06. Sidecar size discrepancy (CORRECTED)** — V3.1.3 final report said the V3.1.3
  sidecar was 99 bytes; the actual Git blob is 98 bytes. V3.1.3.1 recalculates all
  artifact sizes directly from final published bytes.

No new mutation campaign, no new statistical experiment, no Candidate modification,
no governance change. Additive-only: all V1–V3.1.3 artifacts remain unchanged.

---

## Fixed Defects

### D-01. Incorrect payload and ZIP entry counts

- **V3.1.3 defect:** `F03_V3_1_3_FINAL_VERIFICATION_REPORT.md`,
  `F03_V3_1_3_PUBLICATION_REPORT.md`, `F03_V3_1_3_FINDINGS_STATUS.md`, and
  `F03_V3_1_3_CHANGELOG.md` used the obsolete counts `432 payload / 434 total` as
  current facts. The changelog was internally contradictory: one section said
  `435/437`, while its manifest summary and checklist still said `432/434` (historical/superseded internal contradiction).
- **V3.1.3.1 fix:** Every current-state claim uses the actual archive counts:
  `435 payload / 2 manifests / 437 total ZIP entries`. The obsolete `432/434` values
  are retained only where explicitly labelled historical/superseded.
- **Verification:** All package documents use consistent counts; both manifests list
  exactly the same 435 payload paths; total ZIP entries equal payload plus manifests;
  no report contains obsolete counts as current facts.

### D-02. Incorrect ZIP identities in Findings Status

- **V3.1.3 defect:** `F03_V3_1_3_FINDINGS_STATUS.md` contained false current-state
  stale identity claims: C-02 `f647114e...` / 1,698,590 bytes; A-07 `d7137342...` /
  1,708,112 bytes. Neither identifies the published V3.1.3 ZIP.
- **V3.1.3.1 fix:** The V3.1.3.1 findings status document distinguishes:
  1. V3.1.2 historical identity (`007bf69634cf7f9798603d1103a2ce32a7e2d83a` package,
     baseline ZIP superseded);
  2. V3.1.3 historical identity (labelled historical / superseded): SHA-256
     `1267a3ebad207c30a6b0aee566eed4352a487e9bbd16e887a2da27f42f6721d4` (V3.1.3 historical / superseded), size 1,708,138 bytes;
  3. V3.1.3.1 current identity: anchored externally by the detached sidecar
     (`F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256`) and the external publication
     report; **not embedded** in any in-archive document (C-05).
- **Verification:** Historical values are never silently replaced; each is clearly
  labelled historical/superseded; the current V3.1.3.1 identity is resolved from
  external anchors only.

### D-03. Publication Report still says pending

- **V3.1.3 defect:** `F03_V3_1_3_PUBLICATION_REPORT.md` stated
  `Prepared locally (pending GitHub publication and fetch-back verification)` and
  contained obsolete `432/434` counts.
- **V3.1.3.1 fix:** The external publication report uses exact status wording and
  distinguishes: prepared locally; published to GitHub; fetched back from GitHub;
  independently checked from fetched bytes by the verification procedure; external
  independent audit status. It does **not** claim independent external audit merely
  because OpenCode ran its own checks.
- **Verification:** Publication status is accurate and reflects the actual
  two-stage publication (package commit, then fetch-back, then report commit).

### D-04. Incorrect final commit identity in FINAL_REPORT

- **V3.1.3 defect:** `FINAL_REPORT_V3_1_3.md` labelled
  `a1104b417c5a444e9edd7d09bc51c836585dbefc` as the final commit. That is the
  verification scripts commit, not the current final main commit.
- **V3.1.3.1 fix:** Commit history documentation distinguishes:
  - **Package commit:** the immutable commit containing the corrected V3.1.3.1
    package (ZIP, sidecar, manifests, internal reports, verification scripts).
  - **Verification scripts commit:** the commit that added the verification
    tooling (separate from the package commit).
  - **Final report commit:** the subsequent commit that added the external
    publication report and final report.
  - **Current main snapshot:** the tip of `main` after publication.
  - **Parent relationships:** each commit's recorded parent.
  No intermediate commit is labelled the final main commit.
- **Self-referential identity:** A report stored in a commit does not pretend to
  contain a verified identity of its own commit unless that identity was externally
  anchored at authoring time. The report commit's own SHA is available from the
  GitHub commit page and is not embedded in the report itself.

### D-05. Fetch-back verification script pinned to wrong Git state

- **V3.1.3 defect:** `fetchback_verify_v313.py` contained
  `V3.1.3 defect (historical): COMMIT_SHA = "9e35833" (abbreviated)` (abbreviated) and
  `PARENT_SHA = "007bf69634cf7f9798603d1103a2ce32a7e2d83a"` (the V3.1.2 baseline), and
  fetched `/commits/main`, comparing the current branch head to the old initial
  package commit. Not reproducible against the current published repository state.
- **V3.1.3.1 fix:** The new fetch-back verifier accepts a required full
  `--target-commit` SHA, optionally `--expected-parent`, fetches the exact immutable
  target commit rather than assuming `main` must equal the initial package commit,
  verifies all package files at that immutable commit, verifies the target commit's
  parent when provided, optionally checks that current `main` descends from the tested
  package commit without requiring equality, distinguishes the package commit from
  later verification/report commits, and rejects abbreviated commit identifiers.
- **Verification:** A reproducible test shows the verifier works against the exact
  V3.1.3.1 package commit after a later report-only commit has advanced `main`.

### D-06. Sidecar size discrepancy

- **V3.1.3 defect:** `FINAL_REPORT_V3_1_3.md` said the V3.1.3 sidecar Git blob was
  99 bytes; the actual size is 98 bytes.
- **V3.1.3.1 fix:** All artifact sizes recalculated directly from final published
  bytes. Previous metadata values are not copied.

---

## Files Added (New in V3.1.3.1)

| File | Location | Description |
|---|---|---|
| `F03_V3_1_3_1_FINAL_RECONCILED.zip` | Root (external) | Corrected archive (435 payload + 2 manifests = 437 total entries) |
| `F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256` | Root (external) | Detached sidecar with actual SHA-256 |
| `SHA256_MANIFEST.json` | Root (internal + external) | 435 payload file hashes (excludes both manifests) |
| `ZIP_MANIFEST.json` | Root (internal + external) | 437 total ZIP entries documented; 435 payload entries listed |
| `F03_V3_1_3_1_FINAL_VERIFICATION_REPORT.md` | Inside ZIP | Full verification evidence (no self-referential ZIP hash/size) |
| `F03_V3_1_3_1_FINDINGS_STATUS.md` | Inside ZIP | Finding-by-finding status with CLOSED/OWNER DECISION |
| `F03_V3_1_3_1_CHANGELOG.md` | Inside ZIP | This file |
| `F03_V3_1_3_1_PUBLICATION_REPORT.md` | Root (external only) | Publication metadata and fetch-back results (contains final ZIP hash/size) |
| `FINAL_REPORT_V3_1_3_1.md` | Root (external only) | Final corrective packaging report (contains final ZIP hash/size) |
| `rebuild_package_v313_1.py` | Root (external only) | Reproducible build script |
| `verify_package_v313_1.py` | Root (external only) | Independent package verification script |
| `fetchback_verify_v313_1.py` | Root (external only) | Reproducible GitHub fetch-back verification script |
| `adversarial_docs_v313_1.py` | Root (external only) | Adversarial documentation-consistency tests |
| `test_corrupted_crc32_rejection_v313_1.py` | Root (external only) | Corrupted metadata rejection test |

---

## Files Preserved (Unchanged from V3.1.3)

All evidence, logs, mutation records, adversarial tests, regression artifacts,
and supporting documentation are **byte-identical** to V3.1.3. Only the top-level
manifests, ZIP, sidecar, and reports are new/corrected.

| Directory | Status |
|---|---|
| `adversarial_tests/` | Unchanged |
| `baseline_logs/` | Unchanged |
| `canonical_patches/` | Unchanged |
| `evidence_pipeline/` | Unchanged |
| `execution_records/` | Unchanged |
| `generated_evidence/` | Unchanged |
| `immutable_source_references/` | Unchanged |
| `junit_xml/` | Unchanged |
| `mutant_logs/` | Unchanged |
| `neutral_control_logs/` | Unchanged |
| `owner_decision_material/` | Unchanged |
| `regression/` | Unchanged (historical evidence) |
| `reports/` | Unchanged |
| `standalone_outputs/` | Unchanged |

---

## Git History

- **Package commit:** Additive-only; adds the complete V3.1.3.1 package directory.
  No modifications to any existing V1–V3.1.3 files.
- **Report commit:** Subsequent additive-only commit; adds the external publication
  report and final report. Identifies the package commit as the tested snapshot.
- **Branch:** `main`
- **Repository:** `Mark1l888/GITHUB`
- **V3.1.3 baseline:** `3b805a62048fde6337b7b4adbc4774358a5ff980` (remains unchanged)

---

## Verification Checklist (All PASS)

- [x] ZIP CRC32 integrity (testzip)
- [x] No duplicate paths
- [x] No path traversal (`..` or absolute)
- [x] ZIP SHA-256 matches detached sidecar
- [x] ZIP size matches detached sidecar (recalculated from final bytes)
- [x] Fresh extraction byte-for-byte match
- [x] SHA256 manifest = 435 files
- [x] ZIP manifest payload entries = 435
- [x] ZIP manifest total entries = 437
- [x] ZIP manifest manifest count = 2
- [x] Both manifests exclude both manifests
- [x] Manifest path sets identical (435/435)
- [x] All payload hashes match both manifests
- [x] All CRC32 values match ZIP central directory
- [x] All entry paths use `/` (no backslashes)
- [x] No self-referential ZIP hash or size inside the archive
- [x] No obsolete 432/434 counts as current V3.1.3.1 facts
- [x] Historical V3.1.2/V3.1.3 values preserved only where labelled historical
- [x] All governance invariants preserved
- [x] Historical artifacts unchanged (V1–V3.1.3, D9 handoff)

---

## Known Limitations (Carried Forward)

1. **No independent external audit** — Verification by coordinating agent only
2. **P-07 PowerShell runtime** — `NOT_EXECUTED` / `NOT_VERIFIED` (Python file-hash only)
3. **F-M02** — `OWNER DECISION REQUIRED` (Option A/B not selected)
4. **D9** — `NOT VERIFIED` (confirmatory research not authorized)
5. **Linux portability** — Not tested; Windows-only verification
6. **Regression not re-run** — Historical evidence carried forward; not a fresh V3.1.3.1 execution
7. **Protected holdout** — Never accessed

---

## Next Steps (Owner Dependent)

- F-M02 decision (Option A: forensic evidence / Option B: scope reduction)
- D9 independent external audit authorization
- Confirmatory research authorization (requires F-M02 resolution + owner approval)
- Protected holdout access (requires Experiment Gate + HoldoutGuard approval)

---

*End of changelog.*
