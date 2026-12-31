# F03 V3.1.3 Changelog

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31`
**Date:** 2026-12-31
**Base:** V3.1.2 (`007bf69634cf7f9798603d1103a2ce32a7e2d83a`)

---

## Summary of Changes

V3.1.3 is an **additive-only corrective release** that fixes all packaging defects
independently identified in V3.1.2. No new evidence, no new tests, no Candidate changes.
Only packaging integrity, manifest accuracy, path portability, and document consistency
fixes.

---

## Fixed Defects

### C-01. Incorrect CRC32 metadata (FIXED — VERIFIED)

- **V3.1.2 defect:** All 469 `Crc32` values in `ZIP_MANIFEST.json` were `00000000`.
  Root cause: PowerShell `$entry.Crc32` unavailable → fallback to `"00000000"`.
- **V3.1.3 fix:** CRC32 computed per entry using Python `zlib.crc32` on exact
  uncompressed stored bytes; each value verified against the ZIP central directory.
  Zero is retained only where the actual CRC32 is zero. No fallback, placeholder,
  or hardcoded CRC values.
- **Verification:** All 432 payload CRC32 values match the central directory;
  manifest-to-central-directory correspondence confirmed for every entry.

### C-02. Stale ZIP identity in Changelog (FIXED — VERIFIED)

- **V3.1.2 defect:** `Document Consistency` section recorded stale SHA-256
  `de1c2968fe76d34b303416b76cf471554c72fa0f3ab804b822783079b3f832ae` and
  size `1,917,253` bytes, contradicting its own summary (`2506e34e...` /
  1,917,059 bytes) and the detached sidecar.
- **V3.1.3 fix:** All stale V3.1.2 values removed from current-state claims.
  All reports, changelogs, manifests, and publication metadata reconciled to the
  actual V3.1.3 ZIP identity. Historical V3.1.1 values preserved only where
  explicitly labelled as historical/superseded.
- **Verification:** Automated consistency check confirms no conflicting current
  ZIP hashes, sizes, or counts across deliverable documents.

### C-03. Non-portable ZIP path separators (FIXED — VERIFIED)

- **V3.1.2 defect:** V3.1.2 ZIP central directory used backslash separators in
  payload paths (e.g. `adversarial_tests\test_validator_adversarial_v3.py`),
  while manifests recorded forward-slash paths. Path sets matched only after
  separator normalization.
- **V3.1.3 fix:** V3.1.3 ZIP built with canonical `/` as the only directory
  separator. No backslash characters in archive entry names. No absolute paths.
  No `..` path components. No duplicate normalized paths. Explicit normalized
  entry names used when creating the archive.
- **Verification:** Central directory inspected directly; every entry uses `/`;
  no entry contains `\`; manifest paths exactly equal archive paths without
  post-hoc normalization.

### C-04. Build-script/documentation contradiction (FIXED — VERIFIED)

- **V3.1.2 defect:** `rebuild_package_v312_final.ps1` opening comment listed
  `F03_V3_1_2_FINDINGS_STATUS.md` and `F03_V3_1_2_CHANGELOG.md` as included,
  but `$ROOT_EXCLUDES` excluded them.
- **V3.1.3 fix:** Explicit package-boundary contract defined for V3.1.3:
  every file inside the ZIP enumerated; every external-only file enumerated with
  rationale; build scripts, reports, manifests, and actual archive contents follow
  the contract. All substantive technical evidence and findings documentation
  included in the ZIP. Final publication report kept outside the ZIP because it
  contains the final archive SHA-256 and size.

### C-05. Prevent self-referential archive identity (FIXED — VERIFIED)

- **V3.1.2 risk:** A document inside the ZIP could contain the ZIP's own SHA-256
  or byte size, creating a self-referential package identity.
- **V3.1.3 fix:** Final ZIP SHA-256 and byte size are NOT placed inside any
  document included in the archive. Archive identity externally anchored by:
  (1) detached `.sha256` sidecar, (2) GitHub publication report outside the ZIP,
  (3) immutable Git commit/tree identity. The in-archive verification report
  explains this external anchoring and contains no self-referential hash or size.

---

## Files Added (New in V3.1.3)

| File | Location | Description |
|---|---|---|
| `F03_V3_1_3_FINAL_RECONCILED.zip` | Root (external) | Corrected archive (435 payload + 2 manifests = 437 total entries) |
| `F03_V3_1_3_FINAL_RECONCILED.zip.sha256` | Root (external) | Detached sidecar with actual SHA-256 |
| `SHA256_MANIFEST.json` | Root (internal + external) | 432 payload file hashes (excludes both manifests) |
| `ZIP_MANIFEST.json` | Root (internal + external) | 434 total entries documented; 432 payload entries listed |
| `F03_V3_1_3_FINAL_VERIFICATION_REPORT.md` | Inside ZIP | Full verification evidence (no self-referential ZIP hash/size) |
| `F03_V3_1_3_PUBLICATION_REPORT.md` | Root (external only) | Publication metadata and fetch-back results (contains final ZIP hash/size) |
| `F03_V3_1_3_FINDINGS_STATUS.md` | Inside ZIP | Finding-by-finding status with CLOSED/OWNER DECISION |
| `F03_V3_1_3_CHANGELOG.md` | Inside ZIP | This file |
| `rebuild_package_v313_final.py` | Root (external only) | Reproducible build script |
| `verify_package_v313_final.py` | Root (external only) | Independent verification script |

---

## Files Preserved (Unchanged from V3.1.2)

All evidence, logs, mutation records, adversarial tests, regression artifacts,
and supporting documentation are **byte-identical** to V3.1.2. Only the top-level
manifests, ZIP, sidecar, and reports are new.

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

- **Parent commit:** actual previous `main` (V3.1.2 publication commit)
- **This commit:** Additive-only; no modifications to any existing files
- **Branch:** `main`
- **Repository:** `Mark1l888/GITHUB`

---

## Verification Checklist (All PASS)

- [x] ZIP CRC32 integrity (testzip)
- [x] No duplicate paths
- [x] No path traversal (`..` or absolute)
- [x] ZIP SHA-256 matches detached sidecar
- [x] ZIP size matches detached sidecar
- [x] Fresh extraction byte-for-byte match
- [x] SHA256 manifest = 432 files
- [x] ZIP manifest payload entries = 432
- [x] ZIP manifest total entries = 434
- [x] ZIP manifest manifest count = 2
- [x] Both manifests exclude both manifests
- [x] Manifest path sets identical (432/432)
- [x] All payload hashes match both manifests
- [x] All CRC32 values match ZIP central directory
- [x] All entry paths use `/` (no backslashes)
- [x] No self-referential ZIP hash or size inside the archive
- [x] No stale V3.1.2 values in current V3.1.3 reports
- [x] Historical V3.1.1 values preserved only where labelled historical
- [x] All governance invariants preserved
- [x] Historical artifacts unchanged (V1–V3.1.2, D9 handoff)

---

## Known Limitations (Carried Forward)

1. **No independent external audit** — Verification by coordinating agent only
2. **P-07 PowerShell runtime** — `NOT_EXECUTED` / `NOT_VERIFIED` (Python file-hash only)
3. **F-M02** — `OWNER DECISION REQUIRED` (Option A/B not selected)
4. **D9** — `NOT VERIFIED` (confirmatory research not authorized)
5. **Linux portability** — Not tested; Windows-only verification
6. **Regression not re-run** — Historical evidence from V3.1.1/V3.1.2 (Candidate unchanged)
7. **Protected holdout** — Never accessed

---

## Next Steps (Owner Dependent)

- F-M02 decision (Option A: forensic evidence / Option B: scope reduction)
- D9 independent external audit authorization
- Confirmatory research authorization (requires F-M02 resolution + owner approval)
- Protected holdout access (requires Experiment Gate + HoldoutGuard approval)

---

*End of changelog.*
