# FINAL AUDIT FINDINGS

HYBRID AC-11 V7 / F-F03-01 — V2 FINAL AUDIT ADDENDUM

## Verified facts

| # | Fact | Value | Source |
|---|------|-------|--------|
| 1 | Repository | `Mark1l888/GITHUB` | task specification |
| 2 | Branch | `main` | task specification |
| 3 | Initial `main` HEAD at task start | `56d3a79b5a4ec8604269cf577d614d0fcade6145` | confirmed via git |
| 4 | Target commit | `317e1f36eadb0143a82166757a022014b7940b3c` | task specification |
| 5 | Old commit | `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf` | task specification |
| 6 | Canonical old manifest URL | `OLD_MANIFEST_URL` constant in verifier | F-02a correction |
| 7 | Canonical target manifest URL | derived from TARGET_COMMIT | F-02 (unchanged) |
| 8 | Stale log path | `.../V6_CORRECTED_2027-01-01/post_publication_fetchback_log.txt` at `317e1f3` | task specification |

## F-02a findings — Canonical URL provenance

| Check | Result |
|-------|--------|
| `OLD_MANIFEST_URL` constant defined from immutable configuration | PASS |
| Stale log manifest URL parsed and compared to canonical constant | PASS |
| Mismatched URL causes UNVERIFIED/FAIL without fetching | PASS (tested) |
| Canonical URL used for fetching old manifest | PASS |
| Stale log cannot select different host/repo/commit/path | PASS (tested) |

## F-02b findings — Stale-log SHA-256 claim verification

| Check | Result |
|-------|--------|
| `Manifest SHA-256:` regex parsed from stale log text | PASS |
| Claim validated as 64-character hexadecimal | PASS |
| Claim compared to SHA-256 recomputed from fetched bytes | PASS |
| Missing claim -> UNVERIFIED/FAIL, never SUPERSEDED | PASS (tested) |
| Incorrect claim -> UNVERIFIED/FAIL, never SUPERSEDED | PASS (tested) |
| Correct claim -> accepted | PASS (tested) |
| SHA-256 computed from exact fetched bytes | PASS |

## F-02c findings — Manifest schema validation

| Check | Result |
|-------|--------|
| Manifest JSON is an object | PASS |
| `files` is an object/dictionary | PASS |
| `total_files` equals len(files) | PASS |
| Package identity equals expected package directory | PASS |
| `.gitignore` presence from parsed files object | PASS |
| Malformed/inconsistent manifest not accepted on len(files) alone | PASS (tested) |

## Test accounting findings

| Item | V2 (incorrect) | V2 final audit (corrected) |
|------|----------------|---------------------------|
| passed | 24 | 30 |
| failed | 0 | 0 |
| skipped | 1 | 1 |
| total | 24 | 31 |
| passed + failed + skipped = total | NO (24+0+1=25 != 24) | YES (30+0+1=31) |
| Skipped described as passed | YES (implicitly) | NO |

## Test results

| Suite | Status |
|-------|--------|
| F-01 root-tree identity (7 tests) | ALL PASS |
| F-02 stale-log verification (original + new) | ALL PASS |
| F-02a canonical URL provenance (3 new tests) | ALL PASS |
| F-02b SHA-256 claim verification (3 new tests) | ALL PASS |
| F-02c manifest schema validation (2 new tests + 2 pure) | ALL PASS |
| Pure functions (git_blob_sha1, sha256_hex, parse_stale_log, validate_manifest_structure) | ALL PASS |
| Live integration (opt-in, skipped by default) | skipped |
| Total: 31 tests, 30 passed, 0 failed, 1 skipped | OK |

## Classifications

| Item | Classification | Basis |
|------|----------------|-------|
| F-01 tree identity | VERIFIED | Root-tree SHA resolved from `commit.tree.sha`; recursive tree fetched by that SHA; returned SHA matches; `truncated=false` |
| F-02 stale log (mocked, all conditions met) | `SUPERSEDED` | All required conditions independently demonstrated |
| F-02 stale log (URL provenance mismatch) | `UNVERIFIED` | Parsed URL != canonical; supplied URL not fetched |
| F-02 stale log (SHA-256 claim mismatch) | `UNVERIFIED` | Claimed digest != recomputed digest |
| F-02 stale log (missing SHA-256 claim) | `UNVERIFIED` | Claim absent |
| F-02 stale log (manifest structure invalid) | `UNVERIFIED` | `total_files` != len(files) or wrong package |

## Limitations

- F-01/F-02 evidence was fetched live from GitHub at the immutable target commit `317e1f3` in the prior V2 run; results are bound to that commit's state.
- The mocked test suite exercises the production verifier functions with deterministic HTTP stubs. Live integration requires `HYBRID_RUN_LIVE_INTEGRATION=1`.
- The stale log on GitHub at commit `317e1f3` reports SHA-256 `a98e3689da7827f39003ac5b1c0588df4df0d27a5cfe91d8359423d0844505f8`; the actual old manifest SHA-256 (recomputed from fetched bytes in the V2 live run) was `47407bba8db4da0ad19068babbfb75122857fc230d930f2c4bc60aa131527bae`. Under the new F-02b rule, this mismatch would yield `UNVERIFIED` rather than `SUPERSEDED` in a live re-run.
- This package does not re-run or alter the prior V6 remediation or V1/V2 verification; those remain intact.
- This is a bounded evidence-correction task. It is not confirmatory research, does not access Protected Holdout data, does not run Monte Carlo or Gate/Registry workflows, and places no orders.
- Formal F-F03-01 closure / D9 verification is NOT claimed.

## Governance (unchanged)

- `STOP = ACTIVE` (`user_data/autonomous_stop.txt` untouched)
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`
- `owner_approval = false`
- `G-02 = BLOCKED BY OWNER`
- `H-09 = BLOCKED BY OWNER`
- `F-M02 = OWNER DECISION REQUIRED`
- `D9 = NOT VERIFIED`
- `P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`

## GitHub links

- Target commit: https://github.com/Mark1l888/GITHUB/commit/317e1f36eadb0143a82166757a022014b7940b3c
- Old commit: https://github.com/Mark1l888/GITHUB/commit/7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf
- V2 final audit package directory: link recorded after publication
