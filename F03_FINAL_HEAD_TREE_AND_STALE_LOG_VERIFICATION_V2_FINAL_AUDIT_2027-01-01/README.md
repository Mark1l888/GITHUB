# F03_FINAL_HEAD_TREE_AND_STALE_LOG_VERIFICATION_V2_FINAL_AUDIT_2027-01-01

Additive-only evidence addendum for HYBRID AC-11 V7 / F-F03-01 — V2 Final Audit Addendum.

## Purpose

Publishes a narrowly scoped final correction of the published Final Head Snapshot
Verifier V2 (`verify_final_head_snapshot_v2.py`). Three corrections:

  F-02a Canonical URL provenance — the manifest URL parsed from the stale log is
  compared exactly against a fixed `OLD_MANIFEST_URL` constant derived only from
  the immutable configuration. If it differs, the supplied URL is never fetched
  and the classification is `UNVERIFIED` / `FAIL` with an explicit diagnostic.

  F-02b Stale-log SHA-256 claim verification — the stale log's
  "Manifest SHA-256: <64 hex>" claim is parsed, validated as 64-character
  hexadecimal, and compared against the SHA-256 recomputed from the exact bytes
  fetched from `OLD_MANIFEST_URL`. Missing, malformed, or mismatched claims
  yield `UNVERIFIED` or `FAIL` — never `SUPERSEDED`.

  F-02c Manifest schema validation — old and target manifests are validated to
  establish that the JSON is an object, `files` is an object/dictionary,
  `total_files` equals the actual number of payload entries, package identity
  equals the expected package directory, and `.gitignore` presence/absence is
  determined from the parsed files object.

  Test accounting correction — the test summary reports the actual number of
  passed and skipped tests; skipped tests are never described as passed.

No existing repository path is modified, deleted, or overwritten; publication
is additive-only.

## Immutable target

- Repository: `Mark1l888/GITHUB`
- Branch: `main`
- Required initial `main` HEAD: `56d3a79b5a4ec8604269cf577d614d0fcade6145`
- Target commit: `317e1f36eadb0143a82166757a022014b7940b3c`
- Old commit: `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`
- Canonical old manifest URL:
  `https://raw.githubusercontent.com/Mark1l888/GITHUB/7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf/F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json`
- Canonical target manifest URL:
  `https://raw.githubusercontent.com/Mark1l888/GITHUB/317e1f36eadb0143a82166757a022014b7940b3c/F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json`
- Stale log path:
  `F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/post_publication_fetchback_log.txt`
  (immutable, at commit `317e1f3`)

## Corrections (V2 -> V2 final audit)

### F-02a — Canonical URL provenance (new)

The verifier adds a fixed `OLD_MANIFEST_URL` constant derived only from the
immutable configuration (repo + old commit + package directory + manifest name).
The manifest URL parsed from the stale log is compared exactly against this
constant. If it differs, the supplied URL is never fetched and the
classification is `UNVERIFIED` / `FAIL`. The old manifest is fetched only from
the canonical constant; the stale log is never allowed to select a different
host, repository, commit, or path.

### F-02b — Stale-log SHA-256 claim verification (new)

The verifier parses `Manifest SHA-256: <64 hexadecimal characters>` from the
stale log, requires the claim to exist and be valid 64-character hexadecimal,
and requires it to equal the SHA-256 recomputed from the exact bytes fetched
from `OLD_MANIFEST_URL`. If the log claims a different digest, the
classification is `UNVERIFIED` or `FAIL` — never `SUPERSEDED`.

The actual old manifest SHA-256 is computed from the exact fetched bytes, not
from copied report text or GitHub blob metadata.

### F-02c — Manifest schema validation (new)

Old and target manifest structures are validated sufficiently to establish:
- manifest JSON is an object;
- `files` is an object/dictionary;
- `total_files` equals the actual number of payload entries;
- package identity equals the expected package directory;
- `.gitignore` presence/absence is determined from the parsed files object.

A malformed or inconsistent manifest is not treated as valid merely because
`len(files)` has the expected value.

### Test accounting (corrected)

The V2 `test_stdout.txt` reported `Ran 24 tests ... OK (skipped=1)`, i.e. 23
passed and 1 skipped. The existing `test_results.txt` incorrectly stated
passed: 24, skipped: 1, total: 24. The corrected test summary enforces
`passed + failed + skipped = total` and never describes skipped tests as
passed.

## Contents

| File | Role |
|------|------|
| `README.md` | This file |
| `FINAL_AUDIT_CORRECTION_REPORT.md` | Final-audit correction report: defects, required vs actual, verification evidence |
| `FINAL_AUDIT_FINDINGS.md` | Findings, classifications, limitations |
| `verify_final_head_snapshot_v2_final.py` | Corrected read-only verifier (F-01 + F-02a + F-02b + F-02c) |
| `test_verify_final_head_snapshot_v2_final.py` | Targeted regression test suite (mocked HTTP) |
| `test_stdout.txt` | Captured test stdout |
| `test_stderr.txt` | Captured test stderr |
| `test_results.txt` | Test-suite results (passed/failed/skipped/total) |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` | Manifest of the 8 payload files |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` | Sidecar: SHA-256 of the manifest bytes |

## Governance (unchanged)

This is a bounded evidence-correction task. It does not constitute confirmatory
research, does not access Protected Holdout data, does not run Monte Carlo or
Gate/Registry workflows, and does not place any orders. All governance flags
remain unchanged:

- `STOP = ACTIVE` (`user_data/autonomous_stop.txt` untouched)
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`
- `owner_approval = false`
- `G-02 = BLOCKED BY OWNER`
- `H-09 = BLOCKED BY OWNER`
- `F-M02 = OWNER DECISION REQUIRED`
- `D9 = NOT VERIFIED`
- `P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`

No confirmatory research, no Protected Holdout access, no Monte Carlo, no
Gate/Registry workflows, no orders. Formal F-F03-01 closure / D9 verification
is NOT claimed.

## GitHub links

- Target commit: https://github.com/Mark1l888/GITHUB/commit/317e1f36eadb0143a82166757a022014b7940b3c
- Old commit: https://github.com/Mark1l888/GITHUB/commit/7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf
- Publication commit (V2 final audit package): recorded in `FINAL_AUDIT_CORRECTION_REPORT.md`
