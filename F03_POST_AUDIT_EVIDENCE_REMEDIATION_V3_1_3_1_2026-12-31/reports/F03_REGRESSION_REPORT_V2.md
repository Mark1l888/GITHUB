# F-F03-01 Regression Report (V2) — V3.2 Candidate 661-Node Baseline

## Overview

This report documents the clean re-run of the immutable V3.2 Candidate 661-node
suite on the intended Windows environment, using the correct explicit package
parameters. Per §7, this is reported as the **immutable Candidate regression
result**, separate from the evidence-pipeline tests, and is **NOT** labeled a
full post-audit remediation pass.

## Command

```
python -m pytest -v --junitxml=JUNIT_XML.xml --archive-path=<V3.2 ZIP> --package-profile=ac11 --expected-phase=2.3.2.4.2
```

## Environment

| Field | Value |
|-------|-------|
| Repository | https://github.com/Mark1l888/GITHUB |
| Branch | `main` |
| Archive | `AC11_PHASE2_3_2_4_2_V3_2_TARGETED_REMEDIATION_CANDIDATE_2026-12-29.zip` |
| Archive SHA-256 | `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` |
| Archive size | 609,812 bytes |
| Sidecar | `...zip.sha256` containing lowercase hash |
| Working directory | Clean extraction (`regression/v32_clean_extract/`) — no prior mutation patches or modified dependency manifests |
| Python | 3.12.10 (CPython, `C:\Program Files\Python312\python.exe`) |
| pytest | 9.2.0 |
| cryptography | 51.0.1 |
| OS | Windows 11 Pro, win32 |
| `git` | 2.55.0.windows.2 |

## Archive and sidecar verification (before execution)

| Check | Result |
|-------|--------|
| Archive SHA-256 verified | `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` ✓ |
| Archive size verified | 609,812 bytes ✓ |
| Sidecar present and correct | lowercase hash ✓ |

## Result

| Metric | Value |
|--------|-------|
| Collected | 661 |
| Passed | 658 |
| Skipped | 3 |
| Failed | 0 |
| Errors | 0 |
| Exit code | 0 |
| Duration | 822.61s (0:13:42) |

The 3 skips are justified v16-only profile tests correctly skipped under
`--package-profile=ac11` (matching the V3.1 baseline pattern).

## Regression classification

**No failures occurred**, so no failure classifications are required. There are
no node IDs to classify and no classifications to assign.

| Classification | Used? | Count |
|----------------|-------|-------|
| INTRODUCED_BY_REMEDIATION | No | 0 |
| PRE_EXISTING_CONFIRMED | No | 0 (not established; no evidence) |
| ENVIRONMENT_DIFFERENCE | No | 0 |
| NONDETERMINISTIC | No | 0 |
| INVALID_TEST_INVOCATION | No | 0 |
| HISTORICAL_RUN_UNVERIFIABLE | Yes (historical run only) | The original `636/25` run |
| UNRESOLVED | No | 0 |

## Historical 636/25 status

**`HISTORICAL_RUN_UNVERIFIABLE`.**

The original `636 passed / 25 failed` run has no preserved raw log, JUnit XML,
exact node IDs, command line, archive hash, sidecar bytes, or exit code. It is
not possible to confirm or deny the claim, to label the 25 failures
`PRE_EXISTING_CONFIRMED`, or to attribute them to any cause. This report does
not characterize the original run as an invalid invocation.

## Separation of suites

- The 661-node suite belongs to the immutable V3.2 Candidate (this report).
- The evidence-pipeline code has its own test suite
  (`adversarial_tests/test_validator_rejection.py`, 22 tests), reported in the
  F-M03 report.
- The baseline Candidate run is **not** labeled a full post-audit remediation
  pass.

## Artifacts

| Artifact | Path |
|----------|------|
| Full-suite raw log | `regression/FULL_TEST_RAW_LOG.txt` |
| JUnit XML | `regression/JUNIT_XML.xml` |
| Node inventory | `regression/node_inventory.json` |
