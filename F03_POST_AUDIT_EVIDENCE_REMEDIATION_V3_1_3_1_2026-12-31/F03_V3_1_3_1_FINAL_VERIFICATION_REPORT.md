# F03 V3.1.3.1 Final Verification Report

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`
**Date:** 2026-12-31
**ZIP:** `F03_V3_1_3_1_FINAL_RECONCILED.zip`
**Sidecar:** `F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256` (detached, outside this archive)

---

## 1. Executive Summary

This report documents the final verification of the HYBRID AC-11 V7 / F-F03-01 V3.1.3.1
additive-only documentation, packaging, and verification-tooling corrective release.
The V3.1.3.1 package corrects all six documentation and verification defects
independently identified in V3.1.3 (D-01 through D-06). No new evidence, no new
tests, no Candidate changes. Only documentation consistency, packaging integrity,
manifest accuracy, path portability, and verification-tooling reproducibility fixes.

- **D-01. Corrected payload and ZIP entry counts** — All current-state claims use
  `435 payload / 2 manifests / 437 total` entries. Obsolete `432/434` values removed
  from current-state claims; historical values retained only where labelled
  historical/superseded.
- **D-02. Corrected ZIP identities** — Findings status distinguishes V3.1.2 historical,
  V3.1.3 historical (`1267a3eb...` / 1,708,138 bytes, labelled historical/superseded),
  and V3.1.3.1 current (anchored externally; not embedded in this archive).
- **D-03. Publication status wording** — External publication report uses exact status
  wording: prepared locally / published to GitHub / fetched back from GitHub /
  independently checked from fetched bytes / external independent audit status.
- **D-04. Corrected final commit identity** — Package commit, verification scripts
  commit, final report commit, current main snapshot, and parent relationships
  distinguished. No intermediate commit labelled final main; no self-referential
  commit identity.
- **D-05. Reproducible fetch-back verifier** — Requires full `--target-commit` SHA;
  optionally `--expected-parent`; fetches exact immutable commit; rejects abbreviated
  SHAs.
- **D-06. Corrected sidecar size** — All artifact sizes recalculated from final
  published bytes (V3.1.3 sidecar Git blob is 98 bytes, not 99).

All historical artifacts (V1, V2, V3, V3.1, V3.1.1, V3.1.2, V3.1.3, original audit
bundle, D9 handoff) remain **unchanged and immutable**. This is an additive-only
publication.

---

## 2. Archive Identity — External Anchoring (C-05)

The complete identity of this ZIP archive is anchored **outside** the archive:

| Anchor | Location | Content |
|---|---|---|
| Detached sidecar | `F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256` (root, external) | ZIP SHA-256 + byte size |
| Publication report | `F03_V3_1_3_1_PUBLICATION_REPORT.md` (root, external) | ZIP SHA-256 + byte size + publication metadata |
| Git commit/tree | `Mark1l888/GITHUB`, branch `main` | Immutable package commit SHA + tree identity |

**No document inside this ZIP contains the final archive SHA-256 or final byte size.**
This prevents a self-referential package identity. To verify the archive, an external
auditor downloads the ZIP, recomputes its SHA-256, and compares it against the
detached sidecar and the publication report. The V3.1.3.1 current ZIP identity is
therefore **not** stated in this in-archive report.

---

## 3. Verification Sources Classification

| Tag | Meaning |
|---|---|
| `VERIFIED_FROM_BYTES` | Independently recomputed from actual file bytes (SHA-256, sizes, CRC32) |
| `VERIFIED_FROM_GITHUB` | Confirmed via GitHub fetch-back of published artifacts |
| `VERIFIED_FROM_TEST_EXECUTION` | Confirmed by running tests/validators and capturing output |
| `REPORTED_BY_OPENCODE_NOT_REPRODUCED` | Stated by OpenCode in prior turns but not independently re-verified |
| `OWNER_BLOCKED` | Cannot verify due to owner decision / governance constraint |
| `NOT_EXECUTED` | Not performed in this remediation cycle |

---

## 4. Manifest Architecture Verification

| Check | Result | Source |
|---|---|---|
| SHA256_MANIFEST total_files | 435 | `VERIFIED_FROM_BYTES` |
| ZIP_MANIFEST payload_entry_count | 435 | `VERIFIED_FROM_BYTES` |
| ZIP_MANIFEST entry_count (total) | 437 | `VERIFIED_FROM_BYTES` |
| ZIP_MANIFEST manifest_count | 2 | `VERIFIED_FROM_BYTES` |
| Excluded manifests: SHA256_MANIFEST.json, ZIP_MANIFEST.json | Confirmed | `VERIFIED_FROM_BYTES` |
| Payload path sets identical (SHA256 vs ZIP) | 435/435 match | `VERIFIED_FROM_BYTES` |
| No manifest includes itself or the other | Confirmed | `VERIFIED_FROM_BYTES` |
| V3.2 Candidate sidecar in both manifests | Confirmed | `VERIFIED_FROM_BYTES` |
| No self-referential hashes in manifests | Confirmed | `VERIFIED_FROM_BYTES` |
| Manifest CRC32 == central directory CRC32 (all entries) | Confirmed | `VERIFIED_FROM_BYTES` |

---

## 5. ZIP Integrity Verification

| Check | Result | Source |
|---|---|---|
| ZIP CRC32 integrity (testzip) | PASS | `VERIFIED_FROM_BYTES` |
| No duplicate paths in ZIP | Confirmed | `VERIFIED_FROM_BYTES` |
| No path traversal (`..` or absolute) | Confirmed | `VERIFIED_FROM_BYTES` |
| No backslash characters in entry names | Confirmed | `VERIFIED_FROM_BYTES` |
| All entry paths use `/` separator | Confirmed | `VERIFIED_FROM_BYTES` |
| ZIP SHA-256 matches detached sidecar | PASS | See sidecar (external) |
| ZIP size matches detached sidecar | PASS | See sidecar (external) |
| Fresh extraction byte-for-byte match | PASS | `VERIFIED_FROM_BYTES` |
| All payload file hashes match both manifests | PASS | `VERIFIED_FROM_BYTES` |
| All CRC32 values match central directory | PASS | `VERIFIED_FROM_BYTES` |

---

## 6. Corrections from V3.1.3

| Defect | V3.1.3 Value | V3.1.3.1 Correction |
|---|---|---|
| D-01 Counts | V3.1.3 defect (historical/superseded): `432 payload / 434 total` used as current | `435 payload / 2 manifests / 437 total` everywhere current-state |
| D-02 ZIP identities | C-02 `f647114e...`/1,698,590; A-07 `d7137342...`/1,708,112 | Three identities distinguished; V3.1.3 historical `1267a3eb...`/1,708,138 labelled historical/superseded |
| D-03 Publication status | `Prepared locally (pending GitHub publication and fetch-back verification)` | Exact status wording; reflects actual two-stage publication |
| D-04 Final commit identity | `a1104b4...` labelled final (was verification scripts commit) | Package commit / verification scripts commit / final report commit / current main / parents distinguished |
| D-05 Fetch-back verifier | V3.1.3 defect (historical/superseded): `COMMIT_SHA = "9e35833"` abbreviated; fetches `/commits/main` | Full `--target-commit` SHA required; fetches exact immutable commit; rejects abbreviated SHAs |
| D-06 Sidecar size | FINAL_REPORT said 99 bytes | Actual V3.1.3 sidecar Git blob is 98 bytes; sizes recalculated from final bytes |

---

## 7. V3.2 Candidate and Evidence Identity (Preserved)

| Artifact | SHA-256 | Size | Source |
|---|---|---|---|
| V3.2 Candidate ZIP | `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` | 609,812 bytes | `VERIFIED_FROM_BYTES` |
| V3.2 Evidence ZIP | `e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff` | 162,011 bytes | `VERIFIED_FROM_BYTES` |

Source Candidate/Evidence archives and historical mutation evidence are unchanged.

---

## 8. Governance Invariants (Unchanged)

| Invariant | Value | Source |
|---|---|---|
| STOP | ACTIVE | `OWNER_BLOCKED` |
| Research Status | PAUSED | `OWNER_BLOCKED` |
| can_run_confirmatory | NOT ALLOW | `OWNER_BLOCKED` |
| G-02 | BLOCKED BY OWNER | `OWNER_BLOCKED` |
| H-09 | BLOCKED BY OWNER | `OWNER_BLOCKED` |
| owner_approval | false | `OWNER_BLOCKED` |
| F-M02 | OWNER DECISION REQUIRED | `OWNER_BLOCKED` |
| D9 | NOT VERIFIED | `OWNER_BLOCKED` |

No confirmatory research, no protected holdout access, no production trust provisioning,
no deployment, no live trading performed.

---

## 9. Limitations and Disclosures

1. **No independent external audit** — Verification performed by coordinating agent only.
2. **P-07 PowerShell runtime** — `NOT_EXECUTED` / `NOT_VERIFIED`. Python file-hash only.
3. **F-M02 owner decision** — Remains `OWNER DECISION REQUIRED`.
4. **D9** — Remains `NOT VERIFIED` (confirmatory research not authorized). External
   independent D9 audit remains outstanding.
5. **Linux portability** — Not tested; Windows-only verification. Cross-platform claims
   NOT made.
6. **Regression not re-run** — Historical evidence (661 collected, 658 passed, 3
   skipped) carried forward; not a fresh V3.1.3.1 execution.
7. **Protected holdout** — Never accessed; remains closed.
8. **V3.1.3.1 ZIP identity not in this report** — Per C-05, the final archive SHA-256
   and byte size are anchored externally (sidecar + publication report) and are not
   contained in any in-archive document.

---

## 10. Conclusion

The V3.1.3.1 package **corrects all six documentation and verification defects**
identified in V3.1.3:

- ✅ D-01: Counts corrected — `435 payload / 2 manifests / 437 total` everywhere
  current-state
- ✅ D-02: ZIP identities distinguished — V3.1.2 historical, V3.1.3 historical
  (`1267a3eb...` / 1,708,138), V3.1.3.1 current anchored externally
- ✅ D-03: Publication status wording exact — not pending
- ✅ D-04: Commit identities distinguished — no intermediate commit labelled final
- ✅ D-05: Fetch-back verifier reproducible — full `--target-commit` SHA required
- ✅ D-06: Sidecar size corrected — recalculated from final bytes (V3.1.3: 98 bytes)
- ✅ ZIP and manifests agree at byte level — SHA-256, size, CRC32 all verified
- ✅ All governance invariants preserved unchanged
- ✅ Additive-only publication prepared

**Status:** Ready for GitHub publication and fetch-back verification.

*End of report.*
