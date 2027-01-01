# V6 Remediation Report — HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Verifier Remediation V6

Package: `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01`
Date: 2027-01-01
Based on: V5 remediation package
`F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31`

Remote main at task start: `4f329d4f07e28eead71a137251b25e084803cf9b`
V5 package HEAD: `4f329d4f07e28eead71a137251b25e084803cf9b` (final after fix-up)
V5 package initial commit: `8cc78cdea9100858da03acdf2e90665428d24a8b`

---

## Scope

V6 is a targeted remediation of defects identified by the independent final audit
of V5: F-01, F-02, F-03, F-04, F-05, F-06/F-07, F-09, and R-16. V6 builds on
V5 (R-16, R-17, R-18) and V4 (R-09 through R-15).

No V5 or earlier file was modified, deleted, renamed, replaced, rebuilt, or
repackaged. No Git history was rewritten. All prior artifacts remain unchanged.

---

## Defect-by-defect remediation

### F-01 — Raw-file mismatch crash

**Root cause:** `verify_raw_file()` returned `r.failures` as a list of strings;
caller unpacked each as `(path, msg)`, causing `ValueError` on mismatch.

**Fix:** `RawFileResult.failures` is now `list[dict{"path", "msg"}]`. Caller
accesses `entry["path"]` / `entry["msg"]` explicitly. No crash. Each error
carries file identity + reason. Single file error does not block others.

**Files changed:** `fetchback_verify_immutable_commit_v6.py`
(`verify_raw_file`, `RawFileResult`, per-file fetch-back loop in `run_verification`)

**Tests:** `TestF01RawFileMismatch` (6 tests)

**Status:** VERIFIED

### F-02 — ZIP payload verification uses INTERNAL manifests

**Root cause:** V5 fetched manifests via external raw URLs instead of extracting
them from ZIP bytes. External copies could replace internal manifests. Absent
manifests skipped verification.

**Fix:** Mandatory sequence: download ZIP → verify size/SHA-256 → open ZIP bytes
→ extract both manifests from ZIP → verify exactly one of each → validate
structure → per-entry verification against internal manifests → external copies
checked for byte-equality only (never replace internal). `--no-enforce-zip-count`
disables only fixed counts, never mandatory checks.

**Files changed:** `fetchback_verify_immutable_commit_v6.py`
(`verify_zip_payload`, `_validate_sha256_manifest_structure`,
`_validate_zip_manifest_structure`, ZIP section in `run_verification`)

**Tests:** `TestF02InternalManifests` (12 tests)

**Status:** VERIFIED

### F-03 — E2E logs regenerated with final V6

**Root cause:** V5 logs (`e2e_a_v5.log`, `e2e_b_v5.log`) did not match the final
V5 verifier (header said "V4", `manifest_sidecar` wrong).

**Fix:** E2E-A and E2E-B re-run with final V6 code. Logs captured directly from
stdout/stderr, not hand-edited. Each log contains `V6`. Full target SHA, parent
SHA, stage flags, timestamps preserved.

**Files:** `e2e_a_v6.log`, `e2e_b_v6.log`

**Status:** VERIFIED (E2E-A: VERIFIED, exit 0; E2E-B: VERIFIED, exit 0)

### F-04 — Negative tests strengthened

**Root cause:** Negative tests used `allow_partial=True` for mandatory
protections, allowing false passes. 5 of 8 mutation testing mutants survived.

**Fix:** Removed `allow_partial=True` from mandatory-protection tests. Each
negative test checks specific stage failure + diagnostic. Baseline fixture +
one changed element. All 8 mutants KILLED.

**Files changed:** `test_fetchback_immutable_commit_v6.py`

**Tests:** `TestF04NegativeTests` + `TestMutationCoverage` (mutation testing)

**Mutation results:** M1–M8 all KILLED

**Status:** VERIFIED (85 tests passed)

### F-05 — R-18 evidence statements corrected

**Root cause:** V5 claims about rate-limit state unsupported by preserved raw
evidence.

**Fix:** V6 documentation states Base64 decode failure was the observed error;
does not claim rate-limit exhaustion or non-exhaustion; does not interpret
numbers 7 and 11 as verified remaining counts; distinguishes application strings
from HTTP headers; no `probe-verified` without raw results.

**Files:** `V6_FINDINGS.md` (R-18 section)

**Status:** DOCUMENTARY CORRECTION COMPLETE / HISTORICAL STATE INDETERMINATE

### F-06/F-07 — Publication verification + commit references

**Root cause:** V5 referenced non-existent `verify_v5_publication.py`; stale
references called `8cc78cd` the final V5 version.

**Fix:** Created `verify_v6_publication.py` (read-only publication integrity
check). Clear distinction: `8cc78cd` = initial V5 package commit;
`4f329d4` = final V5 HEAD after fix-up. V6 report references final V5 SHA
`4f329d4f07e28eead71a137251b25e084803cf9b`. E2E-A/B described as D1/D2 checks.

**Files:** `verify_v6_publication.py`, `V6_REMEDIATION_REPORT.md`, `V6_FINDINGS.md`

**Status:** VERIFIED (script created, ready for post-publication run)

### F-09 — Security hardening

**Root cause:** Authorization header added for all URLs including
`raw.githubusercontent.com`.

**Fix:** `_request_headers(url)` adds Bearer token only for `api.github.com`.
Raw host never receives Authorization. No shell command building with token.
No token leakage. Fallback when `gh` unavailable.

**Files changed:** `fetchback_verify_immutable_commit_v6.py`
(`_request_headers`, `_is_github_api_url`)

**Tests:** `TestF09SecurityHardening` (4 tests)

**Status:** VERIFIED

### R-16 — Strict canonical Base64 validation

**Root cause:** `base64.b64decode(validate=True)` may accept excessive padding.

**Fix:** `canonical_base64_decode()` enforces strict canonical rules: permitted
whitespace only, strict alphabet, padding only at end with correct count, no
content after padding, canonical round-trip (re-encode == cleaned input).

**Files changed:** `fetchback_verify_immutable_commit_v6.py`
(`canonical_base64_decode`, `fetch_blob_by_sha` uses it)

**Tests:** `TestR16CanonicalBase64`, `TestFetchBlobBase64` (R-16 cases)

**Status:** VERIFIED

---

## Test results (V6)

- pytest test count: 85 total; passed: 85; failed: 0; skipped: 0; exit code: 0.
- JUnit XML: `test_results_v6.xml` (tests="85" errors="0" failures="0" skipped="0").
- Test stdout: `test_stdout_v6.txt`; test stderr: `test_stderr_v6.txt` (empty).
- Python: 3.12.10; pytest: 9.2.0.
- Warnings: 1 (PytestRemovedIn10Warning about CallSpec2 alias — benign).

Classification:
- Production verifier behavior tests: ~38 (verify_zip_payload, fetch_blob_by_sha,
  canonical_base64_decode, verify_raw_file)
- Mocked integration tests: ~25 (run_verification with mocked urlopen)
- Fixture/metadata sanity tests: ~12 (SHA validation, raw URL construction)
- Mutation coverage tests: 8 (M1–M8 documented)
- Live E2E: 2 (E2E-A + E2E-B, not counted in the 85 pytest cases)

---

## Live E2E

### E2E-A — D1 original clean package

- Target: `c17c0fad150a9ed92574c54d2352c93783bbf9c2`
- Expected parent: `ffca312510ec05ad0c9dba1b1fd2c219d54e037a` (confirmed)
- Package: `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`
- Inventory: `V3_1_3_1_EXPECTED_INVENTORY_C17.json` (444 files, 28 trees)
- Log: `e2e_a_v6.log`
- Result: **VERIFIED**, exit code 0
  - target_commit: True, parent: True, main_ancestry: True,
    recursive_tree: True, blob_inventory: True, tree_inventory: True,
    raw_files: True, git_blob_sha1: True, zip_checks: True,
    manifest_sidecar: NOT APPLICABLE
  - 444 blobs verified, 28 trees verified, 444 raw files verified,
    ZIP 437 entries (435 payload + 2 manifests), internal manifests from ZIP bytes
  - 0 failures

### E2E-B — D2 V2 corrective package

- Target: `3c1eda5717ea10deeb07b60baac09635eab08327`
- Expected parent: `e3ebb2fd58b2cee7b72afee62697a1fdc30cde47` (confirmed)
- Package: `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31`
- Inventory: `V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json` (8 files)
- Log: `e2e_b_v6.log`
- Result: **VERIFIED**, exit code 0
  - target_commit: True, parent: True, main_ancestry: True,
    recursive_tree: True, blob_inventory: True, tree_inventory: True,
    raw_files: True, git_blob_sha1: True, zip_checks: NOT APPLICABLE,
    manifest_sidecar: True
  - 8 files verified, JSON manifest/sidecar pair verified
  - 0 failures

E2E scoping note: E2E-A targets `c17c0fad...` (D1 original clean package) and
E2E-B targets `3c1eda57...` (D2 corrective package). Neither live E2E run
targets or validates the V6 package commit itself. Publication integrity of the
V6 package is established separately via `verify_v6_publication.py` and
post-publication fetch-back.

---

## Governance invariants (preserved without exception)

`STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`;
`G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`;
`F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`;
`P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`.

No confirmatory research, no protected holdout access, no orders, no production
changes, no modification to `user_data/autonomous_stop.txt`. No owner keys,
fingerprints, signatures, trust anchors or receipts generated.

---

## Acceptance criteria status

1. F-01 raw-file mismatch crash fixed — VERIFIED (tests + code review)
2. F-02 internal ZIP manifests verified — VERIFIED (tests + code review)
3. F-03 E2E logs regenerated with V6 — VERIFIED (e2e_a_v6.log, e2e_b_v6.log)
4. F-04 negative tests strengthened, all 8 mutants KILLED — VERIFIED (85 tests)
5. F-05 R-18 evidence statements corrected — VERIFIED (documentary)
6. F-06/F-07 verify_v6_publication.py created, commit refs corrected — VERIFIED
7. F-09 security hardening (Authorization only for api.github.com) — VERIFIED
8. R-16 strict canonical Base64 validation — VERIFIED (tests)
9. E2E-A VERIFIED (exit 0) — VERIFIED (live e2e_a_v6.log)
10. E2E-B VERIFIED (exit 0) — VERIFIED (live e2e_b_v6.log)
11. V5 and all earlier artifacts untouched — VERIFIED (additive-only package)

F-F03-01 V6 technical remediation: COMPLETE. E2E-A and E2E-B are VERIFIED.

Governance note: D9 = NOT VERIFIED pending separate independent D9 audit.
F-M02 = OWNER DECISION REQUIRED pending owner approval. No formal written
criterion for final closure of F-F03-01 is claimed by this remediation.
