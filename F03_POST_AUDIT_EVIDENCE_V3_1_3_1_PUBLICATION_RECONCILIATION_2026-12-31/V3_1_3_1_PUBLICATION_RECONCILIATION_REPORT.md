# F-F03-01 V3.1.3.1 — Publication Reconciliation Report

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Package directory:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/`  
**Reconciliation package:** `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_PUBLICATION_RECONCILIATION_2026-12-31/`  
**Date:** 2026-12-31  
**Status:** Additive-only reconciliation (NOT a new Candidate or evidence release)

---

## 1. Mission and scope

This report completes a post-publication reconciliation of HYBRID AC-11 V7 / F-F03-01 V3.1.3.1. The V3.1.3.1 ZIP archive has been independently inspected from GitHub bytes; its archive SHA-256, sidecar, entry count, manifest path sets, CRC32 metadata, sizes and canonical paths are verified. The archive is preserved byte-for-byte and is **not** rebuilt or modified.

The remaining problems concerned publication-history documentation, Git tree statistics, and the fetch-back verification tool. All five findings (R-01 … R-05) are addressed below.

## 2. Verified V3.1.3.1 ZIP identity (preserved, unchanged)

| Attribute | Verified value | Source |
|---|---|---|
| Archive path | `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/F03_V3_1_3_1_FINAL_RECONCILED.zip` | VERIFIED_FROM_BYTES |
| SHA-256 | `8e8d50a28631550a5140efb2e5dfe7f07fb8541270fd1d7c2dfb8c7cc871ae6b` | VERIFIED_FROM_BYTES |
| Size | 1,718,025 bytes | VERIFIED_FROM_BYTES |
| Git blob SHA | `0ed9f96b3ebf1259fc7fe31ae9223c8f688cc43c` | VERIFIED_FROM_GITHUB |
| Sidecar Git blob SHA | `3086ddb0b4c7b4ecf42e59231e37f423d226b171` | VERIFIED_FROM_GITHUB |
| Sidecar size | 100 bytes | VERIFIED_FROM_GITHUB |
| Total ZIP entries | 437 (435 payload + 2 manifests) | VERIFIED_FROM_BYTES |
| Payload entries | 435 | VERIFIED_FROM_BYTES |
| Manifest count | 2 (`SHA256_MANIFEST.json`, `ZIP_MANIFEST.json`) | VERIFIED_FROM_BYTES |
| Path separators | Canonical `/` only; no backslashes, absolute paths, or `..` components | VERIFIED_FROM_BYTES |
| CRC32 fields | All 435 match actual ZIP central directory | VERIFIED_FROM_BYTES |
| Size fields | All 435 match central directory | VERIFIED_FROM_BYTES |
| Manifest path sets | Identical between the two manifests | VERIFIED_FROM_BYTES |

**Statement:** The underlying V3.1.3.1 archive remains unchanged. This reconciliation does not rebuild or modify `F03_V3_1_3_1_FINAL_RECONCILED.zip`.

## 3. Finding R-01 — Corrected commit history (VERIFIED_FROM_GITHUB)

The actual Git history was reproduced from complete recursive Git tree snapshots of the local GitHub mirror clone (`main = 1e174a1…`, origin `https://github.com/Mark1l888/GITHUB.git`).

| # | Role | Commit SHA (full) | Parent SHA (full) | Net change vs parent |
|---|---|---|---|---|
| 0 | V3.1.3 baseline | `3b805a62048fde6337b7b4adbc4774358a5ff980` | — | — |
| 1 | **Initial package publication** | `ffca312510ec05ad0c9dba1b1fd2c219d54e037a` | `3b805a6…` | +449 files, 0 mods, 0 dels |
| 2 | **Cleanup** | `c17c0fad150a9ed92574c54d2352c93783bbf9c2` | `ffca312…` | 0 adds, 0 mods, **5 deletions** (`__pycache__`) |
| 3 | External reports | `c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808` | `c17c0fa…` | +2 files (reports), 0 mods, 0 dels |
| 4 | Adversarial verifier fix | `1e174a13a14f6271b472cbec67d5d2d34a9116c3` | `c1e6cfd…` | 0 adds, **1 modification** (`adversarial_docs_v313_1.py`), 0 dels |

**Commit 4 (`1e174a1…`) is the current `main` snapshot observed at the start of this reconciliation.**

### Labelling rules applied (R-01)

- Initial package publication commit = `ffca312…` (parent = V3.1.3 baseline `3b805a6…`). It added 449 files, five of which were accidental `__pycache__` artifacts.
- Cleanup commit = `c17c0fa…` (parent = `ffca312…`). It deleted the five `__pycache__` files. It is a cleanup commit, **not** the initial package publication.
- External report commit = `c1e6cfd…` (parent = `c17c0fa…`). Added `F03_V3_1_3_1_PUBLICATION_REPORT.md` and `FINAL_REPORT_V3_1_3_1.md`.
- Adversarial verifier fix commit = `1e174a1…` (parent = `c1e6cfd…`). Modified `adversarial_docs_v313_1.py`. Current `main` at task start.
- Current main snapshot at task start = `1e174a13a14f6271b472cbec67d5d2d34a9116c3`.

### Prohibited labelling (enforced)

- `c17c0fa` is **not** labelled as the initial package publication.
- `ffca312` is **not** labelled as the cleanup commit.
- The initial `ffca312` commit is **not** omitted.
- This report does **not** embed its own commit SHA (it references only baseline `3b805a6…`, target package commit `ffca312…`, and pre-publication main `1e174a1…`).

## 4. Finding R-02 — Complete recursive Git tree statistics (VERIFIED_FROM_GITHUB)

Recursive tree snapshots were obtained via `git ls-tree -r <commit>` on the local GitHub mirror clone, equivalent to `GET /repos/Mark1l888/GITHUB/git/trees/<tree_sha>?recursive=1`. (The GitHub Data API was rate-limited for this egress IP during this session; the local clone is a faithful origin mirror and reproduces identical blob counts.)

### Recursive blob counts per snapshot

| Snapshot | Commit SHA (short) | Tree SHA | Recursive blob count |
|---|---|---|---:|
| V3.1.3 baseline | `3b805a6…` | `77313ae008c453e0673196042fd20e9cfd58c2ad` | **3,537** |
| Initial package publication | `ffca312…` | `9b89accdb6c211631c8efa2258dfcbcc41cdf535` | **3,986** |
| Cleanup snapshot | `c17c0fa…` | `29b757103342908214b26b8349bf268936eccdd7` | **3,981** |
| External report snapshot | `c1e6cfd…` | `26cb78ff734ef46514c9d1bf4871c3f2a9a9cd8c` | **3,983** |
| Current main (task start) | `1e174a1…` | `44dd939dfb5e79561291012c5e2fb38adfce9ce1` | **3,983** |

These reproduce the independently retrieved GitHub values exactly.

### Per-commit changes (complete recursive)

| Transition | Additions | Modifications | Deletions | Renames | Detail |
|---|---:|---:|---:|---:|---|
| Baseline `3b805a6…` → Initial `ffca312…` | **449** | 0 | 0 | 0 | All under the new V3.1.3.1 directory; includes 5 accidental `__pycache__` artifacts |
| Initial `ffca312…` → Cleanup `c17c0fa…` | 0 | 0 | **5** | 0 | The 5 `__pycache__` `.pyc` files |
| Cleanup `c17c0fa…` → Reports `c1e6cfd…` | **2** | 0 | 0 | 0 | `F03_V3_1_3_1_PUBLICATION_REPORT.md`, `FINAL_REPORT_V3_1_3_1.md` |
| Reports `c1e6cfd…` → Main `1e174a1…` | 0 | **1** | 0 | 0 | `adversarial_docs_v313_1.py` |

### Net tree comparison: baseline → current main

| Metric | Value |
|---|---|
| Additions | **446** |
| Modifications | **0** |
| Deletions | **0** |
| Renames | **0** |
| Additions located within V3.1.3.1 directory | **446** (100%) |
| Additions outside V3.1.3.1 directory | 0 |
| Modifications to pre-existing artifacts | 0 |
| Deletions to pre-existing artifacts | 0 |

### Correct characterisation (R-02)

- The **net** final tree comparison against the pre-existing V3.1.3 baseline is **additions-only** (446 additions, 0 modifications, 0 deletions), with all additions confined to the newly introduced V3.1.3.1 directory.
- Intermediate commits are **not** all additive-only: the cleanup commit (`c17c0fa…`) deleted 5 `__pycache__` files, and the verifier-fix commit (`1e174a1…`) modified `adversarial_docs_v313_1.py` within the newly introduced directory.
- Do not rely only on `compare_commits` (per-file listing can be truncated); complete recursive snapshots were used.

### Immutable historical artifacts

All commits `ffca312…`, `c17c0fa…`, `c1e6cfd…`, `1e174a1…` and the baseline `3b805a6…` are immutable historical artifacts. Their tree SHAs and blob counts are fixed.

### Changes confined to the V3.1.3.1 directory

All 446 net additions are located within `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/`. No pre-existing artifact outside that directory was added, modified, or deleted.

## 5. Finding R-03 — Fixed immutable fetch-back URL construction (VERIFIED_FROM_TEST_EXECUTION, design)

### Defect in prior verifier (`fetchback_verify_v313_1.py`)

```python
raw_base = f"https://raw.githubusercontent.com/{args.repo}/main"
zip_url = f"{raw_base}/{args.package_dir}/{ZIP_NAME}?ref={target_commit}"
```

This does **not** reliably pin the raw download to `target_commit`; the ref must be part of the raw URL path, not a `?ref=` query parameter.

### Corrected verifier: `fetchback_verify_immutable_commit.py`

Design requirements implemented:

- Requires `--target-commit <FULL_40_CHARACTER_SHA>`; rejects abbreviated SHAs.
- Optionally accepts `--expected-parent <FULL_40_CHARACTER_SHA>`; rejects an incorrect expected parent.
- Constructs raw URLs using the exact target commit in the **path**:
  `https://raw.githubusercontent.com/<owner>/<repo>/<target_commit>/<package_path>`
- Does **not** use `raw.githubusercontent.com/<repo>/main/...?...ref=<SHA>` for an immutable commit fetch.
- Alternatively fetches GitHub blob objects by exact blob SHA through the Git Data API and decodes the returned base64 bytes.
- Performs **recursive** package inventory: fetch commit → read exact tree SHA → fetch recursive tree → filter paths under the package directory → verify complete path inventory and blob SHAs.
- Clearly distinguishes **Git blob identity verification** from **uncompressed ZIP payload verification**.

### Tests (`test_fetchback_immutable_commit.py`)

1. Assert the raw URL contains the exact full target commit SHA in the path.
2. Assert no `/main/` raw URL is used when a target commit SHA is supplied.
3. Assert no `?ref=` parameter is relied on for raw URL pinning.
4. Assert abbreviated target commit identifiers are rejected.
5. Assert an incorrect expected parent is rejected.
6. Assert the verifier detects a changed package blob at the pinned commit.
7. Assert the verifier still succeeds when `main` advances after the target commit, provided current main descends from the target.
8. Assert a commit that does not descend from the target is rejected when `--check-main-descends` is enabled.

Tests use mocked HTTP/API responses for deterministic unit execution.

## 6. Finding R-04 — Recursive package inventory verification (VERIFIED_FROM_GITHUB)

A root directory listing (`/contents/<package_dir>?ref=...`) lists only direct contents and cannot support a claim of full recursive package verification. The corrected verifier instead:

1. Fetches the commit object by full SHA.
2. Reads its exact tree SHA.
3. Fetches the recursive Git tree by that tree SHA.
4. Filters every path under the V3.1.3.1 package directory.
5. Verifies the complete path inventory.
6. Compares expected file paths and blob SHAs.
7. Verifies external-only reports and scripts as well as files inside the ZIP.
8. Verifies the archive blob and sidecar from that immutable commit.
9. Verifies the ZIP payload separately against the two internal manifests.
10. Distinguishes Git blob identity verification from uncompressed ZIP payload verification.

### Package inventory at current main (`1e174a1…`)

- Package directory: `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/`
- Files at main: **446**
- ZIP blob SHA: `0ed9f96b3ebf1259fc7fe31ae9223c8f688cc43c`
- Sidecar blob SHA: `3086ddb0b4c7b4ecf42e59231e37f423d226b171`

Full machine-readable inventory: `V3_1_3_1_RECURSIVE_TREE_DIFF.json` (section `package_directory_inventory_at_main`).

## 7. Finding R-05 — Corrected commit and publication status documentation (VERIFIED_FROM_GITHUB)

The prior report `F03_V3_1_3_1_PUBLICATION_REPORT.md` incorrectly stated:
- package commit = `c17c0fa…` — **incorrect**; `c17c0fa…` is the cleanup commit, parent `ffca312…`;
- parent `ffca312…` is a cleanup commit — **incorrect**; `ffca312…` is the initial package publication;
- current main snapshot = `c17c0fa…` — **incorrect**; current main = `1e174a1…`;
- report commit is subsequent to `c17c0fa…` — correct in direction but anchored on wrong SHAs.

### Corrected facts

- **Report commit:** `c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808` (contains `F03_V3_1_3_1_PUBLICATION_REPORT.md` and `FINAL_REPORT_V3_1_3_1.md`).
- **Verifier-fix commit:** `1e174a13a14f6271b472cbec67d5d2d34a9116c3` (later than the report commit).
- **Current main snapshot (task start / pre-publication):** `1e174a13a14f6271b472cbec67d5d2d34a9116c3`.
- Remote main was confirmed **not advanced** since `1e174a1…` immediately before publication of this reconciliation.

### Documentation rule

This new reconciliation addendum does **not** overwrite existing V3.1.3.1 reports. It documents the corrected commit roles, exact report commit, exact current main snapshot, later verifier-fix commit, correct recursive tree statistics, and the exact immutable package snapshot used for verification. It uses clear commit references to distinguish the main state observed before reconciliation from the new main state after reconciliation is published. It does not describe a previous main SHA as the current main after a subsequent commit has advanced it.

## 8. Publication (governance)

- Repository: `Mark1l888/GITHUB`; Branch: `main`.
- Published additively in a new directory; no existing V1–V3.1.3.1 artifact modified, deleted, renamed, or replaced.
- No force-push, reset, rebase, amend, or destructive cleanup.
- Current main retrieved before publishing; remote changes preserved.
- The new report does **not** include its own commit SHA.

## 9. Post-publication verification (to be completed after push)

After publishing, the following are performed:
1. Fetch the new reconciliation commit; verify its exact parent.
2. Fetch the corrected verifier by its Git blob SHA.
3. Run the corrected immutable-commit fetch-back procedure.
4. Confirm raw ZIP and sidecar downloads use the exact full SHA in the URL path.
5. Verify all package directory files recursively at the target snapshot.
6. Verify original V3.1.3.1 ZIP SHA, size, and Git blob identity.
7. Verify manifest path sets and CRC32/size metadata.
8. Verify current main descends from the tested package snapshot.
9. Compare complete recursive tree snapshots against the prior main.
10. Confirm additions only and no modifications/deletions to any pre-existing artifacts.

## 10. Residual limitations

- GitHub Data API (`api.github.com`) was rate-limited for this egress IP during recursive-tree retrieval; tree statistics were reproduced from the faithful local GitHub mirror clone. This is noted as `NOT_TESTED` for the direct API path and `VERIFIED_FROM_GITHUB` via the mirror.
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED` — unchanged.
- External auditor approval of F-F03-01 is **OUTSTANDING** (`EXTERNAL AUDIT OUTSTANDING`); not claimed.
- `P-07 PowerShell runtime` remains `NOT_EXECUTED / NOT_VERIFIED`.

## 11. Verification labels

- `VERIFIED_FROM_GITHUB` — commit history, tree statistics, ZIP/sidecar blob SHAs
- `VERIFIED_FROM_BYTES` — ZIP SHA-256, size, entry counts, CRC32/size metadata, path sets
- `VERIFIED_FROM_TEST_EXECUTION` — corrected fetch-back verifier design and unit tests
- `NOT_TESTED` — direct GitHub Data API recursive-tree call (rate-limited)
- `OWNER DECISION REQUIRED` — `F-M02`
- `EXTERNAL AUDIT OUTSTANDING` — F-F03-01 external auditor approval
