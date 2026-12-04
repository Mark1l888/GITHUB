# AC-11 304 vs 275 Historical Matrix Reconciliation

**Project:** HYBRID 3.0 — Phase AC-11  
**Date:** 2026-12-01  
**Status:** DOCUMENTED — no restoration of missing tasks

---

## 1. The Two Matrices

| Attribute | 304 Matrix | 275 Matrix |
|-----------|-----------|------------|
| Protocol | v1.1.1-AC11 (historical) | RC4 Variant A (diagnostic) |
| Seed | `2026112703` | `5449285038804078282` |
| Block length | b=7 (arithmetic error; canonical b=6) | b=6 (canonical floor(300^(1/3))) |
| Tasks | 304 planned, 26 executed (log truncated) | 275 diagnostic tasks |
| Execution mode | Historical computation | Diagnostic-only (Variant A) |
| N_REP | 10,000 | 10,000 |
| Status | CONSUMED seed, historical | Diagnostic evidence only |
| Log | Truncated at task 26 | Full diagnostic run |

---

## 2. The Difference (29 tasks)

The difference of 29 tasks (304 − 275 = 29) is **between different protocols**, not a proven exclusion from a single list:

- 304 was computed under v1.1.1-AC11 with consumed seed `2026112703` and non-canonical b=7.
- 275 is a diagnostic matrix under RC4 Variant A with seed `5449285038804078282` and canonical b=6.
- These are different seeds, different block lengths, different protocols, and different purposes (historical vs diagnostic).

**The 29-task difference is NOT a proven exclusion from one list.** It is an apples-to-oranges comparison.

---

## 3. What Is NOT Done

- **Not restored:** The 29 "missing" tasks are NOT restored. No attempt is made to reconstruct the 304 matrix under RC4.
- **Not mandated:** 608 new computations are NOT declared mandatory. The exact size of any future matrix is undetermined.
- **Not confirmed:** The 304 matrix is NOT validated — its seed is consumed and its block length (b=7) was an arithmetic error.

---

## 4. Future Matrix Size (Undetermined)

The exact size of any future confirmatory matrix depends on owner agreement on:

| Factor | Status |
|--------|--------|
| F (family structure) | NOT APPROVED — owner decision required |
| Method applicability | Partially defined (DGP_SIZE_VALID_CI) |
| Reading B (AC-N12/AC-P10) | RESOLVED — Reading B adopted |
| β₁=0.10 report-only | RESOLVED — excluded from claim-bearing |
| Statistical procedure | NOT ESTABLISHED — S-01 open |
| Positive DGP classification | PARTIALLY DEFINED |
| Series A/B rules | RESOLVED — two independent series |

**Candidate matrix:** Prepared as machine-readable `AC11_CANDIDATE_TASK_MANIFEST.json` (213 claim-bearing tasks). Unknown cells use `NOT VERIFIED` or `METHOD APPLICABILITY NOT SPECIFIED` — no fabricated values.

---

## 5. Evidence Status

| Evidence | Status |
|----------|--------|
| 304 matrix seed `2026112703` | CONSUMED — re-use prohibited |
| 275 matrix seed `5449285038804078282` | Diagnostic — not confirmatory |
| Launch-STATE hash vs supervision log | `LAUNCH-STATE NOT VERIFIED` (original snapshot absent) |
| STOP bypass claim | NOT ASSERTED — insufficient evidence |
| Diagnostic results confirmatory | NOT RECOGNIZED — diagnostic only |
