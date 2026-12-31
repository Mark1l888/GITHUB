# F-F03-01 V3.1.3.1 — Corrected Commit History

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Finding:** R-01 (Correct the actual commit history)  
**Status:** VERIFIED_FROM_GITHUB (local GitHub mirror clone at `main = 1e174a1…`)

---

## Corrected commit roles and parent relationships

The actual Git history, independently reproduced from complete recursive Git tree snapshots, is:

| # | Role | Commit SHA (full) | Parent SHA (full) | Commit message | Net change vs parent |
|---|---|---|---|---|---|
| 0 | V3.1.3 baseline (pre-existing) | `3b805a62048fde6337b7b4adbc4774358a5ff980` | — | Add V3.1.3 final report | — |
| 1 | **Initial package publication** | `ffca312510ec05ad0c9dba1b1fd2c219d54e037a` | `3b805a62048fde6337b7b4adbc4774358a5ff980` | `F03 V3.1.3.1 corrective documentation/packaging release (additive-only)` | +449 files, 0 mods, 0 dels |
| 2 | **Cleanup** | `c17c0fad150a9ed92574c54d2352c93783bbf9c2` | `ffca312510ec05ad0c9dba1b1fd2c219d54e037a` | `Remove accidental __pycache__ build artifacts from V3.1.3.1 package` | 0 adds, 0 mods, **5 deletions** (`__pycache__`) |
| 3 | External reports | `c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808` | `c17c0fad150a9ed92574c54d2352c93783bbf9c2` | `F03 V3.1.3.1 publication report and final report (additive-only)` | +2 files (reports), 0 mods, 0 dels |
| 4 | Adversarial verifier fix | `1e174a13a14f6271b472cbec67d5d2d34a9116c3` | `c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808` | `Fix adversarial docs verifier false positives on historical references` | 0 adds, **1 modification** (`adversarial_docs_v313_1.py`), 0 dels |

Commit 4 (`1e174a1…`) is the current `main` snapshot observed at the start of this reconciliation.

## Chronological chain (parent → child)

```
3b805a62048fde6337b7b4adbc4774358a5ff980   (V3.1.3 baseline)
        |
        v (commit 1: initial package publication)
ffca312510ec05ad0c9dba1b1fd2c219d54e037a
        |
        v (commit 2: cleanup)
c17c0fad150a9ed92574c54d2352c93783bbf9c2
        |
        v (commit 3: external reports)
c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808
        |
        v (commit 4: adversarial verifier fix = current main)
1e174a13a14f6271b472cbec67d5d2d34a9116c3
```

## Labelling rules applied (R-01)

1. **Initial package publication commit = `ffca312…`** (parent = V3.1.3 baseline `3b805a6…`). It added 449 files, five of which were accidental `__pycache__` artifacts.
2. **Cleanup commit = `c17c0fa…`** (parent = `ffca312…`). It deleted the five `__pycache__` files. It is a cleanup commit, **not** the initial package publication.
3. **External report commit = `c1e6cfd…`** (parent = `c17c0fa…`). Added `F03_V3_1_3_1_PUBLICATION_REPORT.md` and `FINAL_REPORT_V3_1_3_1.md`.
4. **Adversarial verifier fix commit = `1e174a1…`** (parent = `c1e6cfd…`). Modified `adversarial_docs_v313_1.py`. Current `main` at task start.
5. **Current main snapshot at task start = `1e174a13a14f6271b472cbec67d5d2d34a9116c3`.**

## Prohibited labelling (enforced)

- `c17c0fa` is **not** labelled as the initial package publication.
- `ffca312` is **not** labelled as the cleanup commit.
- The initial `ffca312` commit is **not** omitted.
- No report embeds its own reconciliation commit SHA (this document references only baseline `3b805a6…`, target package commit `ffca312…`, and pre-publication main `1e174a1…`).

## Tree snapshot references (complete recursive)

| Commit | Tree SHA | Recursive blob count |
|---|---|---:|
| `3b805a62048fde6337b7b4adbc4774358a5ff980` | `77313ae008c453e0673196042fd20e9cfd58c2ad` | 3,537 |
| `ffca312510ec05ad0c9dba1b1fd2c219d54e037a` | `9b89accdb6c211631c8efa2258dfcbcc41cdf535` | 3,986 |
| `c17c0fad150a9ed92574c54d2352c93783bbf9c2` | `29b757103342908214b26b8349bf268936eccdd7` | 3,981 |
| `c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808` | `26cb78ff734ef46514c9d1bf4871c3f2a9a9cd8c` | 3,983 |
| `1e174a13a14f6271b472cbec67d5d2d34a9116c3` | `44dd939dfb5e79561291012c5e2fb38adfce9ce1` | 3,983 |

## ZIP identity across the publication chain

The V3.1.3.1 ZIP, sidecar, and manifests retained identical Git blob SHAs and sizes across the cleanup commit (`c17c0fa…`) and subsequent commits:

- ZIP blob SHA: `0ed9f96b3ebf1259fc7fe31ae9223c8f688cc43c`
- ZIP SHA-256: `8e8d50a28631550a5140efb2e5dfe7f07fb8541270fd1d7c2dfb8c7cc871ae6b`
- ZIP size: 1,718,025 bytes
- Sidecar blob SHA: `3086ddb0b4c7b4ecf42e59231e37f423d226b171` (100 bytes)

## Immutable artifact note

The reconciliation report must not embed its own commit SHA. It references only the pre-existing V3.1.3 baseline (`3b805a6…`), the target package commit (`ffca312…`), and the pre-publication main snapshot (`1e174a1…`).

## Residual notes

- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`. Unchanged by this reconciliation.
- External auditor approval of F-F03-01 is **OUTSTANDING**; not claimed.
