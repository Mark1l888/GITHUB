# F03_F02_LIVE_CLOSEOUT_2027-01-01

HYBRID AC-11 V7 / F-F03-01 — final bounded live F-02 verification closeout report
(additive publication package; read-only verification; no prior artifacts modified)

## Package contents

| File | Role |
|------|------|
| `README.md` | This package overview |
| `F02_LIVE_VERIFICATION_REPORT.md` | Full F-02 live verification report: observed references, independently reproduced checks, live verifier results, unit-test accounting, classification, governance status |
| `verifier_stdout.txt` | Exact stdout of the live production-verifier run (exit code 0) |
| `verifier_stderr.txt` | Exact stderr of the live production-verifier run (empty) |
| `unit_test_results.txt` | Exact output of the regression test suite (`python -m unittest -v`) |
| `MANIFEST-SHA256.txt` | SHA-256 manifest covering the five payload files above |
| `MANIFEST-SHA256.txt.sha256` | `.sha256` sidecar for `MANIFEST-SHA256.txt` |

## Result summary

- Observed `main` HEAD: `34b09da9c02dbbb31525dc773af8bba39a71ac3f` (matches the expected immutable reference)
- Erratum commit `34b09da9...` direct parent: `30bbca3f51c45515a07c5b6cbeb6f15aff091bba`; erratum adds exactly 4 files in its new directory; no prior paths modified or deleted
- Live production verifier exit code: `0`; stderr empty; 38/38 checks passed
- **F-02 LIVE CLASSIFICATION: SUPERSEDED** (all required conditions verified by the live run)
- Unit tests: 31 ran, 30 passed, 0 failed, 1 skipped (opt-in live integration test; baseline 30/0/1/31 matched)

## What this does NOT claim

- D9 verification: **NOT VERIFIED**
- Formal F-F03-01 closure: **NOT CLAIMED**
- No confirmatory research, no Protected Holdout access, no Gate/Registry invocation, no orders, no production configuration changes

## Governance flags (unchanged)

`STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`; `owner_approval = false`;
`G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`;
`P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`.

`user_data/autonomous_stop.txt` is untouched. This package is additive only: a new directory on `main`,
no existing file modified, deleted, force-pushed, reset, rebased, or amended.
