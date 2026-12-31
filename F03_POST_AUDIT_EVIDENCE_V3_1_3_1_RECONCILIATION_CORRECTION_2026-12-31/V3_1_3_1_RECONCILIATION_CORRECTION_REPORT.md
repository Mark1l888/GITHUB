# F-F03-01 V3.1.3.1 — Reconciliation Correction Report (R-06, R-07, R-08)

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Pre-publication HEAD:** `e3ebb2fd58b2cee7b72afee62697a1fdc30cde47`  
**Parent of pre-publication HEAD:** `1e174a13a14f6271b472cbec67d5d2d34a9116c3`  
**Package directory:** `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31/`  
**Date:** 2026-12-31  
**Status:** Additive-only corrective publication (NOT a new Candidate or evidence release)

---

## 1. Mission and scope

This report documents the correction of defects R-06, R-07 and R-08 discovered
in the published reconciliation package V3.1.3.1 (commit `e3ebb2f…`).
The correction is published additively in a new directory and does **not**
modify, delete, rename, or replace any existing file.

The underlying V3.1.3.1 ZIP archive and all reconciliation package V1 artifacts
remain byte-for-byte preserved and unchanged.

---

## 2. Pre-publication state (evidence)

| Item | Value |
|---|---|
| Repository | `Mark1l888/GITHUB` |
| Branch | `main` |
| Pre-publication HEAD | `e3ebb2fd58b2cee7b72afee62697a1fdc30cde47` |
| HEAD parent | `1e174a13a14f6271b472cbec67d5d2d34a9116c3` |
| HEAD tree SHA | `6a74cd59ce8a155fc67892302ede2de4e49f6e0a` |
| Reconciliation commit additions | 11 files (9 source + 2 `__pycache__` `.pyc`) |
| Published reconciliation directory | `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_PUBLICATION_RECONCILIATION_2026-12-31/` |

### Working tree vs HEAD

`git diff --name-status HEAD` returned no output — the working tree matches HEAD.
No existing tracked file was modified.

---

## 3. Finding R-06 — Stale SHA-256 manifest entry

### Root cause

In the published manifest
`F03_POST_AUDIT_EVIDENCE_V3_1_3_1_PUBLICATION_RECONCILIATION_2026-12-31/V3_1_3_1_RECONCILIATION_MANIFEST.json`,
the entry for `V3_1_3_1_RECURSIVE_TREE_DIFF.json` contained data taken from a
modified working-tree copy rather than from the actual immutable Git blob.

### Evidence from GitHub (actual blob `fd1cf0a0a61e310b1bb284afe7b303eb9b81362f`)

| Field | Published (incorrect) | Actual (verified from Git blob) |
|---|---|---|
| Size | 363266 bytes | 360436 bytes |
| SHA-256 | `b06453c05caa2fa6fd34c91a8855c3539bbab98121955f7f32f48d963c70ba4f` | `59db972a505d2bcd4baf7bd51533fa4cc32b438425fc385737e851b5864095ff` |
| Git blob SHA | — (not recorded) | `fd1cf0a0a61e310b1bb284afe7b303eb9b81362f` |

### Verification method

The actual blob content was retrieved via `git cat-file -p fd1cf0a0…` and its
SHA-256 and byte length were independently computed. The published manifest
entry (size 363266, SHA-256 `b06453c0…`) matches the modified local working-tree
file (2600→363266 bytes for the tree diff), **not** the committed blob
(360436 bytes).

### Correction

The corrective manifest `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json` records the
actual values from Git blob `fd1cf0a0a61e310b1bb284afe7b303eb9b81362f`:
- Size: 360436 bytes
- SHA-256: `59db972a505d2bcd4baf7bd51533fa4cc32b438425fc385737e851b5864095ff`
- Git blob SHA: `fd1cf0a0a61e310b1bb284afe7b303eb9b81362f`

The published reconciliation package V1 file is **not** modified.

---

## 4. Finding R-07 — Manifest sidecar checksum mismatch; wrong blob SHA attribution

### Defect 1: Sidecar checksum mismatch

The manifest blob `15fa751c890a0f1f9737cd79423ee662ef566386` (2564 bytes) has
actual SHA-256 `e219163f7e41743cdcaf72cd200631b47e5c5ab4563c102a59a47d741c44872d`,
but the sidecar `V3_1_3_1_RECONCILIATION_MANIFEST.json.sha256` contains
`ffb4620313b9a10aad0918c1fe3e0ec41c323c10628f4a038e0a406d3a97691a`,
which matches a modified working-tree copy (2600 bytes), **not** the committed
blob (2564 bytes).

Evidence:
- Git blob `15fa751c890a0f1f9737cd79423ee662ef566386`: size 2564 bytes,
  SHA-256 `e219163f7e41743cdcaf72cd200631b47e5c5ab4563c102a59a47d741c44872d`
- Local working-tree file: size 2600 bytes,
  SHA-256 `ffb4620313b9a10aad0918c1fe3e0ec41c323c10628f4a038e0a406d3a97691a`
- Sidecar content: `ffb4620313b9a10aad0918c1fe3e0ec41c323c10628f4a038e0a406d3a97691a`

The sidecar matches the modified local file, not the actual committed blob.

### Defect 2: Wrong blob SHA attribution in prior report

A previous report incorrectly attributed blob SHA
`2068e3741eee439bc8f4c45b21e13a7592f15579` to the manifest. Investigation
shows that `2068e3741eee439bc8f4c45b21e13a7592f15579` is the blob SHA of
`__pycache__/test_fetchback_immutable_commit.cpython-312.pyc` — a Python
bytecode cache file, not the manifest.

The true manifest blob SHA is `15fa751c890a0f1f9737cd79423ee662ef566386`.

### Correction

- The corrective sidecar
  `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json.sha256` is computed from the final
  bytes of `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json` **after** the manifest
  content is finalised, guaranteeing an exact match.
- The corrective report documents the correct blob SHA attribution:
  manifest blob = `15fa751c890a0f1f9737cd79423ee662ef566386`;
  `__pycache__` `.pyc` blob = `2068e3741eee439bc8f4c45b21e13a7592f15579`.
- The sidecar is generated **after** the manifest is fixed, never before.

The published reconciliation package V1 files are **not** modified.

---

## 5. Finding R-08 — Incomplete recursive inventory validation

### Defects in `fetchback_verify_immutable_commit.py`

1. After fetching the recursive Git tree, `tree_data["truncated"]` is **not checked**. A truncated tree would report an incomplete inventory as complete.
2. ZIP and sidecar presence is checked, but the full set of paths and blob SHAs is **not compared** against an independent expected inventory.
3. The verifier reports a file count but does **not prove** the complete inventory matches the expected inventory.
4. The SHA-256 manifest is used for path-set comparison, but individual per-file SHA-256 values for payload files are **not verified**.
5. Tests do **not cover**: `truncated=true`, missing `truncated` field, missing file, extra unexpected file, and incorrect blob SHA of an arbitrary non-ZIP file.

### Correction — `fetchback_verify_immutable_commit_v2.py`

The new verifier implements all F1–F5 properties:

**F1. Immutable commit pinning**
- `--target-commit` requires full 40-char SHA; abbreviated SHAs rejected.
- Actual commit object SHA is verified against requested SHA.
- `--expected-parent` requires full SHA and is checked against actual parent.
- Raw URLs pin the SHA in the path:
  `https://raw.githubusercontent.com/<owner>/<repo>/<FULL_COMMIT_SHA>/<path>`
- No `/main/` and no `?ref=` for immutable fetch-back.
- Negative tests reject erroneous URL constructions.

**F2. Recursive tree integrity**
1. Fetch commit object by full SHA; read exact tree SHA.
2. Fetch recursive tree by tree SHA (`?recursive=1`).
3. Require `truncated == false`; error if missing or `true`.
4. Validate response structure and entry types.
5. Build exact inventory of all blob paths under the package directory.
6. Compare paths, sizes, and blob SHAs against expected inventory.
7. Error on missing, extra, or modified files.
8. Not limited to ZIP and sidecar — all package files checked.
9. Separates "complete Git tree obtained" from "all blob bytes downloaded".

**F3. Git blob verification**
- Verify Git blob identity for ZIP and sidecar via Git Data API.
- Cross-check SHA returned by Git Data API against requested blob SHA.
- Report separates: commit identity, tree identity, path→blob SHA inventory,
  raw file bytes SHA-256, uncompressed ZIP payload SHA-256.

**F4. ZIP payload verification**
- Download ZIP via raw URL with SHA in path; verify SHA-256 and size.
- Verify sidecar by bytes.
- `testzip()` integrity check.
- Check 437 entries (435 payload + 2 manifests).
- Check no duplicate paths, backslashes, absolute paths, drive/UNC paths, traversal components.
- Verify identical path sets in both internal manifests.
- For each payload entry: recompute SHA-256, size, CRC32; cross-check against
  both `SHA256_MANIFEST.json` and `ZIP_MANIFEST.json`.
- If either internal manifest does not match real unpacked files → FAIL.

**F5. Main ancestry**
- `--check-main-descends` proves main descends from target without SHA equality.
- NOT VERIFIED/FAIL if ancestry cannot be obtained from GitHub API.
- Does not substitute a reference to main for the ancestry check.

### Unit tests (`test_fetchback_immutable_commit_v2.py`) — 15 tests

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

## 6. New corrective package — file inventory

| File | Description |
|---|---|
| `README.md` | Package overview and governance |
| `V3_1_3_1_RECONCILIATION_CORRECTION_REPORT.md` | This corrective report |
| `V3_1_3_1_CORRECTION_FINDINGS.md` | Finding-by-finding defect inventory |
| `V3_1_3_1_CORRECTED_EXTERNAL_INVENTORY.json` | Machine-readable external inventory |
| `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json` | SHA-256 manifest for package files |
| `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json.sha256` | Sidecar for the manifest |
| `fetchback_verify_immutable_commit_v2.py` | Corrected immutable-commit fetch-back verifier |
| `test_fetchback_immutable_commit_v2.py` | 15 deterministic unit tests |

No `__pycache__`, `.pyc`, temporary files, or local artifacts are included.

---

## 7. Governance invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research; no protected holdout access; no real/paper orders; no production changes.

---

## 8. Residual notes

- External auditor approval of F-F03-01 is **OUTSTANDING** (`EXTERNAL AUDIT OUTSTANDING`); not claimed.
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED` — unchanged by this correction.
- This correction does **not** claim F-F03-01 fully closed or D9 VERIFIED.
- Independent external audit remains required.