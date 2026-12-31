# F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31

HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Immutable Commit Fetch-Back Verifier V5

Remote main at task start: `f2ecb9cf37d50e912854f9caf3fc29543c60a56e`
Date: 2026-12-31

## Purpose

V5 remediation of defects R-16, R-17 and R-18, building on the V4 remediation of
R-09 through R-15. Published as a new directory; no V4 file or prior artifact
was modified, deleted, renamed, replaced, rebuilt or repackaged. No Git history
was rewritten.

## Contents

| File | Description |
|---|---|
| `README.md` | This file |
| `V5_REMEDIATION_REPORT.md` | V5 remediation report (R-16, R-17, R-18) |
| `V5_FINDINGS.md` | V5 findings incl. R-18 rate-limit evidence reconstruction and V4 documentation discrepancy |
| `V4_INTERNAL_MANIFEST_SCHEMA_NOTE.md` | Actual SHA256_MANIFEST.json / ZIP_MANIFEST.json schemas (R-17 investigation) |
| `fetchback_verify_immutable_commit_v5.py` | V5 production verifier |
| `test_fetchback_immutable_commit_v5.py` | V5 deterministic unit tests (43 cases) |
| `test_stdout_v5.txt` | Exact test stdout |
| `test_stderr_v5.txt` | Exact test stderr |
| `test_results_v5.xml` | JUnit XML |
| `e2e_a_v5.log` | Live E2E-A log (D1) |
| `e2e_b_v5.log` | Live E2E-B log (D2 regression) |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` | V5 manifest (SHA-256 of final exact bytes) |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` | V5 sidecar (SHA-256 of the manifest) |

No `.pyc`, `.pyo`, `__pycache__`, `.pytest_cache` or temporary files are included.
The original V3.1.3.1 ZIP is NOT duplicated here.

## Defects remediated

- **R-16** — Git Data API base64 processing: line-wrapped valid base64 accepted,
  malformed content rejected; `fetch_blob_by_sha()` returns an explicit `ok`
  flag; caller prints PASS only on a fully-ok result, never after a failure.
- **R-17** — SHA256_MANIFEST legacy schema: absent `size_bytes` treated as
  `NOT PROVIDED / N/A`, not a mismatch; ZIP_MANIFEST Size/CRC32 mandatory.
- **R-18** — Rate-limit evidence: base64 decode failure (not rate-limit
  exhaustion) was the observed error; V5 optionally uses the already-configured
  local `gh` token (5000/hour) with unauthenticated fallback (60/hour).

## Verification results

- Unit tests: 43 passed, 0 failed, 0 skipped (exit code 0).
- Live E2E-A: VERIFIED (target `c17c0fad...`, 444 blobs, 28 trees, ZIP checks).
- Live E2E-B: VERIFIED (regression, target `3c1eda57...`, 8 files).

E2E scoping note: E2E-A targets `c17c0fad...` (D1 original clean package) and
E2E-B targets `3c1eda57...` (D2 corrective package). Neither live E2E run
targets commit `8cc78cd` — that commit is the V5 verifier package itself.
Publication integrity of `8cc78cd` is established separately via fetch-back
SHA-256/Git-blob SHA/sidecar verification against immutable raw URLs.

## Running the verifier (offline tests)

```
py test_fetchback_immutable_commit_v5.py
```
or with pytest + JUnit XML:
```
py -m pytest test_fetchback_immutable_commit_v5.py --junitxml=test_results_v5.xml
```

No real network is required for the unit tests (urllib is mocked).

## Running live E2E

Live E2E requires GitHub access (read-only). Example (E2E-A):

```
py fetchback_verify_immutable_commit_v5.py \
    --target-commit c17c0fad150a9ed92574c54d2352c93783bbf9c2 \
    --expected-parent ffca312510ec05ad0c9dba1b1fd2c219d54e037a \
    --check-main-descends \
    --repo Mark1l888/GITHUB \
    --package-dir F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31 \
    --expected-inventory V3_1_3_1_EXPECTED_INVENTORY_C17.json \
    --enforce-zip-count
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
