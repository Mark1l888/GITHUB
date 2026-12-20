# Task Disposition Crosswalk — proposal vs authority

**Status: PROTOCOL CONFORMANCE FAIL for the frozen manifest; FAIL-CLOSED behaviour VERIFIED.**

## 1. The five layers that must not be conflated

| Layer | What it contains | Authority |
|---|---|---|
| Raw inventory | 278 `(dgp, kind, β, method)` identities from `DGP_SIZE_VALID_CI` | None — identity only |
| Candidate task manifest (`manifests/candidate_task_manifest.json`) | 278 records with **proposed** dispositions | Proposal only |
| Proposed dispositions | APPLICABLE 188, REPORT_ONLY 64, BLOCKER_REPORTING 23, METHOD_INAPPLICABLE 3 | Not owner-approved |
| Authoritative `task_disposition()` (`ac11_common.py:333-352`) | D10 METHOD_INAPPLICABLE (3), positive β=0.10 REPORT_ONLY (64), else PENDING_OWNER_DECISION (211) | Only two recognized authorities: D10, prereg Element 5 |
| Executable / acceptance-bearing set | Under current governance: **0 tasks** | DQ-1/DQ-2/DQ-3 open; execution blocked |

All counts were independently reproduced from the JSON (278 records; exact
proposed counts) and from `population_summary()`: raw 278, D10-inapplicable 3,
recognized-after-D10 275, report-only 64, pending 211, execution-eligible 0,
PASS-eligible 0.

## 2. Proposed → authoritative cross-tab

| Proposed | Count | Authoritative result |
|---|---:|---|
| APPLICABLE | 188 | PENDING_OWNER_DECISION (all 188) |
| BLOCKER_REPORTING | 23 | PENDING_OWNER_DECISION (all 23) |
| REPORT_ONLY | 64 | REPORT_ONLY (agrees) |
| METHOD_INAPPLICABLE | 3 | METHOD_INAPPLICABLE (agrees — AC-P6 `subsampling_studentized`, β=0.10/0.20/0.40) |
| **Total** | **278** | 3 inapplicable + 64 report-only + **211 pending** |

Positive β=0.20 and β=0.40 entries (65 + 65) are authoritative-PENDING even
though most are proposed APPLICABLE. Positive β=0.10 has 65 records: 64
REPORT_ONLY + 1 METHOD_INAPPLICABLE (AC-P6).

## 3. `BLOCKER_REPORTING` treatment

The string `BLOCKER_REPORTING` does **not** appear in `ac11_common.py`; it is not
a member of `DISPOSITION_VALUES`, and `validate_manifest_records()` raises
`ManifestValidationError` for it. It therefore:

* cannot enter the canonical structural hash;
* cannot authorize computation;
* cannot be counted as PASS;
* would be lost from the authoritative view unless reported separately.

In this package it is recorded only as a **transparent, non-authorizing
reporting classification**. `assert_no_pending_executable()` raises if a
`BLOCKER_REPORTING`, `REPORT_ONLY`, `METHOD_INAPPLICABLE` or `PENDING` record is
marked executable or PASS-counted. A proposed `APPLICABLE` record marked
executable is rejected unless a separate owner decision reference is supplied.

## 4. Semantic hash

`canonical_task_manifest_semantic_hash()` (`ac11_common.py:474-531`) normalizes
each record to `(dgp_id, kind, beta1_true, method_name)` and takes the disposition
from `task_disposition()`, **ignoring the manifest's own disposition claim**.
Independent recomputation on the 278 records gives
`941143d60a8b9c12bfed84e8c0fa59a596747c069d8e2cea1183a84d67942b62`, matching
the frozen Release Lock. Mutating a proposed disposition leaves this hash
unchanged (test C05) — the intended fail-closed property.

Additional finding F-19: `canonical_task_manifest_hash()` requires `beta1_true`
while the shipped records use `beta1`, so the structural hash path rejects the
actual artifact. This is fail-closed (raises), not PASS-forcing; documented, not
silently patched.

## 5. DQ-1 / unfinished work

DQ-1 (approved manifest) remains OPEN. Under current governance the executable
and PASS-eligible sets are zero. A manifest proposal does not close DQ-1, and
"all tasks computed" would not close it either. No owner decision or DQ state was
modified by this work.

## 6. Tests

* C01 — proposed counts and authoritative `PENDING` for a sample APPLICABLE task.
* C02 — authoritative counts and zero execution/PASS eligibility.
* C03 — unknown/non-authorizing disposition cannot become executable.
* C04 — report-only and blocker-reporting excluded from acceptance.
* C05 — semantic hash reflects authoritative identity and ignores proposals.

No test imports or calls a confirmatory runner.
