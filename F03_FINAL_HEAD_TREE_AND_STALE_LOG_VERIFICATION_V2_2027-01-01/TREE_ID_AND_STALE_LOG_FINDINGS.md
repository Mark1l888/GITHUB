# TREE ID AND STALE LOG FINDINGS

HYBRID AC-11 V7 / F-F03-01 — FINAL HEAD SNAPSHOT VERIFIER V2

## Verified facts

| # | Fact | Value | Source |
|---|------|-------|--------|
| 1 | Repository | `Mark1l888/GITHUB` | task spec |
| 2 | Branch | `main` | task spec |
| 3 | Initial `main` HEAD at task start | `de22d52853dae43d88fa3ada12610f1465d3ea4d` | GitHub API (fetched) |
| 4 | Target commit | `317e1f36eadb0143a82166757a022014b7940b3c` | task spec |
| 5 | Target commit direct parent | `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf` | GitHub commit metadata |
| 6 | Target commit root-tree SHA (`commit.tree.sha`) | `58638bdd969e041aad1adc5e45ce11ad4b32d120` | GitHub commit metadata |
| 7 | Recursive tree fetched by root-tree SHA | `truncated = false`, 4402 entries | GitHub git/trees API |
| 8 | Returned tree SHA == commit.tree.sha | yes | F-01 verification |
| 9 | Stale log path | `.../V6_CORRECTED_2027-01-01/post_publication_fetchback_log.txt` at `317e1f3` | task spec |
| 10 | Stale log stated commit | `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf` | stale log (parsed) |
| 11 | Stale log stated manifest size | 1768 bytes | stale log (parsed) |
| 12 | Stale log stated file count | 11 files | stale log (parsed) |
| 13 | Stale log stated parent | `b4951ba774a2eb9a512d156fc749fcfcd631e016` | stale log (parsed) |
| 14 | Old manifest at `7a1cbfd` actual size | 1768 bytes | recomputed from fetched bytes |
| 15 | Old manifest at `7a1cbfd` actual payload count | 11 | parsed from fetched bytes |
| 16 | Commit `7a1cbfd` actual parent | `af3917cbb4fa161cd138fa8ac9fcb0b1097fa281` | GitHub commit metadata |
| 17 | Target manifest at `317e1f3` actual size | 1896 bytes | recomputed from fetched bytes |
| 18 | Target manifest at `317e1f3` actual payload count | 12 | parsed from fetched bytes |
| 19 | Target manifest includes `.gitignore` | yes | parsed from fetched bytes |

## Classifications

| Item | Classification | Basis |
|------|----------------|-------|
| F-01 tree identity | VERIFIED | Root-tree SHA resolved from `commit.tree.sha`; recursive tree fetched by that SHA; returned SHA matches; `truncated=false`; 4402 entries |
| F-02 stale log | `SUPERSEDED` | All required conditions independently demonstrated (stale log = earlier snapshot at `7a1cbfd`; actual parent `af3917c...` != stated `b4951ba...`; target = 12-file/1896-byte snapshot with `.gitignore`) |

## V1 reporting defects corrected

1. **Git tree object identity (F-01):** V1 passed the commit SHA as the tree lookup key and recorded the returned SHA as the root-tree SHA. V2 resolves `commit.commit.tree.sha` and fetches the recursive tree by that SHA, requiring the returned tree SHA to match.
2. **Stale-log classification (F-02):** V1 hardcoded `SUPERSEDED` on readability alone. V2 validates every stale-log claim against independently fetched old-manifest bytes and GitHub commit metadata, and classifies `SUPERSEDED` only when all required conditions hold; otherwise `UNVERIFIED` or `FAIL`.

## Test results

- Test suite: 24 passed, 0 failed, 1 skipped.
- Skipped: live integration test (opt-in via `HYBRID_RUN_LIVE_INTEGRATION=1`).
- All negative tests call the actual production verifier functions and assert the exact stage / classification.
- Skipped tests are NOT described as passed.

## Limitations

- F-01/F-02 evidence was fetched live from GitHub at the immutable target commit `317e1f3`; results are bound to that commit's state.
- The live verifier run and the test suite were executed with network access to `api.github.com` and `raw.githubusercontent.com`; rate limits or transient network failures would surface as `FAIL`/`UNVERIFIED` in `classify_stale_log()`.
- This package does not re-run or alter the prior V6 remediation or V1 verification; those remain intact.
- No claim is made that V1's tree SHA logic or stale-log classification was fully correct; both are explicitly treated as defective and corrected here.
- This is a bounded evidence-correction task. It is not confirmatory research, does not access Protected Holdout data, does not run Monte Carlo or Gate/Registry workflows, and places no orders.
- Formal F-F03-01 closure / D9 verification is NOT claimed.

## Governance (unchanged)

- `STOP = ACTIVE` (`user_data/autonomous_stop.txt` untouched)
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`
