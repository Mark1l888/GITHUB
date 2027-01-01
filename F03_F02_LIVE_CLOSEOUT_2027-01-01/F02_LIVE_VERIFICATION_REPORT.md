# F-02 Live Verification Report

HYBRID AC-11 V7 / F-F03-01 — final bounded live verification of the corrected F-02
classification (historical stale-log case) after publication of the SHA-256 erratum.

**Task nature:** bounded, read-only verification plus new additive report publication.
No remediation cycle, no verifier redesign, no test-framework expansion, no modification of
previously published artifacts. A successful F-02 result does NOT constitute formal F-F03-01
closure or D9 verification.

---

## 1. Immutable repository references (observed live)

| Reference | Observed value | Expected / required | Match |
|---|---|---|---|
| Repository | https://github.com/Mark1l888/GITHUB | https://github.com/Mark1l888/GITHUB | Yes |
| `main` HEAD | `34b09da9c02dbbb31525dc773af8bba39a71ac3f` | `34b09da9c02dbbb31525dc773af8bba39a71ac3f` | Yes |
| Erratum commit | `34b09da9c02dbbb31525dc773af8bba39a71ac3f` | same | Yes |
| Erratum commit direct parent | `30bbca3f51c45515a07c5b6cbeb6f15aff091bba` | `30bbca3f51c45515a07c5b6cbeb6f15aff091bba` | Yes |
| Erratum changes | 4 files added under `F03_FINAL_AUDIT_HASH_CLAIM_ERRATUM_2027-01-01/` | only the 4 new files | Yes |
| Prior paths modified/deleted by erratum | none | none | Yes |
| Old snapshot commit | `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf` | immutable reference | Yes |
| Target snapshot commit | `317e1f36eadb0143a82166757a022014b7940b3c` | immutable reference | Yes |
| Corrected verifier | `F03_FINAL_HEAD_TREE_AND_STALE_LOG_VERIFICATION_V2_FINAL_AUDIT_2027-01-01/verify_final_head_snapshot_v2_final.py` | executed unmodified | Yes |
| Regression suite | `.../test_verify_final_head_snapshot_v2_final.py` | executed unmodified | Yes |

`main` has not moved; no substitution of `main`, another commit, a mirror, or a different
package directory was made.

---

## 2. Checks independently reproduced by this run

The four immutable evidence files were extracted as exact bytes from the cloned repository
(`git show <commit>:<path>`, objects received from GitHub). SHA-256 was computed with
Python `hashlib.sha256` over the exact bytes; Git blob SHA-1 was computed with
`git hash-object <file>` and cross-checked against `git rev-parse <commit>:<path>`
(the object store ground truth).

| File | Commit | SHA-256 | Size | Git blob SHA-1 | Expected value | Match |
|---|---|---|---|---|---|---|
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` (old manifest) | `7a1cbfd7...` | `a98e3689da7827f39003ac5b1c0588df4df0d27a5cfe91d8359423d0844505f8` | 1768 | `7a5b9c6ef6b86a550b39a3954844e9c6c2986162` | SHA-256 `a98e3689...5f8`, size 1768, payload count 11, blob `7a5b9c6e...8162` | Yes (all) |
| `...MANIFEST.json.sha256` (old sidecar) | `7a1cbfd7...` | content field: `a98e3689da7827f39003ac5b1c0588df4df0d27a5cfe91d8359423d0844505f8` | 111 | `3f563545872b6455bbef745febb92ab063d162ef` | sidecar claims same SHA-256 | Yes |
| `post_publication_fetchback_log.txt` (historical stale log) | `317e1f36...` | `772d37d8a8352104b07ad7b839524998e0fad26209257d7898b5928ae76ae1e3` | 2907 | `2e4a15cf8b529cd0b9a6a5f6ab8315ec2269276d` | n/a (recomputed) | — |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` (target manifest) | `317e1f36...` | `84791c3337e58e60111cd953131e2f89185020e4bd6d5307035d59851d287c9c` | 1896 | `e59d7a37997b82167e6c8a16776db5fe43a2c129` | size 1896, payload count 12, includes `.gitignore` | Yes (all) |

Additional independently verified facts:

- Old commit `7a1cbfd7...` actual direct parent (GitHub object store): `af3917cbb4fa161cd138fa8ac9fcb0b1097fa281`.
- Stale log states parent `b4951ba774a2eb9a512d156fc749fcfcd631e016` — the stale log's stated parent
  differs from GitHub's actual parent (this is the stale-log condition under F-02).
- Stale log states manifest SHA-256 `a98e3689da7827f39003ac5b1c0588df4df0d27a5cfe91d8359423d0844505f8` — equals
  the independently recomputed SHA-256 of the exact old-manifest bytes (F-02b claim valid).
- Target manifest entry for `post_publication_fetchback_log.txt`: size 2907, SHA-256
  `772d37d8...e1e3` — equals the independently recomputed values for the stale-log file.

Note on method: `git show ... | git hash-object --stdin` through a PowerShell pipe was
observed to alter bytes (CRLF injection in the pipe), yielding a non-matching blob hash;
hashes above were therefore computed from files extracted byte-exactly via `cmd /c`
redirection, and blob SHA-1 values were cross-checked with `git rev-parse <commit>:<path>`
and `git hash-object <file>`. The `git rev-parse` ground truth matched every expected value.

---

## 3. Checks fetched from immutable GitHub sources (live run)

All live fetches performed by the production verifier itself (network-enabled mode,
`urllib.request`, 60 s timeouts, GitHub REST API + raw URLs pinned to exact SHAs):

- Target commit `317e1f36...` metadata via `api.github.com/repos/Mark1l888/GITHUB/commits/317e1f36...`
  — commit SHA resolved, `commit.commit.tree.sha = 58638bdd969e041aad1adc5e45ce11ad4b32d120`.
- Recursive tree fetched by the extracted root-tree SHA — returned SHA equals
  `commit.commit.tree.sha`; `truncated = false`; recursive entry count = 4402.
- Stale log fetched from `raw.githubusercontent.com/.../317e1f36.../post_publication_fetchback_log.txt`
  — 2907 bytes, UTF-8 decodable.
- Old manifest fetched ONLY from the canonical constant URL
  `.../7a1cbfd7.../V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST_URL` — 1768 bytes,
  SHA-256 `a98e3689...5f8`.
- Old commit `7a1cbfd7...` parent via GitHub REST API — `af3917cbb4fa161cd138fa8ac9fcb0b1097fa281`.
- Target manifest fetched from `.../317e1f36.../V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` — 1896 bytes.

No URL parsed from the stale log was ever fetched; the stale log cannot override the canonical
old-manifest URL (F-02a).

---

## 4. Live production-verifier results

Verifier: `verify_final_head_snapshot_v2_final.py` (V2 final-audit corrected), unmodified,
network-enabled mode (no `--no-network`).

- Exact command:
  `"C:\Program Files\Python312\python.exe" verify_final_head_snapshot_v2_final.py`
- Exit code: `0`
- stderr: empty (0 bytes)
- stdout: captured in `verifier_stdout.txt` (60 lines)

F-01 stage (Git tree object identity): all 8 sub-checks PASS — commit SHA resolved;
tree SHA (`58638bdd969e041aad1adc5e45ce11ad4b32d120`) differs from commit SHA (commit SHA never
used as tree key); root-tree SHA present and well-formed 40-hex; returned tree SHA matches
`commit.commit.tree.sha`; `truncated = false`; recursive entries = 4402.

F-02 stage (stale-log classification): all 29 sub-checks PASS — stale log fetched/decoded;
stated commit, URL, size (1768), count (11), parent (`b4951ba7...`), SHA-256 claim
(`a98e3689...5f8`) all parsed; stated commit == old commit; URL provenance matches canonical
constant (supplied URL never fetched); SHA-256 claim exists and matches recomputed digest;
old manifest actual size 1768, structure valid, 11 payload entries; old commit actual parent
`af3917cb...281`; parent mismatch confirmed (actual != stated); actual parent equals expected
`af3917cb...281`; target manifest fetched 1896 bytes, structure valid, 12 payload entries,
`.gitignore` present.

Live-run summary line: `Checks passed: 38/38`; `All checks PASSED. Zero failures.`

---

## 5. Unit-test results (regression suite)

Suite: `test_verify_final_head_snapshot_v2_final.py` (immutable V2 package), executed unmodified
with mocked HTTP responses (`python -m unittest -v`).

- Ran 31 tests: **30 passed, 0 failed, 1 skipped**
- Skipped: `TestLiveIntegration.test_live_full_verification` — opt-in live GitHub integration,
  skipped because `HYBRID_RUN_LIVE_INTEGRATION != 1`. Skipped tests are NOT counted as passed.
- Matches previously reported baseline (Passed 30 / Failed 0 / Skipped 1 / Total 31).
- Full output captured in `unit_test_results.txt`.

The separate production-verifier live run (Section 4 of this report) was performed and is not
replaced by the mocked unit tests.

---

## 6. Skipped, unavailable, or rate-limited checks

- Live integration unit test skipped (opt-in; not run). This does not affect the live
  production-verifier result, which was executed independently against live GitHub sources.
- No rate limits, missing sources, malformed responses, or timeouts occurred during the live
  verifier run; no check returned `UNVERIFIED` or `FAIL` for availability reasons.
- No confirmatory research, Monte Carlo, Gate/Registry, or Holdout checks were performed
  (all prohibited by governance).

---

## 7. Exact F-02 classification and supporting conditions

**`F-02 LIVE CLASSIFICATION: SUPERSEDED`**

The live run returned `SUPERSEDED` and every required condition passed:

1. Stale log states commit `7a1cbfd7...` (old commit) — PASS
2. Stated manifest size 1768 == expected — PASS
3. Stated file count 11 == expected — PASS
4. Stated parent `b4951ba7...` == expected stated parent — PASS
5. Parsed manifest URL == canonical `OLD_MANIFEST_URL` (F-02a provenance) — PASS; supplied URL never fetched
6. Manifest SHA-256 claim present — PASS
7. SHA-256 claim (`a98e3689...5f8`) == recomputed digest of exact canonical old-manifest bytes (F-02b) — PASS
8. Old manifest actual size 1768 — PASS
9. Old manifest structure valid (JSON object, `files` dict, `total_files == len(files)`,
   package identity) — PASS
10. Old manifest actual payload count 11 — PASS
11. Old commit actual parent `af3917cb...281` obtained from GitHub metadata — PASS
12. Actual parent != stated parent (parent mismatch) — PASS
13. Actual parent == expected `af3917cb...281` — PASS
14. Target manifest size 1896 — PASS
15. Target manifest structure valid, 12 payload entries, `.gitignore` present (F-02c) — PASS

Any missing, rate-limited, malformed, or contradictory source would have yielded `UNVERIFIED`
or `FAIL`, never `SUPERSEDED`; none occurred.

F-01 result: root-tree SHA `58638bdd969e041aad1adc5e45ce11ad4b32d120`, returned SHA matches,
`truncated = false`, recursive entries = 4402 — all PASS.

---

## 8. Evidence classification in this report

| Category | Basis |
|---|---|
| Independently reproduced by this run | Section 2: SHA-256/size/git-blob-SHA-1 of the four immutable evidence files, computed locally from exact bytes; old-commit parent from `git rev-parse` |
| Fetched from immutable GitHub sources | Section 3: all live fetches performed by the production verifier against pinned raw URLs and the GitHub REST API |
| Unit-test results | Section 5: mocked regression suite, exact output in `unit_test_results.txt` |
| Live production-verifier results | Section 4: exit code 0, 38/38 checks, stdout/stderr captured verbatim |
| Skipped / unavailable | Section 6: opt-in live integration test skipped; no rate limits or failures |

---

## 9. Governance restrictions — confirmed unchanged

All existing restrictions preserved; none altered by this task:

- `STOP = ACTIVE`; `user_data/autonomous_stop.txt` untouched
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`; `owner_approval = false`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `F-M02 = OWNER DECISION REQUIRED`
- `D9 = NOT VERIFIED`
- `P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`

Prohibited activities were not performed: confirmatory research, Protected Holdout access,
official confirmatory seeds, Monte Carlo, Gate/Registry workflows or invocations, live/paper/demo
orders, production configuration changes, owner credentials/trust anchors/signatures, editing of
`autonomous_stop.txt`, force-push/reset/rebase/amend/Git history rewriting, modification or
deletion of previously published artifacts.

---

## 10. Limitations

- The live verifier requires network access to github.com and api.github.com; this run had
  full connectivity and zero failures. A future run under rate limiting or source unavailability
  would return `UNVERIFIED` or `FAIL` per the verifier's fail-closed design.
- The skipped live integration unit test was not executed (opt-in); the mandatory live
  production-verifier run covers the same paths against real sources.
- This task performs a bounded F-02 live verification only. It does not verify D9 and does not
  close F-F03-01 formally.

---

## 11. Conclusion

**`F-02 LIVE CLASSIFICATION: SUPERSEDED`** — the corrected verifier, executed unmodified
against the actual immutable GitHub sources, returns `SUPERSEDED` for the historical stale-log
case, with all required conditions independently confirmed.

**`D9 NOT VERIFIED; FORMAL F-F03-01 CLOSURE NOT CLAIMED.`**
