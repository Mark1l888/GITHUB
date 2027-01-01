# FINAL AUDIT CORRECTION REPORT

HYBRID AC-11 V7 / F-F03-01 — V2 FINAL AUDIT ADDENDUM

## Scope

Bounded evidence-correction task. Three F-02 corrections applied to the
published Final Head Snapshot Verifier V2:

  F-02a Canonical URL provenance — validate the exact canonical immutable
  old-manifest URL rather than blindly trusting the URL parsed from the stale log.

  F-02b Stale-log SHA-256 claim verification — parse and verify the stale log's
  claimed manifest SHA-256 against the SHA-256 recomputed from exact bytes
  fetched from OLD_MANIFEST_URL.

  F-02c Manifest schema validation — validate old and target manifest structure
  (JSON object, files dict, total_files == len(files), package identity).

  Test accounting correction — report actual passed/skipped counts; skipped
  tests are never described as passed.

No existing V2 package or earlier artifact was modified, deleted, or
overwritten. Publication is additive-only to `Mark1l888/GITHUB` branch `main`.

## Verified starting state

- Initial `main` HEAD at task start: `56d3a79b5a4ec8604269cf577d614d0fcade6145`
  (required and confirmed; matches task specification)
- Target commit: `317e1f36eadb0143a82166757a022014b7940b3c`
- Old commit: `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`
- Canonical old manifest URL:
  `https://raw.githubusercontent.com/Mark1l888/GITHUB/7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf/F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json`
- Canonical target manifest URL:
  `https://raw.githubusercontent.com/Mark1l888/GITHUB/317e1f36eadb0143a82166757a022014b7940b3c/F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json`

## F-02a — Canonical URL provenance

### Defect (V2)

`classify_stale_log()` parsed the manifest URL from the stale log and fetched
the old manifest from that parsed URL without comparing it to a trusted
canonical constant. A stale log could direct the verifier to fetch an arbitrary
URL (different host, repository, commit, or path).

### Correction

Added `OLD_MANIFEST_URL` constant derived only from the immutable
configuration:

```
OLD_MANIFEST_URL = https://raw.githubusercontent.com/Mark1l888/GITHUB/7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf/F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json
```

Required behavior:
1. Parse the manifest URL from the stale log.
2. Compare it exactly to `OLD_MANIFEST_URL`.
3. If it differs, do not fetch the supplied URL.
4. Return `UNVERIFIED` or `FAIL` with an explicit diagnostic.
5. Fetch the old manifest only from the canonical constant.
6. Never allow the stale log itself to select a different host, repository,
   commit, or path.

## F-02b — Stale-log SHA-256 claim verification

### Defect (V2)

`classify_stale_log()` computed the old manifest's SHA-256 from fetched bytes
and reported it, but never compared it against the SHA-256 claim in the stale
log. A stale log could state a false digest and the verifier would not detect
it.

### Correction

Added parsing for `Manifest SHA-256: <64 hexadecimal characters>`.

Required:
- the SHA-256 claim exists;
- it is valid 64-character hexadecimal;
- it equals SHA-256 recomputed from exact bytes fetched from `OLD_MANIFEST_URL`.

If the log claims a different digest, return `UNVERIFIED` or `FAIL`, never
`SUPERSEDED`.

The actual old manifest SHA-256 is computed from the exact fetched bytes, not
from copied report text or GitHub blob metadata.

## F-02c — Manifest schema validation

### Defect (V2)

`parse_manifest()` extracted `total_files` and `len(files)` but never required
them to be equal, never validated that `files` is a dictionary, never checked
package identity, and never confirmed the manifest JSON is an object.

### Correction

Added `validate_manifest_structure()` which requires:
- manifest JSON is an object;
- `files` is an object/dictionary;
- `total_files` equals the actual number of payload entries;
- package identity equals the expected package directory.

A malformed or inconsistent manifest is not treated as valid merely because
`len(files)` has the expected value.

## Test accounting

### Defect (V2)

`test_results.txt` incorrectly stated:
- passed: 24
- skipped: 1
- total: 24

The `test_stdout.txt` reported `Ran 24 tests ... OK (skipped=1)`, i.e. 23
passed and 1 skipped. The sum 24 + 1 != 24 and skipped was effectively
overcounted.

### Correction

The corrected test summary enforces `passed + failed + skipped = total`.
Skipped tests are never described as passed.

### Corrected results (V2 final audit)

- passed: 30
- failed: 0
- skipped: 1
- total: 31
- passed + failed + skipped = total: 30 + 0 + 1 = 31
- skipped tests described as passed: false
- Live integration: skipped (opt-in via `HYBRID_RUN_LIVE_INTEGRATION=1`)

## Regression tests added

11 new test scenarios against the actual production functions:

| # | Scenario | Expected |
|---|----------|----------|
| 11 | Wrong URL with otherwise valid 11-file manifest -> not fetched, not SUPERSEDED | UNVERIFIED/FAIL |
| 12 | URL pointing to a different commit -> rejected | UNVERIFIED/FAIL |
| 13 | URL pointing to a different repository/path -> rejected | UNVERIFIED/FAIL |
| 14 | Missing SHA-256 claim -> rejected | UNVERIFIED/FAIL |
| 15 | Incorrect SHA-256 claim -> rejected | UNVERIFIED/FAIL |
| 16 | Correct SHA-256 claim -> accepted | SUPERSEDED (when all else valid) |
| 17 | Manifest total_files inconsistent with len(files) -> rejected | UNVERIFIED/FAIL |
| 18 | Wrong manifest package identity -> rejected | UNVERIFIED/FAIL |

Plus regression: valid old and target manifests still produce SUPERSEDED;
network failure / rate-limit tests remain fail-closed (FAIL).

## V2 final audit publication

- New directory:
  `F03_FINAL_HEAD_TREE_AND_STALE_LOG_VERIFICATION_V2_FINAL_AUDIT_2027-01-01/`
- Publication commit (initial): `68efab92d4b845f1992a9d6d5c2f48583965ecd3`
- Actual direct parent: `56d3a79b5a4ec8604269cf577d614d0fcade6145`
- Additive publication chain:
  `56d3a79b5a4ec8604269cf577d614d0fcade6145` (initial main HEAD)
  -> `68efab92d4b845f1992a9d6d5c2f48583965ecd3` (V2 final audit package)
  No force-push/reset/rebase/amend; no existing repository paths modified.
- Manifest covers exactly 8 payload files; excludes manifest and sidecar.
- Manifest generated from exact bytes committed (LF line endings).

## Post-publication verification

- Publication commit SHA: `68efab92d4b845f1992a9d6d5c2f48583965ecd3`
- Actual direct parent: `56d3a79b5a4ec8604269cf577d614d0fcade6145`
- Post-publication fetch-back: 78/78 checks passed, zero failures
  (commit metadata, direct parent, recursive tree, 8 payload file sizes/SHA-256/Git blob SHA-1,
   manifest structure and entries, sidecar format and digest — all independently verified
   by fetching back from immutable URLs pinned to `68efab92d4b845f1992a9d6d5c2f48583965ecd3`)

## Governance (unchanged)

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
- V2 final audit package directory: link recorded after publication
