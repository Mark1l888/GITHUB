# V6 Findings — HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Verifier Remediation V6

Package: `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01`
Date: 2027-01-01
Based on: V5 remediation package `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31`

This document records the findings confirmed by independent re-verification of V5
and the targeted remediation applied in V6. Every V5 finding was independently
reproduced before being accepted as a hypothesis; none were accepted automatically.

---

## F-01 — Raw-file mismatch crash (unpacking list of strings as path,msg)

### Confirmed defect (V5)

`verify_raw_file()` returned `r.failures` as a list of strings. The caller did:

```python
sha_errors.extend(r.failures)
for path, msg in sha_errors[:10]:
    fail(f"Per-file verification error {path}: {msg}")
```

When a raw-file mismatch occurred, each string was unpacked as two elements,
raising `ValueError: too many values to unpack`. The independent auditor
reproduced this by modifying a README in synthetic probe P6.

### Root cause

Incompatible data structures: `r.failures` contains plain strings (messages only),
but the caller expects `(path, msg)` tuples. The file identity (`rel_path`) is
lost when failures are accumulated into `sha_errors`.

### Correction (V6)

`RawFileResult.failures` is now a list of dicts `{"path": ..., "msg": ...}` so
that path and reason are always preserved together. The caller iterates over
dict entries and accesses `entry["path"]` / `entry["msg"]` explicitly. No
unpacking crash can occur. A single file error does not prevent processing of
remaining files. All errors appear in the final report.

### Tests

- `test_wrong_raw_sha256_no_crash` — wrong raw SHA-256, no crash, path+msg preserved
- `test_wrong_raw_size_no_crash` — wrong raw size, no crash, diagnostic reported
- `test_wrong_git_blob_sha_no_crash` — wrong Git blob SHA-1, no crash
- `test_unavailable_raw_url_no_crash` — unreachable raw URL, no crash
- `test_multiple_raw_mismatches_all_reported` — multiple simultaneous mismatches
- `test_sha_errors_are_dicts_not_strings` — failures are dicts, not plain strings

---

## F-02 — ZIP payload verification uses INTERNAL manifests

### Confirmed defect (V5)

V5 downloaded the ZIP, then fetched `SHA256_MANIFEST.json` and `ZIP_MANIFEST.json`
as separate external raw requests. External manifest content was used as a
substitute for the manifests inside the ZIP. Additionally, `verify_zip_payload()`
allowed both manifests to be absent and skipped per-entry verification.

The independent auditor reproduced a false `VERIFIED` path on a synthetic D2
fixture.

### Root cause

External manifest copies can be tampered independently of the ZIP payload.
Using them instead of the ZIP-internal manifests breaks the chain of integrity.
Absent/null manifests must never mean "skip verification."

### Correction (V6 / F-02)

Mandatory sequence enforced:

1. Download ZIP by immutable raw URL containing full target commit SHA.
2. Verify ZIP size and SHA-256 against expected inventory.
3. Open the ZIP bytes.
4. Extract `SHA256_MANIFEST.json` and `ZIP_MANIFEST.json` from the ZIP.
5. Verify both records exist exactly once.
6. Parse and validate types, structure, mandatory fields.
7. Pass verified internal manifest objects to the production ZIP verifier.
8. Verify paths, SHA-256, Size, CRC32, central-directory CRC.
9. If external copies exist in the package, verify byte-equality with internal
   copies; they never replace internal manifests.

Strict validation detects: manifest path set != payload path set; SHA256 manifest
path set != ZIP manifest path set; SHA-256 mismatch; Size mismatch; CRC32
mismatch; central-directory CRC mismatch; missing entry; duplicate path; extra
path; malformed manifest; null manifest; wrong top-level type; empty/incomplete
structure.

`--no-enforce-zip-count` disables only the fixed 437/435/2 entry counts. It never
disables mandatory manifest, path-set, SHA-256, Size, or CRC32 checks.

### Tests

- `test_internal_manifests_from_zip_pass` — valid internal manifests pass
- `test_missing_internal_manifests_fail` — missing manifests fail
- `test_null_internal_sha256_manifest_fail` — null SHA256 manifest fails
- `test_null_internal_zip_manifest_fail` — null ZIP manifest fails
- `test_duplicate_path_in_zip_manifest_fail` — duplicate Path fails (no silent overwrite)
- `test_malformed_internal_sha256_manifest_fail` — malformed manifest fails
- `test_sha256_mismatch_internal_manifest_fail` — SHA mismatch fails
- `test_size_mismatch_internal_manifest_fail` — Size mismatch fails
- `test_crc32_mismatch_internal_manifest_fail` — CRC32 mismatch fails
- `test_manifest_path_set_not_equal_payload_fail` — path set mismatch fails
- `test_no_enforce_zip_count_still_checks_manifests` — counts disabled, manifest checks remain

---

## F-04 — Negative tests strengthened (no allow_partial crutch)

### Confirmed defect (V5)

Part of the negative tests used `allow_partial=True`, under which V5 deliberately
does not return `VERIFIED`. Therefore `assertFalse(ok)` could pass even when the
protection under test did not work. Mutation testing showed 5 of 8 known mutants
survived the V5 test suite.

### Correction (V6 / F-04)

- Every negative test using `allow_partial=True` for mandatory production
  protection was removed or rewritten with a valid expected inventory.
- Negative tests assert specific stage failures and specific diagnostics, not
  just `assertFalse(ok)`.
- Baseline fixture + exactly one changed element proves each protection.

### Mutation testing: all 8 known mutants KILLED

| Mutant | Change | Killing test |
|--------|--------|--------------|
| M1 | Disabled `truncated` check | `test_m1_truncated_tree_not_skipped` |
| M2 | Ignored main ancestry failure | `test_m2_main_ancestry_failure_detected` |
| M3 | Unconditional inventory match | `test_m3_inventory_comparison_not_unconditional` |
| M4 | Print PASS regardless of `ok` on blob failure | `test_m4_no_pass_on_blob_failure` |
| M5 | Re-require `size_bytes` | `test_m5_size_bytes_optional_in_legacy_schema` |
| M6 | Remove Base64 whitespace stripping | `test_m6_whitespace_stripping_required` |
| M7 | Disable raw-file SHA-256 check | `test_m7_raw_sha256_check_required` |
| M8 | Disable manifest sidecar check | `test_m8_sidecar_check_required` |

Additional F-04 tests: modified raw file, multiple simultaneous raw mismatches,
corrupted internal ZIP manifest, null internal ZIP manifest, duplicate Path,
external manifest copy != internal, sidecar mismatch, full successful E2E fixture
with valid inventory, full negative scenario with one targeted error.

---

## F-05 — R-18 evidence statements corrected

### Confirmed issues (V5)

- Claim of no rate-limit exhaustion based on `7 core requests remaining` line
- Claim `No HTTP 403 observed`
- Claim of HTTP 200 status without saved raw status records
- `probe-verified` for 60/hour and 5000/hour limits without published raw probe results
- Interpretation of historical numbers 7 and 11 as confirmed remaining-count values

The independent auditor established that `7 core requests remaining at end` is in
the application's Assessment section, not in raw HTTP headers. No per-call
`X-RateLimit-*` headers were preserved to independently reconstruct the rate-limit
state in V4.

### Correction (V6 / F-05)

V6 documentation:

1. States directly that the observed ZIP Git Data API error was a Base64 decoding
   failure (R-16), not rate-limit exhaustion.
2. Does not claim this proves absence of other limits or errors.
3. Does not claim the rate limit was or was not exhausted during V4 run —
   preserved raw evidence is insufficient.
4. Does not interpret numbers 7 and 11 as verified remaining-count values.
5. Distinguishes application-formed strings from true HTTP response headers.
6. Does not assert `No HTTP 403` without raw HTTP status records.
7. Does not assert HTTP 200 for all calls without raw status evidence.
8. Does not use `probe-verified` without raw probe results in the evidence package.
9. Does not fabricate status codes, headers, request timestamps, reset times, or
   remaining request counts.

Correct conclusion:

> The specific ZIP blob error was a Base64 decoding failure. The historical V4
> rate-limit state cannot be determined from the preserved evidence.

R-18 status: documentary correction complete / historical state indeterminate.

---

## F-09 — Security hardening (Authorization only for api.github.com)

### Confirmed issue (V5)

`_request_headers()` added Authorization regardless of URL, and `fetch_bytes()`
used the same headers for `raw.githubusercontent.com`. A Bearer token could be
sent to the raw content host, and cross-host redirects could carry Authorization.

### Correction (V6 / F-09)

1. Bearer token sent only to GitHub API host `api.github.com`.
2. Raw content host `raw.githubusercontent.com` never receives Authorization.
3. Cross-host redirect does not carry Authorization to another host (urllib does
   not forward Authorization on cross-origin redirects).
4. No shell used to build commands containing the token (`subprocess.run` with
   list args, no `shell=True`).
5. Token never appears in stdout, stderr, traceback, log, manifest, or test
   artifact.
6. Token never written to disk.
7. Fallback preserved when `gh` is absent or user is not authenticated.
8. Tested with dummy token and mocked requests.
9. `urllib` redirect handling verified by design (no Authorization on cross-origin
   redirect).

### Tests

- `test_authorization_only_for_api_github`
- `test_no_authorization_on_raw_github`
- `test_no_token_in_stdout_stderr`
- `test_no_shell_command_with_token`

---

## R-16 — Strict canonical Base64 validation

### Confirmed issue (audit)

Python `base64.b64decode(validate=True)` can accept excessive padding, e.g.
`QUJD====`. On Python 3.12 this is already rejected (`Excess padding not
allowed`), but V6 adds explicit canonical validation regardless of Python version.

### Correction (V6 / R-16)

`canonical_base64_decode()` enforces:

- Only CR, LF, space, tab whitespace removed before decoding.
- Alphabet checked strictly; invalid characters rejected.
- Padding only at the end; correct padding count (0, 1, or 2).
- No content after padding.
- Decoded bytes re-encoded to Base64 must equal cleaned input (canonical
  round-trip).
- Empty blob allowed only with valid `content` field, correct API size = 0, and
  matching Git blob SHA for empty content.

### Tests

- Valid base64 without/with padding, LF-wrapped, CRLF-wrapped, whitespace around
- Invalid alphabet character rejected
- Excess padding rejected (`QUJD====`)
- Content after padding rejected
- Non-canonical rejected
- Empty string OK
- `fetch_blob_by_sha` rejects excess padding and content-after-padding blobs

---

## Governance invariants (preserved without exception)

`STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`;
`G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`;
`F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`;
`P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`.

No confirmatory research, no protected holdout access, no orders, no production
changes, no modification to `user_data/autonomous_stop.txt`. No owner keys,
fingerprints, signatures, trust anchors or receipts generated.
