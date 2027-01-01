# TREE ID AND STALE LOG CORRECTION REPORT

HYBRID AC-11 V7 / F-F03-01 — FINAL HEAD SNAPSHOT VERIFIER V2

## Scope

Bounded evidence-correction task. Two defects corrected:
- F-01: Git tree object identity.
- F-02: Evidence-based stale-log classification.

No existing V4/V5/V6/V1 artifact was modified, deleted, or overwritten. Publication
is additive-only to `Mark1l888/GITHUB` branch `main`.

## Verified starting state

- Initial `main` HEAD at task start: `de22d52853dae43d88fa3ada12610f1465d3ea4d`
  (fetched directly from GitHub; required and confirmed)
- Target commit: `317e1f36eadb0143a82166757a022014b7940b3c`
- Direct parent of target: `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`
- Target commit's actual root-tree SHA (`commit.commit.tree.sha`):
  `58638bdd969e041aad1adc5e45ce11ad4b32d120`

## F-01 — Git tree object identity

### Defect (V1)

`verify_recursive_tree()` called
`GET /repos/Mark1l888/GITHUB/git/trees/317e1f36eadb0143a82166757a022014b7940b3c?recursive=1`,
i.e. it passed the **commit SHA** as the tree lookup key and recorded the returned
SHA as the root-tree SHA. A commit SHA is not a tree SHA.

### Correction

The verifier now:
1. Fetches the target commit metadata (`GET /repos/.../commits/317e1f3...`).
2. Extracts the root-tree SHA from `commit.commit.tree.sha`.
3. Requires the tree SHA present and valid; fails closed if missing/malformed.
4. Requests the recursive tree using the extracted root-tree SHA
   (`GET /repos/.../git/trees/58638bdd...?recursive=1`), **not** the commit SHA.
5. Requires the returned tree object's SHA to equal `commit.commit.tree.sha`.
6. Requires `truncated is False`.
7. Records the actual root-tree SHA and exact entry count.

### Evidence (live GitHub, target 317e1f3)

| Item | Value |
|------|-------|
| Commit SHA | `317e1f36eadb0143a82166757a022014b7940b3c` |
| Root-tree SHA (`commit.tree.sha`) | `58638bdd969e041aad1adc5e45ce11ad4b32d120` |
| Recursive tree SHA (fetched by tree SHA) | `58638bdd969e041aad1adc5e45ce11ad4b32d120` |
| `truncated` | false |
| Recursive entries | 4402 |
| Returned tree SHA == commit.tree.sha | yes |
| Tree looked up by commit SHA? | no (rejected) |

Result: F-01 corrected and verified.

## F-02 — Evidence-based stale-log classification

### Defect (V1)

`classify_stale_log()` merely read the stale log and hardcoded the classification
`SUPERSEDED`, documenting two discrepancies but never validating them against
independently fetched sources.

### Correction

`classify_stale_log()` now:
1. Fetches the stale log from its immutable URL.
2. Parses stated commit SHA, manifest size, listed file count, stated parent.
3. Fetches the immutable old manifest at commit `7a1cbfd`.
4. Recomputes the old manifest's actual byte size and SHA-256.
5. Parses its JSON and verifies the actual payload count.
6. Fetches GitHub commit metadata for `7a1cbfd`.
7. Obtains the actual direct parent from GitHub metadata.
8. Compares all parsed log claims with independently fetched manifest and commit
   metadata.
9. Fetches the target V6 manifest at commit `317e1f3` and verifies size/count.
10. Classifies `SUPERSEDED` only when all required conditions are independently
    demonstrated; otherwise `UNVERIFIED` or `FAIL`.

### Required classification conditions (all verified)

| Condition | Expected | Independently observed | Status |
|-----------|----------|-----------------------|--------|
| Stale log refers to earlier commit `7a1cbfd` | `7a1cbfd...` | Stated commit `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf` | met |
| Old manifest: 11 payload entries | 11 | 11 entries parsed from fetched old manifest | met |
| Old manifest: 1768 bytes | 1768 | 1768 bytes recomputed from fetched old-manifest bytes | met |
| Stale log reports parent `b4951ba...` | `b4951ba...` | Stated parent `b4951ba774a2eb9a512d156fc749fcfcd631e016` | met |
| Actual GitHub parent of `7a1cbfd` | `af3917c...` | `af3917cbb4fa161cd138fa8ac9fcb0b1097fa281` (mismatch demonstrated) | met |
| Target manifest: 12 payload entries | 12 | 12 entries parsed from fetched target manifest | met |
| Target manifest: 1896 bytes | 1896 | 1896 bytes recomputed from fetched target-manifest bytes | met |
| Target includes `.gitignore` | yes | `.gitignore` present in target manifest | met |

### Evidence (live GitHub)

- Stale log `post_publication_fetchback_log.txt` at commit `317e1f3`:
  stated commit `7a1cbfd...`, manifest size 1768 bytes, 11 files, stated parent
  `b4951ba774a2eb9a512d156fc749fcfcd631e016`.
- Old manifest at commit `7a1cbfd`: 1768 bytes, 11 payload entries,
  no `.gitignore`.
- Commit `7a1cbfd` actual parent: `af3917cbb4fa161cd138fa8ac9fcb0b1097fa281`
  (GitHub metadata), contradicting the stale log's stated parent.
- Target manifest at commit `317e1f3`: 1896 bytes, 12 payload entries,
  includes `.gitignore`.

Result: stale log classified `SUPERSEDED` with all required conditions
independently demonstrated.

## V2 publication

- New directory:
  `F03_FINAL_HEAD_TREE_AND_STALE_LOG_VERIFICATION_V2_2027-01-01/`
- Publication commit (final): `4c764c57b137056ac3646720937f630b48f23936`
- Actual direct parent: `eefc45560dc678e430ebe5493826feb030a3246b`
- Additive publication chain:
  `de22d52853dae43d88fa3ada12610f1465d3ea4d` (initial main HEAD)
  -> `eefc45560dc678e430ebe5493826feb030a3246b` (initial V2 package)
  -> `4c764c57b137056ac3646720937f630b48f23936` (publication record)
  No force-push/reset/rebase/amend; no existing repository paths modified.
- Recursive tree at final publication commit: `fa55a49eefa09cc182f66ec386a573dc6c0392cd`
- Manifest covers exactly 9 payload files; excludes manifest and sidecar.
- Manifest generated from the exact bytes committed (LF line endings).
- Post-publication fetch-back: all 11 files re-fetched from immutable URLs pinned
  to `4c764c57b137056ac3646720937f630b48f23936`; byte size, SHA-256, Git blob
  SHA-1, tree-entry SHA/size, manifest, and sidecar all independently verified
  (68/68 checks passed, zero failures).

## Governance (unchanged)

- `STOP = ACTIVE` (`user_data/autonomous_stop.txt` untouched)
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`
- `owner_approval = false`
- No confirmatory research, no Protected Holdout access, no Monte Carlo, no
  Gate/Registry workflows, no orders.

## GitHub links

- Target commit: https://github.com/Mark1l888/GITHUB/commit/317e1f36eadb0143a82166757a022014b7940b3c
- Target commit tree (root-tree SHA): https://github.com/Mark1l888/GITHUB/tree/58638bdd969e041aad1adc5e45ce11ad4b32d120
- V2 package directory (at publication commit): link recorded after publication
