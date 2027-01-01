# F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01

HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Immutable Commit Fetch-Back Verifier V6

V6 targeted remediation of defects identified by the independent final audit of
V5 (F-01, F-02, F-03, F-04, F-05, F-06/F-07, F-09, R-16), building on V5
(R-16, R-17, R-18) and V4 (R-09 through R-15).

Published as a new directory; no V5 or earlier file was modified, deleted,
renamed, replaced, rebuilt or repackaged. No Git history was rewritten.

Remote main at task start: `4f329d4f07e28eead71a137251b25e084803cf9b`
Date: 2027-01-01

## Contents

| File | Description |
|------|-------------|
| `README.md` | This file |
| `V6_REMEDIATION_REPORT.md` | V6 remediation report (all defects) |
| `V6_FINDINGS.md` | V6 findings incl. R-18 evidence correction, R-16 Base64, F-09 security |
| `fetchback_verify_immutable_commit_v6.py` | V6 production verifier |
| `test_fetchback_immutable_commit_v6.py` | V6 deterministic unit tests (85 cases) |
| `test_results_v6.xml` | JUnit XML |
| `test_stdout_v6.txt` | Exact test stdout |
| `test_stderr_v6.txt` | Exact test stderr |
| `e2e_a_v6.log` | Live E2E-A log (D1, VERIFIED) |
| `e2e_b_v6.log` | Live E2E-B log (D2, VERIFIED) |
| `mutation_results_v6.txt` | Mutation testing results (M1-M8 all KILLED) |
| `verify_v6_publication.py` | Read-only publication integrity verifier (F-06) |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` | V6 manifest (SHA-256 of final exact bytes) |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` | V6 sidecar (SHA-256 of manifest) |
| `V3_1_3_1_EXPECTED_INVENTORY_C17.json` | Expected inventory for E2E-A (444 files, 28 trees) |
| `V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json` | Expected inventory for E2E-B (8 files) |

No `.pyc`, `.pyo`, `__pycache__`, `.pytest_cache` or temporary files are included.
No credentials or tokens are included.

## Defects remediated

- **F-01** — Raw-file mismatch crash: `verify_raw_file()` failures are dicts
  `{"path", "msg"}`; caller unpacks safely. No `ValueError` on mismatch.
- **F-02** — ZIP payload verification uses INTERNAL manifests extracted from ZIP
  bytes; external copies never replace internal. Missing/null/malformed/duplicate
  manifests fail the ZIP stage.
- **F-03** — E2E logs regenerated with final V6 verifier (e2e_a_v6.log, e2e_b_v6.log).
- **F-04** — Negative tests no longer use `allow_partial=True` for mandatory
  protections. All 8 mutation testing mutants (M1–M8) KILLED.
- **F-05** — R-18 evidence statements corrected: no unsupported rate-limit claims.
- **F-06/F-07** — `verify_v6_publication.py` added; `8cc78cd` vs `4f329d4` clearly distinguished.
- **F-09** — Security hardening: Authorization only for `api.github.com`, never for `raw.githubusercontent.com`.
- **R-16** — Strict canonical Base64 validation: excess padding, content after padding, non-canonical rejected.

## Verification results

- Unit tests: 85 passed, 0 failed, 0 skipped (exit code 0).
- Mutation testing: M1–M8 all KILLED.
- Live E2E-A: VERIFIED (target `c17c0fa...`, 444 blobs, 28 trees, ZIP checks).
- Live E2E-B: VERIFIED (target `3c1eda57...`, 8 files, ZIP NOT APPLICABLE).

## Running the verifier (offline tests)

```
py test_fetchback_immutable_commit_v6.py
```

or with pytest + JUnit XML:

```
py -m pytest test_fetchback_immutable_commit_v6.py --junitxml=test_results_v6.xml
```

No real network is required for the unit tests (urllib is mocked).

## Running live E2E

Live E2E requires GitHub access (read-only). Example (E2E-A):

```
py -c "import fetchback_verify_immutable_commit_v6 as V; import sys; sys.argv = ['fetchback_verify_immutable_commit_v6.py', '--target-commit', 'c17c0fad150a9ed92574c54d2352c93783bbf9c2', '--expected-parent', 'ffca312510ec05ad0c9dba1b1fd2c219d54e037a', '--check-main-descends', '--repo', 'Mark1l888/GITHUB', '--package-dir', 'F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31', '--expected-inventory', 'V3_1_3_1_EXPECTED_INVENTORY_C17.json', '--enforce-zip-count']; V.main()"
```

Example (E2E-B):

```
py -c "import fetchback_verify_immutable_commit_v6 as V; import sys; sys.argv = ['fetchback_verify_immutable_commit_v6.py', '--target-commit', '3c1eda5717ea10deeb07b60baac09635eab08327', '--expected-parent', 'e3ebb2fd58b2cee7b72afee62697a1fdc30cde47', '--check-main-descends', '--repo', 'Mark1l888/GITHUB', '--package-dir', 'F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31', '--expected-inventory', 'V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json']; V.main()"
```

The verifier uses only locally configured authentication, if available (`gh`),
and falls back to unauthenticated access otherwise. No credentials are stored
or logged. Real orders, demo/paper orders, private API keys, production changes
and modifications to `user_data/autonomous_stop.txt` are NOT performed.

## Governance

`STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`;
`G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`;
`F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`;
`P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`.

No confirmatory research, no protected holdout access, no orders, no production
changes, no modification to `user_data/autonomous_stop.txt`. No owner keys,
fingerprints, signatures, trust anchors or receipts generated.
