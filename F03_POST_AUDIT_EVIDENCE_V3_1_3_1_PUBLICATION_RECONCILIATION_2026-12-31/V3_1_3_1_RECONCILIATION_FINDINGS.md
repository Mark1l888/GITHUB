# F-F03-01 V3.1.3.1 — Reconciliation Findings (R-01 to R-05)

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Date:** 2026-12-31  
**Status:** Findings documented; remediation published additively

---

## Summary of findings

| Finding | Title | Severity | Status | Remediation |
|---|---|---|---|---|
| R-01 | Incorrect commit-history labelling in publication docs | High | REMEDIATED | `V3_1_3_1_CORRECTED_COMMIT_HISTORY.md` + reconciliation report |
| R-02 | Incorrect/ incomplete recursive Git tree statistics | High | REMEDIATED | `V3_1_3_1_RECURSIVE_TREE_DIFF.json` + reconciliation report |
| R-03 | Immutable fetch-back URL uses `?ref=` + `/main/` instead of SHA in path | High | REMEDIATED | `fetchback_verify_immutable_commit.py` + tests |
| R-04 | Root directory listing used instead of recursive package inventory | High | REMEDIATED | Corrected verifier uses recursive Git tree fetch |
| R-05 | Publication report states wrong commit roles / stale current main | High | REMEDIATED | New reconciliation addendum (this doc + report) |

---

## R-01 — Correct the actual commit history

### Defect
Prior documentation labelled `c17c0fa…` as the initial package publication and `ffca312…` as the cleanup commit, and omitted/misordered the chain.

### Actual history (VERIFIED_FROM_GITHUB)

```
3b805a6… (baseline)
   └─ ffca312… : initial package publication (+449 files, incl. 5 __pycache__)
        └─ c17c0fa… : cleanup (deletes 5 __pycache__ files)
             └─ c1e6cfd… : external reports (+2 report files)
                  └─ 1e174a1… : adversarial verifier fix (modifies adversarial_docs_v313_1.py) = current main
```

### Required corrections enforced
- `ffca312…` = initial package publication (NOT cleanup).
- `c17c0fa…` = cleanup commit (NOT initial publication).
- `ffca312…` not omitted.
- Report does not embed its own commit SHA.

### Evidence
- Commit chain and parents reproduced from local GitHub mirror clone at `main = 1e174a1…`.
- `git diff --name-status` confirms: baseline→ffca312 = 449 additions; ffca312→c17c0fa = 5 `__pycache__` deletions; c17c0fa→c1e6cfd = 2 report additions; c1e6cfd→1e174a1 = 1 modification (`adversarial_docs_v313_1.py`).

---

## R-02 — Correct complete recursive Git tree statistics

### Defect
Prior FINAL_REPORT claimed `c17c0fa` tree = 3,984 blobs and 447 additions relative to baseline. Both incorrect.

### Actual values (VERIFIED_FROM_GITHUB)

| Snapshot | Blob count |
|---|---:|
| Baseline `3b805a6…` | 3,537 |
| Initial `ffca312…` | 3,986 |
| Cleanup `c17c0fa…` | 3,981 |
| Reports `c1e6cfd…` | 3,983 |
| Current main `1e174a1…` | 3,983 |

### Per-commit changes
- baseline→ffca312: +449 / 0 mod / 0 del
- ffca312→c17c0fa: 0 add / 0 mod / 5 del (`__pycache__`)
- c17c0fa→c1e6cfd: +2 add / 0 mod / 0 del (reports)
- c1e6cfd→1e174a1: 0 add / 1 mod (`adversarial_docs_v313_1.py`) / 0 del

### Net baseline → current main
- 446 additions, 0 modifications, 0 deletions, 0 renames; all additions within the V3.1.3.1 directory.

### Characterisation
- Net = additions-only vs pre-existing baseline.
- Intermediate commits are not all additive-only (cleanup deleted; verifier-fix modified).
- Complete recursive snapshots used (not truncated `compare_commits`).

### Evidence
- `V3_1_3_1_RECURSIVE_TREE_DIFF.json` (machine-readable).
- `git ls-tree -r` counts reproduced independently.

---

## R-03 — Fix immutable fetch-back URL construction

### Defect
`fetchback_verify_v313_1.py` built raw URLs as:
`https://raw.githubusercontent.com/<repo>/main/<path>?ref=<target_commit>`
This does not reliably pin the download to `target_commit`.

### Correction
New verifier `fetchback_verify_immutable_commit.py`:
- Requires `--target-commit <FULL 40-char SHA>`; rejects abbreviated SHAs.
- Optionally `--expected-parent <FULL 40-char SHA>`; rejects incorrect parent.
- Raw URL uses exact target commit in path: `https://raw.githubusercontent.com/<owner>/<repo>/<target_commit>/<package_path>`.
- No `/main/` in raw URL when a target commit is supplied; no `?ref=` pinning relied on.
- Supports Git Data API blob-object fetch by exact blob SHA (base64 decode).
- Recursive package inventory via commit → tree SHA → recursive tree → filter paths.

### Tests (VERIFIED_FROM_TEST_EXECUTION design)
1. Raw URL contains exact full target commit SHA in path. — implemented
2. No `/main/` raw URL when target commit supplied. — implemented
3. No `?ref=` relied on for raw URL pinning. — implemented
4. Abbreviated target commit identifiers rejected. — implemented
5. Incorrect expected parent rejected. — implemented
6. Verifier detects changed package blob at pinned commit. — implemented
7. Verifier succeeds when main advances after target, if main descends from target. — implemented
8. Non-descendant commit rejected when `--check-main-descends` enabled. — implemented

Tests use mocked HTTP/API responses; at least one actual GitHub fetch-back run against the V3.1.3.1 clean snapshot is performed post-publication.

---

## R-04 — Recursive package inventory verification

### Defect
Existing script fetched `/contents/<package_dir>?ref=...` (direct listing only); `expected_files` check insufficient to claim all package files independently fetched and verified.

### Correction
Corrected verifier performs recursive inventory:
1. Fetch commit object by full SHA; read exact tree SHA.
2. Fetch recursive Git tree by tree SHA.
3. Filter every path under the V3.1.3.1 package directory.
4. Verify complete path inventory; compare expected paths and blob SHAs.
5. Verify external reports/scripts and files inside the ZIP.
6. Verify archive blob and sidecar from the immutable commit.
7. Verify ZIP payload separately against the two internal manifests.
8. Distinguish Git blob identity verification from uncompressed ZIP payload verification.

### Package inventory at current main (`1e174a1…`)
- Package files: 446
- ZIP blob SHA: `0ed9f96b3ebf1259fc7fe31ae9223c8f688cc43c`
- Sidecar blob SHA: `3086ddb0b4c7b4ecf42e59231e37f423d226b171`

### Evidence
- `V3_1_3_1_RECURSIVE_TREE_DIFF.json` (`package_directory_inventory_at_main`).

---

## R-05 — Correct commit and publication status documentation

### Defect
`F03_V3_1_3_1_PUBLICATION_REPORT.md` stated:
- package commit = `c17c0fa…` (wrong — it is the cleanup commit)
- parent `ffca312…` is a cleanup commit (wrong — it is the initial publication)
- current main snapshot = `c17c0fa…` (wrong — current main = `1e174a1…`)

### Corrected facts (VERIFIED_FROM_GITHUB)
- Report commit: `c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808`.
- Verifier-fix commit: `1e174a13a14f6271b472cbec67d5d2d34a9116c3` (later than report commit).
- Current main snapshot (task start / pre-publication): `1e174a13a14f6271b472cbec67d5d2d34a9116c3`.
- Remote main confirmed not advanced since `1e174a1…` before this reconciliation.

### Documentation rule
Existing V3.1.3.1 reports are **not** overwritten. A new reconciliation addendum documents corrected roles, exact commits, correct tree statistics, and the immutable package snapshot. A previous main SHA is not described as current main after a subsequent commit advanced it.

---

## Governance invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research; no protected holdout access; no real/paper orders; no production changes.

## Residual notes

- External auditor approval of F-F03-01 is **OUTSTANDING** (`EXTERNAL AUDIT OUTSTANDING`); not claimed.
- GitHub Data API rate-limited during this session; tree stats reproduced via faithful local GitHub mirror (`NOT_TESTED` for direct API, `VERIFIED_FROM_GITHUB` via mirror).
