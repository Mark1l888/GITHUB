# F-F03-01 V3.1.3.1 — Reconciliation Correction Findings (R-06, R-07, R-08)

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Date:** 2026-12-31  
**Status:** Corrections documented; corrective package published additively

---

## Summary of findings

| Finding | Title | Severity | Status | Correction |
|---|---|---|---|---|
| R-06 | Stale SHA-256 manifest entry for `V3_1_3_1_RECURSIVE_TREE_DIFF.json` | High | CORRECTED | Manifest entry updated to actual blob values: size 360436, SHA-256 `59db972a505d2bcd4baf7bd51533fa4cc32b438425fc385737e851b5864095ff`, Git blob SHA `fd1cf0a0a61e310b1bb284afe7b303eb9b81362f` |
| R-07 | Manifest sidecar checksum mismatch; wrong blob SHA attribution in prior report | High | CORRECTED | Sidecar recomputed from final manifest bytes (`e219163f…`); blob SHA attribution corrected: manifest blob = `15fa751c890a0f1f9737cd79423ee662ef566386`, `__pycache__` `.pyc` blob = `2068e3741eee439bc8f4c45b21e13a7592f15579` |
| R-08 | Incomplete recursive inventory validation in fetch-back verifier | High | CORRECTED | New verifier `fetchback_verify_immutable_commit_v2.py` implements `truncated` check, full inventory path/size/blob SHA comparison, per-file SHA-256 verification, ZIP payload verification, and 15 adversarial unit tests |

---

## R-06 — Stale SHA-256 manifest entry

### Defect

In `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_PUBLICATION_RECONCILIATION_2026-12-31/V3_1_3_1_RECONCILIATION_MANIFEST.json`, the entry for `V3_1_3_1_RECURSIVE_TREE_DIFF.json` contained incorrect data:

| Field | Published (incorrect) | Actual (from GitHub) |
|---|---|---|
| Size | 363266 bytes | 360436 bytes |
| SHA-256 | `b06453c05caa2fa6fd34c91a8855c3539bbab98121955f7f32f48d963c70ba4f` | `59db972a505d2bcd4baf7bd51533fa4cc32b438425fc385737e851b5864095ff` |
| Git blob SHA | — (not recorded) | `fd1cf0a0a61e310b1bb284afe7b303eb9b81362f` |

### Root cause

The manifest entry was populated from the modified local working-tree file
(363266 bytes, SHA-256 `b06453c0…`) rather than from the actual immutable Git
blob committed to the repository (360436 bytes, SHA-256 `59db972a…`). The
working-tree file differed from the committed blob, and the manifest was not
re-verified against the Git Data API after the file was modified in the working
tree.

### Correction

The corrective manifest `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json` records
the actual values obtained from the Git blob `fd1cf0a0a61e310b1bb284afe7b303eb9b81362f`:
- Size: 360436 bytes
- SHA-256: `59db972a505d2bcd4baf7bd51533fa4cc32b438425fc385737e851b5864095ff`
- Git blob SHA: `fd1cf0a0a61e310b1bb284afe7b303eb9b81362f`

The published reconciliation package V1 file is **not** modified.

---

## R-07 — Manifest sidecar checksum mismatch; wrong blob SHA attribution

### Defect 1: Sidecar checksum mismatch

The manifest blob `15fa751c890a0f1f9737cd79423ee662ef566386` (2564 bytes) has
actual SHA-256 `e219163f7e41743cdcaf72cd200631b47e5c5ab4563c102a59a47d741c44872d`,
but the sidecar `V3_1_3_1_RECONCILIATION_MANIFEST.json.sha256` contains
`ffb4620313b9a10aad0918c1fe3e0ec41c323c10628f4a038e0a406d3a97691a`,
which matches a modified working-tree copy (2600 bytes), not the committed
blob.

### Defect 2: Wrong blob SHA attribution in prior report

A previous report incorrectly attributed blob SHA
`2068e3741eee439bc8f4c45b21e13a7592f15579` to the manifest. That SHA is
actually the `__pycache__/test_fetchback_immutable_commit.cpython-312.pyc`
blob. The true manifest blob SHA is `15fa751c890a0f1f9737cd79423ee662ef566386`.

### Correction

- The corrective sidecar `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json.sha256` is
  computed from the final bytes of `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json`
  after the manifest content is finalised, guaranteeing an exact match.
- The corrective report explicitly documents the correct blob SHA attribution:
  manifest blob = `15fa751c890a0f1f9737cd79423ee662ef566386`; `__pycache__` `.pyc`
  blob = `2068e3741eee439bc8f4c45b21e13a7592f15579`.
- The sidecar is generated **after** the manifest content is fixed, not before.

The published reconciliation package V1 files are **not** modified.

---

## R-08 — Incomplete recursive inventory validation

### Defects in `fetchback_verify_immutable_commit.py`

1. After fetching the recursive Git tree, `tree_data["truncated"]` is not checked. A truncated tree would report an incomplete inventory as complete.
2. ZIP and sidecar presence is checked, but the full set of paths and blob SHAs is not compared against an independent expected inventory.
3. The verifier reports a file count but does not prove the complete inventory matches the expected inventory.
4. The SHA-256 manifest is used for path-set comparison, but individual per-file SHA-256 values for payload files are not verified.
5. Tests do not cover: `truncated=true`, missing `truncated` field, missing file, extra unexpected file, and incorrect blob SHA of an arbitrary non-ZIP file.

### Correction

The new verifier `fetchback_verify_immutable_commit_v2.py` implements:

- **F1. Immutable commit pinning**: `--target-commit` requires full 40-char SHA; commit object SHA is verified; `--expected-parent` requires full SHA and is checked against actual parent; raw URLs pin the SHA in the path (`/repos/<owner>/<repo>/<SHA>/<path>`); no `/main/` or `?ref=` for immutable fetch-back.
- **F2. Recursive tree integrity**: Fetch commit → read tree SHA → fetch recursive tree → require `truncated == false` (error if missing or `true`) → build exact inventory of all blob paths under the package directory → compare paths, sizes, and blob SHAs against expected inventory → error on missing/extra/modified files → not limited to ZIP and sidecar.
- **F3. Git blob verification**: Verify Git blob identity for ZIP and sidecar; cross-check Git Data API blob SHA against requested blob SHA; separate reporting of commit identity, tree identity, path→blob SHA inventory, raw file bytes SHA-256, and uncompressed ZIP payload SHA-256.
- **F4. ZIP payload verification**: Download ZIP via raw URL with SHA in path; verify SHA-256 and size; verify sidecar; `testzip()`; check 437 entries (435 payload + 2 manifests); check no duplicate paths, backslashes, absolute paths, drive/UNC paths, traversal components; verify identical path sets in both internal manifests; recompute SHA-256, size, CRC32 for each payload entry and cross-check against both internal manifests.
- **F5. Main ancestry**: `--check-main-descends` proves main descends from target without requiring SHA equality; NOT VERIFIED/FAIL if ancestry cannot be obtained from GitHub API.

### Unit tests (15 tests)

1. Reject SHA shorter than 40 characters
2. Reject incorrect expected parent
3. Raw URL with full target SHA in path
4. No `/main/` and no `?ref=` in immutable URLs
5. Reject `tree.truncated == true`
6. Reject missing `truncated` field
7. Reject incomplete inventory
8. Reject extra unexpected file
9. Reject missing file
10. Reject changed blob SHA of arbitrary non-ZIP file
11. Reject incorrect sidecar
12. Reject incorrect SHA-256 in `SHA256_MANIFEST.json`
13. Reject incorrect CRC32 or size
14. Correct operation when main advanced after target but target remains ancestor
15. Reject unrelated/non-descendant main

The published reconciliation package V1 verifier is **not** modified.

---

## Governance invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research; no protected holdout access; no real/paper orders; no production changes.

---

## Residual notes

- External auditor approval of F-F03-01 is **OUTSTANDING** (`EXTERNAL AUDIT OUTSTANDING`); not claimed.
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED` — unchanged by this correction.
- This correction does **not** claim F-F03-01 fully closed or D9 VERIFIED.