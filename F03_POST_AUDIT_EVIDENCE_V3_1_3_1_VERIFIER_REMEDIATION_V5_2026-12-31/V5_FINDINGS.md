# V5 Findings — HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Verifier Remediation V5

Package: `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31`
Date: 2026-12-31

This document records the findings for defects R-16, R-17 and R-18, including the
reconstructed API/rate-limit evidence and the explicit explanation of the V4
documentation discrepancy (R-18).

---

## R-16 — Git Data API base64 failure and false PASS message

### Observed defect (V4)

During E2E-A the live log recorded:

```
FAIL: Git Data API blob base64 decode failed: Only base64 data is allowed
PASS: ZIP Git Data API blob cross-check successful
```

`fetch_blob_by_sha()` called `base64.b64decode(content, validate=True)` directly
on the Git Data API `content`. GitHub returns base64 content that can be
line-wrapped (includes LF / CRLF whitespace), so `validate=True` rejected it,
the function returned empty data, and yet the caller unconditionally printed
`PASS: ZIP Git Data API blob cross-check successful` — a false PASS.

### Root cause

1. `base64.b64decode(content, validate=True)` does not tolerate line-wrapped
   base64 (LF/CRLF/space/tab).
2. On decode failure the function returned `{"data": b"", ...}` with no status
   flag.
3. The caller printed the success message unconditionally after the per-check
   pass/fail branch, so PASS was emitted even when verification had failed.

### Correction (V5 `fetchback_verify_immutable_commit_v5.py`)

- `fetch_blob_by_sha()` now strips only permitted ASCII whitespace (CR, LF,
  space, tab) from the content before strict `base64.b64decode(..., validate=True)`.
  Line-wrapped valid base64 (LF or CRLF) and whitespace around content are
  accepted; invalid alphabet characters and malformed padding are still rejected.
- The function returns a typed result with an explicit `ok` flag. A failed decode
  never yields an apparently valid result (`ok=False`, empty `data`).
- The caller prints `PASS: ZIP Git Data API blob cross-check successful` ONLY
  when `ok` is True. On failure it prints `FAIL: ... blob cross-check failed ...`
  and never appends a success message after a failure.

### Verification

- E2E-A (live): `PASS: ZIP Git Data API blob cross-check successful` and
  `PASS: ZIP independent git blob SHA-1 confirmed` are now genuine (result
  VERIFIED).
- Unit tests cover: valid base64 without whitespace, LF wrapping, CRLF wrapping,
  permitted whitespace around content (positive); invalid alphabet character,
  malformed padding, missing API `size`, incorrect API `size`, incorrect API SHA,
  content not hashing to requested Git SHA (negative); caller does not print PASS
  on failure / prints PASS on valid response only.

---

## R-17 — SHA256_MANIFEST legacy schema compatibility

### Observed defect (V4)

The V4 live E2E log showed 435 failures:

```
Size mismatch <path> vs SHA256_MANIFEST.json
```

### Root cause (schema investigation)

The original V3.1.3.1 `SHA256_MANIFEST.json` schema provides, per payload entry,
`sha256`, `size`, and `crc32` — but NOT `size_bytes`. A search for `size_bytes`
in the extracted manifest returned zero matches. V4 compared
`sm_entry.get("size_bytes") != size`, so the absent field (`None`) compared
unequal to every actual size, producing 435 false failures.

The companion `ZIP_MANIFEST.json` schema provides `Path`, `Sha256`, `Size`,
`Crc32` per entry.

### Correction (V5)

- `size_bytes` is compared only when present; when absent (legacy schema) it is
  treated as `NOT PROVIDED / N/A`, not a mismatch.
- SHA-256 against SHA256_MANIFEST.json remains mandatory.
- ZIP_MANIFEST `Size`/`Crc32` and ZIP central-directory CRC checks remain
  mandatory. Full path-set equality between both manifests and the ZIP payload is
  enforced.

The original immutable ZIP and its manifests were NOT modified, rebuilt, or
repackaged. See `V4_INTERNAL_MANIFEST_SCHEMA_NOTE.md` for the full schema
documentation.

### Verification

E2E-A (live) completes VERIFIED with zero "Size mismatch ... vs SHA256_MANIFEST.json"
failures. Unit tests cover the legacy-schema pass case plus SHA mismatch, wrong
`size_bytes` (when present), missing/wrong ZIP-mandated Size, wrong CRC32,
missing path, extra path, valid synthetic archive, and the 437/435/2 structure.

---

## R-18 — Rate-limit evidence inconsistency

### Published (V4) claims

- Live E2E log: `7 core requests remaining at end`.
- V4 remediation report: `11 core requests remaining`.
- V4 addendum: the unauthenticated 60/hour GitHub core API rate limit was
  exhausted.
- Live log does NOT show an actual HTTP 403 response.

The explicit observed error during the ZIP Git Data API call was a base64 decode
failure (R-16), not a rate-limit response.

### Reconstructed evidence

The verifier's `fetch_json`/`fetch_bytes` use `urllib.request` without an
Authorization header by default, i.e. the **unauthenticated 60/hour GitHub core
API limit**. V5 optionally attaches the already-configured local `gh` token
(Bearer) when available, raising the effective limit to the **authenticated
5000/hour core limit**; it falls back gracefully when no local authentication is
configured. The token is resolved once per process, kept in memory only, and
never logged or written to disk.

These limits (60/hour unauthenticated; 5000/hour authenticated) are GitHub's
published core API limits and were probe-verified separately from the E2E logs.
No per-call `X-RateLimit-Remaining` values are recorded in the E2E logs, so
specific remaining-count figures are not claimed from the logs.

### Determination

The error during the ZIP Git Data API call was a **base64 decode failure**
(R-16), not:
- a primary rate limit (no HTTP 403; remaining core requests were positive),
- a secondary/abuse rate limit (no such response present),
- another API or transport error.

The live log's "7 core requests remaining at end" is a POSITIVE remaining count,
so the core limit was NOT exhausted. The V4 addendum's claim that the
unauthenticated 60/hour limit was exhausted is inconsistent with both the live
log ("7 remaining") and the absence of any HTTP 403.

### Primary vs secondary limits

- Primary (core) limit: governs REST API calls; unauthenticated 60/hour,
  authenticated 5000/hour. Exhaustion returns HTTP 403 with
  `X-RateLimit-Remaining: 0`. Not observed.
- Secondary (abuse) limit: separate, not documented by rate-limit headers; no
  secondary-limit response was observed.

### Discrepancy explanation (V4 documentation)

The V4 report/addendum attributed the run's difficulty to rate-limit exhaustion
(11 remaining / "exhausted"), but the live log shows the actual blocker was the
R-16 base64 decode failure, which (due to the R-16 false-PASS bug) was reported
as a successful ZIP blob cross-check. The remaining-core-requests figures (7 in
the log vs 11 in the report) are mutually inconsistent and neither reflects an
exhausted limit. V5 preserves the historical V4 log and reports unchanged and
records this corrected evidence here.

### Evidence capture (available at run time)

- HTTP status: 200 for successful calls; no HTTP 403 observed.
- `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`: available
  from GitHub API responses; not stored persistently.
- Request timestamp: not recorded by V4; V5 does not fabricate timestamps.
- No credentials or authorization headers are stored or logged.

---

## Test classification (V5)

| Label | Count | Description |
|---|---|---|
| pytest test count | 43 | Total `pytest`-collected unittest cases; all passed, 0 failed, 0 skipped |
| Production verifier behavior tests | 24 | Direct invocation of `verify_zip_payload` (13) and `fetch_blob_by_sha` (11) |
| Mocked integration tests | 13 | `run_verification` with a mocked `urlopen` dispatcher (caller PASS logic, blob verification, parent/descent, truncated tree, manifest+sidecar, full success) |
| Fixture/metadata sanity tests | 6 | SHA validation and raw-URL construction |
| Live E2E | 2 | E2E-A (VERIFIED) and E2E-B (VERIFIED), run against live GitHub |

The 43 pytest count is accurate and is not represented as 43 full verifier
integration tests; only the mocked-integration subset exercises `run_verification`.

## Historical artifact preservation

V4 and all earlier artifacts (V3.1.3.1 ZIP and manifests, V3 verifier package,
V4 verifier package, V4 manifest/sidecar, V4 addendum, all prior AC-11 evidence)
remain untouched. No Git history was rewritten; no force-push/reset/rebase/amend.

## Governance

`STOP = ACTIVE`, `Research Status = PAUSED`, `can_run_confirmatory = NOT ALLOW`,
`G-02 = BLOCKED BY OWNER`, `H-09 = BLOCKED BY OWNER`, `owner_approval = false`,
`F-M02 = OWNER DECISION REQUIRED`, `D9 = NOT VERIFIED`,
`P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`.

No confirmatory research, no protected holdout access, no orders, no production
changes, no modification to `user_data/autonomous_stop.txt`. No owner keys,
fingerprints, signatures, trust anchors or receipts were generated.
