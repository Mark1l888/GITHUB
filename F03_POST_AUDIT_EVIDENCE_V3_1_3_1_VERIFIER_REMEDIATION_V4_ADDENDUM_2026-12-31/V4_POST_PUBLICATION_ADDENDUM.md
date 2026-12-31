# HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — V4 Post-Publication Addendum

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Date:** 2026-12-31  
**Status:** Additive-only post-publication addendum (separate commit, separate directory)

---

## 1. Purpose

This addendum is recorded in a separate additive-only commit after the V4
package was published. It records the V4 commit SHA, parent, package tree
SHA, and the post-publication fetch-back checks, as required by the V4
publication procedure.

No file in this addendum embeds its own commit SHA. The addendum references
the V4 commit (a different, already-published commit) only.

---

## 2. Published V4 Commit

| Field | Value |
|-------|-------|
| Repository | `Mark1l888/GITHUB` |
| Branch | `main` |
| V4 commit SHA | `e8b4d947708170d73df9d531fb548e0ffa877e3a` |
| V4 commit parent | `e1b69b635324c294d306f787a06c78f303142a4a` |
| V4 package tree SHA | `c64aeb6569d4c730d381b4d4b03df2eabea7e84c` |
| Package directory | `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V4_2026-12-31/` |
| Pre-publication HEAD | `4d0ca6469a692b7d1f825cd4c38e498afddd9af6` |
| Publication mode | Additive only (0 modifications, 0 deletions to prior artifacts) |

The V4 publication consists of two commits:
1. `e1b69b6` — initial V4 package (13 files added).
2. `e8b4d94` — manifest/sidecar fix-up so the published manifest SHA-256/size
   entries match the bytes as stored and served by GitHub.

Both commits are additive-only; no existing artifact (V3 or earlier) was
modified, deleted, renamed, or replaced. No force-push / reset / rebase /
amend was used.

---

## 3. Package Contents (recursive inventory as published)

The V4 package directory contains 13 files:

| # | Path |
|---|------|
| 1 | `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V4_2026-12-31/README.md` |
| 2 | `.../V4_REMEDIATION_REPORT.md` |
| 3 | `.../V4_FINDINGS.md` |
| 4 | `.../fetchback_verify_immutable_commit_v4.py` |
| 5 | `.../test_fetchback_immutable_commit_v4.py` |
| 6 | `.../test_results_v4.xml` (JUnit XML) |
| 7 | `.../test_stdout_v4.txt` |
| 8 | `.../test_stderr_v4.txt` |
| 9 | `.../live_e2e_attempt_v4.log` |
| 10 | `.../V3_1_3_1_EXPECTED_INVENTORY_C17.json` (D1: 444 blobs + 28 trees) |
| 11 | `.../V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json` (D2: 8 files) |
| 12 | `.../V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` |
| 13 | `.../V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` |

The D1 and D2 expected inventories are exact copies of the independently
established V3 inventories, bound to commits `c17c0fa` (444 blobs + 28 trees)
and `3c1eda5` (8 files) respectively; they are not mixed.

---

## 4. Post-Publication Fetch-Back Checks

All published files were re-fetched from GitHub via immutable raw URLs with
the full target SHA in the path
(`https://raw.githubusercontent.com/Mark1l888/GITHUB/<commit>/<path>`),
independently of the local working tree.

| Check | Result |
|-------|--------|
| Manifest fetch (raw URL, commit `e8b4d94`) | OK |
| Sidecar fetch (raw URL, commit `e8b4d94`) | OK |
| Sidecar SHA == SHA-256 of manifest bytes | OK |
| Manifest files count | 11 |
| All 11 manifest-listed files: size + SHA-256 match | OK (0 errors) |
| Old V3 historical file unchanged (V3 manifest re-fetched) | OK |
| Manifest SHA-256 | `05193f3d27d8638b1802bdb859e72cb9b5d78ef7abe1ed8714e0778a416e2e5e` |
| Sidecar content | `05193f3d27d8638b1802bdb859e72cb9b5d78ef7abe1ed8714e0778a416e2e5e  V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` |

Post-publication raw-URL fetch-back: **OK**.

---

## 5. Verification Summary

| Item | Result |
|------|--------|
| V4 unit tests (`py -m pytest test_fetchback_immutable_commit_v4.py -v`) | 71 passed, 0 failed, exit code 0 |
| JUnit XML | `test_results_v4.xml` (71 tests) |
| Live E2E-B (D2, commit `3c1eda5`, 8 files) | VERIFIED |
| Live E2E-A (D1, commit `c17c0fa`, 444 blobs + 28 trees) | NOT VERIFIED |
| E2E-A reason | ZIP internal `SHA256_MANIFEST.json` records SHA-256 (all match) but `size_bytes` is `None` for all 435 payload entries, so size verification vs the internal manifest fails; additionally the unauthenticated GitHub API rate limit (60/hr) was exhausted during the run, blocking the Git Data API blob cross-check |
| API rate limit note | The recursive-tree (`truncated=false`) check could not be re-run against the remote after publication because the unauthenticated GitHub API rate limit was exhausted; this is recorded as a limitation, not simulated |

---

## 6. Limitations

- The unauthenticated GitHub API rate limit (60 core requests/hour) was
  exhausted during verification. Consequently the remote recursive tree
  (`truncated=false`) and Git Data API blob cross-checks could not be
  re-executed against the published commit `e8b4d94`. This is a limitation
  of the execution environment, not a defect in the verifier.
- E2E-A is reported as NOT VERIFIED; full completion is not claimed, per
  the task requirements.
- No live/demo/paper orders, no production changes, no confirmatory
  research, no protected holdout access.

---

## 7. Governance Invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research; no protected holdout access; no real/paper orders; no production changes.

---

## 8. Addendum Commit

This addendum is committed in a separate additive-only commit after the V4
publication. It does not modify the V4 package or any earlier artifact.
