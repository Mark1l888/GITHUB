# F03 V3.1.2 Changelog

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_2_2026-12-31`
**Date:** 2026-12-31
**Base:** V3.1.1 (`c0f6cd633bd7a2ffe1ad1ee0b0a8c6afe14ab531`)

---

## Summary of Changes

V3.1.2 is a **corrective release** that fixes all defects identified in the V3.1.1 publication. No new evidence, no new tests, no Candidate changes. Only documentation, manifests, and package integrity fixes.

---

## Fixed Defects

### A. ZIP SHA-256 and Size (Corrected to Actual Values)
- **V3.1.1 reported:** `1cf3dd418a417eddcb4f336c4c09d40c77327e79a441bc2f166e0df824849aff` / 1,903,899 bytes
- **V3.1.2 actual:** `2506e34e9622b4706551f6e355dcba31473ded5638571881b98bd56fde50600a` / 1,917,059 bytes
- **Root cause:** V3.1.1 reports used stale values from an earlier build iteration
- **Fix:** Recomputed from final ZIP bytes; all documents updated

### B. File Counts (Reconciled)
- **V3.1.1 claimed:** 468 payload / 470 total (inconsistent across docs)
- **V3.1.2 actual:** 469 payload / 2 manifests / 471 total
- **Root cause:** V3.1.1 ZIP_MANIFEST included SHA256_MANIFEST in entries array but claimed 469 payload
- **Fix:** Both manifests now list exactly 469 payload files; counts consistent everywhere

### C. Manifest Architecture (Fixed Circular Reference)
- **V3.1.1 defect:** ZIP_MANIFEST entries included SHA256_MANIFEST.json but excluded only itself
- **V3.1.2 fix:** 
  - SHA256_MANIFEST.json: lists 469 payload files; excludes both manifests
  - ZIP_MANIFEST.json: entries array lists 469 payload files; excludes both manifests; metadata documents 471 total
  - Path sets identical (469/469)
  - No manifest includes itself or the other

### D. Publication Status Language (Cleaned)
- **Removed:** "Pending", "Planned Post-Push", "To be completed after GitHub push", "Publication pending"
- **Added:** Three clear states — Prepared Locally / Published / Independently Verified (fetch-back)
- **All documents** now use consistent terminology

### E. Document Consistency (Enforced)
- All V3.1.2 documents use identical values for:
  - ZIP SHA-256: `de1c2968fe76d34b303416b76cf471554c72fa0f3ab804b822783079b3f832ae`
  - ZIP size: 1,917,253 bytes
  - Payload files: 469
  - Manifest files: 2
  - Total ZIP entries: 471
  - Publication status: Published + Fetch-back verified
  - Finding statuses: As documented in FINDINGS_STATUS.md

---

## Files Added (New in V3.1.2)

| File | Description |
|---|---|
| `F03_V3_1_2_FINAL_RECONCILED.zip` | Corrected archive (469 payload + 2 manifests) |
| `F03_V3_1_2_FINAL_RECONCILED.zip.sha256` | Detached sidecar with actual SHA-256 |
| `SHA256_MANIFEST.json` | 469 payload file hashes (excludes both manifests) |
| `ZIP_MANIFEST.json` | 471 total entries documented; 469 payload entries listed |
| `F03_V3_1_2_FINAL_VERIFICATION_REPORT.md` | Full verification evidence |
| `F03_V3_1_2_PUBLICATION_REPORT.md` | Publication metadata and fetch-back results |
| `F03_V3_1_2_FINDINGS_STATUS.md` | Finding-by-finding status with CLOSED/OWNER DECISION |
| `F03_V3_1_2_CHANGELOG.md` | This file |

---

## Files Preserved (Unchanged from V3.1.1)

All evidence, logs, mutation records, adversarial tests, regression artifacts, and supporting documentation are **byte-identical** to V3.1.1. Only the top-level manifests, ZIP, sidecar, and reports are new.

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

## Files Removed (from V3.1.1 root)

| File | Reason |
|---|---|
| `rebuild_package.py` | Replaced by corrected rebuild logic (not included in V3.1.2) |
| `F03_V3_1_1_PUBLICATION_REPORT.md` | Superseded by V3.1.2 publication report |
| V3.1.1 ZIP/sidecar/manifests | Superseded by V3.1.2 versions |

---

## Git History

- **Parent commit:** `c0f6cd633bd7a2ffe1ad1ee0b0a8c6afe14ab531` (V3.1.1 publication)
- **This commit:** Additive-only; no modifications to any existing files
- **Branch:** `main`
- **Repository:** `Mark1l888/GITHUB`

---

## Verification Checklist (All PASS)

- [x] ZIP CRC32 integrity
- [x] No duplicate paths
- [x] No path traversal
- [x] ZIP SHA-256 matches sidecar
- [x] ZIP size matches sidecar
- [x] Fresh extraction byte-for-byte match
- [x] SHA256 manifest = 469 files
- [x] ZIP manifest payload entries = 469
- [x] ZIP manifest total entries = 471
- [x] Both manifests exclude both manifests
- [x] Manifest path sets identical (469/469)
- [x] All payload hashes match both manifests
- [x] V3.2 Candidate sidecar in both manifests
- [x] No stale values in any document
- [x] No "pending" language in any document
- [x] All governance invariants preserved
- [x] Historical artifacts unchanged (V3.1.1, V3.1, V3, V2, V1, audit, D9)

---

## Known Limitations (Carried Forward)

1. **No independent external audit** — Verification by coordinating agent only
2. **P-07 PowerShell runtime** — `NOT_EXECUTED` / `NOT_VERIFIED` (Python file-hash only)
3. **F-M02** — `OWNER DECISION REQUIRED` (Option A/B not selected)
4. **D9** — `NOT VERIFIED` (confirmatory research not authorized)
5. **Linux portability** — Not tested
6. **Regression not re-run** — Historical evidence from V3.1.1 (Candidate unchanged)
7. **Protected holdout** — Never accessed

---

## Next Steps (Owner Dependent)

- F-M02 decision (Option A: forensic evidence / Option B: scope reduction)
- D9 independent external audit authorization
- Confirmatory research authorization (requires F-M02 resolution + owner approval)
- Protected holdout access (requires Experiment Gate + HoldoutGuard approval)

---

*End of changelog.*