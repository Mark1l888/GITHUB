# F03_FINAL_HEAD_TREE_AND_STALE_LOG_VERIFICATION_V2_2027-01-01

Additive-only evidence addendum for HYBRID AC-11 V7 / F-F03-01.

## Purpose

Corrects two defects identified in independent review of the published Final Head
Snapshot Verification V1, and publishes a corrected, evidence-based verifier plus
regression test suite. No existing repository path is modified, deleted, or
overwritten; publication is additive-only.

## Immutable target

- Repository: `Mark1l888/GITHUB`
- Branch: `main`
- Initial `main` HEAD at task start: `de22d52853dae43d88fa3ada12610f1465d3ea4d` (verified via GitHub)
- Target commit: `317e1f36eadb0143a82166757a022014b7940b3c`
- Direct parent of target: `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`
- Target commit's actual root-tree SHA: `58638bdd969e041aad1adc5e45ce11ad4b32d120`
- Recursive tree: `truncated = false`, 4402 entries
- Stale log path:
  `F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/post_publication_fetchback_log.txt`
  (immutable, at commit `317e1f3`)

## Corrections (V1 -> V2)

### F-01 — Git tree object identity (corrected)

V1 incorrectly called `GET /repos/.../git/trees/<TARGET_COMMIT>?recursive=1`, i.e. it
passed the commit SHA as the tree SHA, and recorded the returned SHA as the
root-tree SHA. A commit SHA is not a tree SHA.

The corrected verifier (`verify_final_head_snapshot_v2.py`):
1. Fetches the target commit metadata.
2. Extracts the actual root-tree SHA from `commit.commit.tree.sha`.
3. Requires the tree SHA to be present and valid (fail closed if missing/malformed).
4. Requests the recursive tree using the extracted root-tree SHA, **not** the
   commit SHA.
5. Requires the returned tree object's SHA to equal `commit.commit.tree.sha`.
6. Requires `truncated is False`.
7. Records the actual root-tree SHA and exact entry count.

### F-02 — Evidence-based stale-log classification (corrected)

V1 classified the stale log `SUPERSEDED` merely because the file was readable,
hardcoding the outcome. The corrected verifier validates every claim in the stale
log against independently fetched sources:

- Stale log refers to earlier commit `7a1cbfd`.
- Old manifest has 11 payload entries and 1768 bytes (recomputed from fetched bytes).
- Stale log reports parent `b4951ba...`; actual GitHub parent of `7a1cbfd` is
  `af3917c...` (mismatch demonstrated).
- Target manifest has 12 payload entries and 1896 bytes.
- Target manifest includes `.gitignore`.

The stale log is classified `SUPERSEDED` only when all required conditions are
independently demonstrated; any missing, rate-limited, malformed, or contradictory
source yields `UNVERIFIED` or `FAIL`.

## Contents

| File | Role |
|------|------|
| `README.md` | This file |
| `TREE_ID_AND_STALE_LOG_CORRECTION_REPORT.md` | Correction report: defects, required vs actual, verification evidence |
| `TREE_ID_AND_STALE_LOG_FINDINGS.md` | Findings, classifications, limitations |
| `verify_final_head_snapshot_v2.py` | Corrected read-only verifier (F-01 + F-02) |
| `test_verify_final_head_snapshot_v2.py` | Targeted regression test suite (mocked HTTP) |
| `corrected_tree_and_stale_log_verification.txt` | Live verifier output (F-01 + F-02 evidence) |
| `test_results.txt` | Test-suite results (passed/failed/skipped) |
| `test_stdout.txt` | Captured test stdout |
| `test_stderr.txt` | Captured test stderr |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` | Manifest of the 9 payload files |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` | Sidecar: SHA-256 of the manifest bytes |

## Verification result (live, immutable target 317e1f3)

- F-01 tree identity: root-tree SHA `58638bdd969e041aad1adc5e45ce11ad4b32d120`,
  recursive tree `truncated = false`, 4402 entries, returned tree SHA matches
  `commit.commit.tree.sha`.
- F-02 stale-log classification: `SUPERSEDED` (all required conditions independently
  demonstrated; see `TREE_ID_AND_STALE_LOG_FINDINGS.md`).
- Test suite: 24 passed, 0 failed, 1 skipped (live integration opt-in via
  `HYBRID_RUN_LIVE_INTEGRATION=1`).

## Governance (unchanged)

This is a bounded evidence-correction task. It does not constitute confirmatory
research, does not access Protected Holdout data, does not run Monte Carlo or
Gate/Registry workflows, and does not place any orders. All governance flags
remain unchanged:
- `STOP = ACTIVE` (`user_data/autonomous_stop.txt` untouched)
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`

## GitHub links

- Target commit: https://github.com/Mark1l888/GITHUB/commit/317e1f36eadb0143a82166757a022014b7940b3c
- Target commit tree: https://github.com/Mark1l888/GITHUB/tree/58638bdd969e041aad1adc5e45ce11ad4b32d120
- Publication commit (V2 package): recorded in `TREE_ID_AND_STALE_LOG_CORRECTION_REPORT.md`
