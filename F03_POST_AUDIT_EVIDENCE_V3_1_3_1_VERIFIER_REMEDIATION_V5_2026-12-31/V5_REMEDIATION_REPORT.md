# V5 Remediation Report — HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Verifier Remediation V5

Package: `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31`
Date: 2026-12-31
Based on: V4 remediation package
`F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V4_2026-12-31`
Remote main at task start: `f2ecb9cf37d50e912854f9caf3fc29543c60a56e`

---

## Scope

V5 remediates defects R-16, R-17 and R-18 (builds on V4 remediation of R-09 through
R-15). No V4 file or prior artifact was modified, deleted, renamed, replaced,
rebuilt or repackaged. No Git history was rewritten. All prior artifacts remain
unchanged.

## Defect R-16 — Git Data API base64 processing + false PASS

### Problem
`fetch_blob_by_sha()` called `base64.b64decode(content, validate=True)` directly on
Git Data API base64 `content`. GitHub line-wraps base64 content, so `validate=True`
failed with `Only base64 data is allowed`, the function returned empty data, and
the caller still printed `PASS: ZIP Git Data API blob cross-check successful`
(false PASS).

### Correction
- Strip only permitted ASCII whitespace (CR, LF, space, tab) before strict
  `validate=True` decoding — line-wrapped valid base64 accepted, malformed
  content rejected.
- `fetch_blob_by_sha()` returns a typed result with an explicit `ok` flag; a
  failed decode never returns an apparently valid result.
- Caller prints PASS only when `ok` is True; on failure prints FAIL and never
  appends a success message after a failure.

## Defect R-17 — SHA256_MANIFEST legacy schema

### Problem
V4 compared `sm_entry.get("size_bytes") != size`. The legacy V3.1.3.1
`SHA256_MANIFEST.json` schema has no `size_bytes` field (per entry: `sha256`,
`size`, `crc32`), so every entry produced a false "Size mismatch ... vs
SHA256_MANIFEST.json" (435 failures in V4 E2E log).

### Correction
- `size_bytes` compared only when present; absent = `NOT PROVIDED / N/A`.
- SHA-256 against SHA256_MANIFEST mandatory; ZIP_MANIFEST `Size`/`Crc32` and ZIP
  central-directory CRC mandatory; exact path-set equality enforced.
- Original immutable ZIP and manifests preserved unchanged.

## Defect R-18 — Rate-limit evidence consistency

### Correction
- Reconstructed evidence: verifier uses unauthenticated `urllib` → 60/hour core
  limit (GitHub-documented, probe-verified); `gh` authenticated → 5000/hour core
  limit (GitHub-documented, probe-verified). No per-call `X-RateLimit-Remaining`
  values are recorded in the E2E logs, so specific remaining-count figures are
  not claimed from the logs.
- Actual observed error: base64 decode failure (R-16), not rate-limit exhaustion.
- No HTTP 403 observed; live log's "7 core requests remaining at end" is positive
  (not exhausted).
- V5 optionally attaches the already-configured local `gh` token (Bearer) when
  available (5000/hour), falls back gracefully otherwise. Token kept in memory,
  never logged or written to disk.
- New V5 clarification note (`V5_FINDINGS.md`) explains the V4 documentation
  discrepancy. Historical V4 log/reports preserved unchanged.

## Test results (V5)

- pytest test count: 43; passed: 43; failed: 0; skipped: 0; exit code: 0.
- JUnit XML: `test_results_v5.xml` (tests="43" errors="0" failures="0" skipped="0").
- Test stdout: `test_stdout_v5.txt`; test stderr: `test_stderr_v5.txt`.

Classification:
- Production verifier behavior tests: 24
- Mocked integration tests: 13
- Fixture/metadata sanity tests: 6
- Live E2E: 2 (E2E-A + E2E-B, not counted in the 43 pytest cases)

## Live E2E

### E2E-A — D1 original clean package
- Target: `c17c0fad150a9ed92574c54d2352c93783bbf9c2`
- Expected parent: `ffca312510ec05ad0c9dba1b1fd2c219d54e037a` (confirmed)
- Package: `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`
- Inventory: `V3_1_3_1_EXPECTED_INVENTORY_C17.json` (444 files, 28 trees)
- Log: `e2e_a_v5.log`
- Result: **VERIFIED**
  - target commit, parent, main ancestry, recursive tree (truncated=false),
    blob inventory (444), tree inventory (28), raw files (444), git blob SHA-1,
    ZIP checks, manifest/sidecar — all True; 0 failures.

### E2E-B — D2 V2 corrective package
- Target: `3c1eda5717ea10deeb07b60baac09635eab08327` (regression)
- Expected parent: `e3ebb2fd58b2cee7b72afee62697a1fdc30cde47` (confirmed)
- Package: `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31`
- Inventory: `V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json` (8 files)
- Log: `e2e_b_v5.log`
- Result: **VERIFIED** (historical V4 timestamp of the earlier successful run is
  not misrepresented; this is a fresh V5 regression run).

E2E scoping note: E2E-A targets `c17c0fad...` (the D1 original clean package) and
E2E-B targets `3c1eda57...` (the D2 corrective package). Neither live E2E run
targets or validates commit `8cc78cd` — that commit is the V5 verifier package
itself. Publication integrity of `8cc78cd` (additions-only from `f2ecb9c`,
recursive tree truncated=false, V4 unchanged, fetch-back SHA-256/Git-blob SHA/
sidecar verification) is established separately under "Publication integrity"
and `verify_v5_publication.py`.

## Publication integrity

V5 is published as a new directory
`F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31/` with the
manifest generated from final exact bytes and the sidecar calculated after the
manifest is final. V4 and all earlier artifacts remain unchanged. Post-publication
verification fetches every V5 file through immutable raw URLs and verifies
SHA-256, Git blob SHA, sizes, manifest and sidecar; V4/prior artifacts confirmed
unchanged.

## Governance invariants (preserved without exception)

`STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`;
`G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`;
`F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`;
`P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`.

No confirmatory research, no protected holdout access, no orders, no production
changes, no modification to `user_data/autonomous_stop.txt`. No owner keys,
fingerprints, signatures, trust anchors or receipts generated.

## Acceptance criteria status

1. Git Data API base64 accepts valid whitespace-wrapped base64, rejects malformed — VERIFIED (tests + live E2E-A).
2. Failed blob verification never prints PASS — VERIFIED (tests + code).
3. Original SHA256 manifest schema accurately understood, no false size errors — VERIFIED (schema note + tests + live E2E-A).
4. ZIP_MANIFEST Size/CRC32 checks remain mandatory — VERIFIED (code + tests).
5. E2E-A completes VERIFIED — VERIFIED (live E2E-A log).
6. E2E-B remains valid — VERIFIED (live E2E-B log).
7. Tests cover positive and negative paths through production logic — VERIFIED.
8. Test counts and classifications precise — VERIFIED (43, classified above).
9. Rate-limit reporting evidence-based and internally consistent — VERIFIED (V5_FINDINGS.md).
10. V4 and all earlier artifacts untouched — VERIFIED.

F-F03-01 V5 technical remediation: COMPLETE. E2E-A is VERIFIED, so the V4/F-F03-01
closure condition is satisfied.
