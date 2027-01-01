# FINAL HEAD SNAPSHOT VERIFICATION REPORT

HYBRID AC-11 V7 / F-F03-01 — Read-only verification of the final published
state of the V6 Fetch-Back Correction package.

## 1. Immutable target

| Field | Value |
|---|---|
| Repository | `Mark1l888/GITHUB` |
| Branch | `main` |
| Target commit | `317e1f36eadb0143a82166757a022014b7940b3c` |
| Direct parent | `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf` |
| Package directory | `F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/` |
| Commit message (first line) | `F03 V3.1.3.1 verifier remediation V6 fetch-back correction v7` |
| Committer date | `2027-01-01T11:53:58Z` |

Commit URL: https://github.com/Mark1l888/GITHUB/commit/317e1f36eadb0143a82166757a022014b7940b3c

## 2. Commit metadata verification (Stage A)

- Target commit resolved and full SHA confirmed: `317e1f36eadb0143a82166757a022014b7940b3c`
- Direct parent recorded: `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`
  - NOTE: `b4951ba774a2eb9a512d156fc749fcfcd631e016` is NOT the direct parent of
    `317e1f3`; it is the parent of the first correction commit
    `50d8ab5a27f56e19dfa429a34592dc111a115aee`. There are seven commits
    between `b4951ba` and `317e1f3`.
- Recursive Git tree fetched: `truncated = false`
- Tree SHA: `317e1f36eadb0143a82166757a022014b7940b3c` (commit SHA == tree SHA as reported by the API for this object)
- Total tree entries: 4402

## 3. Exact package tree verification (Stage B)

The package directory at `317e1f3` contains exactly 14 blob entries, no
subdirectories, no duplicates:

| # | Full package-prefixed path | Type | Git blob SHA-1 | Size (bytes) |
|---|---|---|---|---|
| 1 | `F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/.gitattributes` | blob | `17e692c37b20740e1095ced5066e417216c3382b` | 71 |
| 2 | `F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/.gitignore` | blob | `3bbe7b6f921890134bd22373cfdd89e91d5e788f` | 25 |
| 3 | `F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/README.md` | blob | `3d08745880786a4c2742db93d9df57c01b51d233` | 5747 |
| 4 | `.../V6_FETCHBACK_CORRECTION_FINDINGS.md` | blob | `ed990a6f0673038f1e61c0e7092ff983cbc088be` | 5450 |
| 5 | `.../V6_FETCHBACK_CORRECTION_REPORT.md` | blob | `57ac7b5114b55d9ad21d208c33d9db7131f9354c` | 6842 |
| 6 | `.../corrected_fetchback_log.txt` | blob | `c6e54410a3fc07c5ba07f0e138e18a41e8af25ea` | 10758 |
| 7 | `.../post_publication_fetchback_log.txt` | blob | `a0dcab28e1c49086b565972088d94d52e294ffce` | 2907 |
| 8 | `.../test_results.txt` | blob | `ecaae708cafe97a4714a7121b6bc3cc6a2077ede` | 4905 |
| 9 | `.../test_stderr.txt` | blob | `edb0eeec5d33c5ff64437b057902e7300c4e50b0` | 146 |
| 10 | `.../test_stdout.txt` | blob | `f3eac818087706da14c0b4a7822c2afc7414fe85` | 3574 |
| 11 | `.../test_verify_v6_publication_corrected.py` | blob | `3b5e4351e94af9bb2ba93f8be95412fa8ffdf60c` | 20080 |
| 12 | `.../verify_v6_publication_corrected.py` | blob | `30daf295af3b0590bdfad8c96ed6f437480a16c9` | 24263 |
| 13 | `.../V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` | blob | `e59d7a37997b82167e6c8a16776db5fe43a2c129` | 1896 |
| 14 | `.../V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` | blob | `6ae4c4c2df71b2331c594686066ebd6059a2a097` | 111 |

- Total files: 14 (12 payload + 1 manifest + 1 sidecar)
- `.gitignore` is included in the manifest payload (entry #2 above)
- No missing payload, no missing control file, no duplicate manifest path, no unexpected package file

## 4. Payload file verification (Stage C)

All 12 payload files were fetched via immutable raw URLs pinned to the exact
target SHA (`https://raw.githubusercontent.com/Mark1l888/GITHUB/317e1f3.../<path>`)
and independently verified: byte size, SHA-256, Git blob SHA-1, tree-entry
SHA/size, and manifest entry all match.

All 12/12 payload files PASSED. Verification counts:
- SHA-256 verifications: 12/12 passed
- Git blob SHA-1 verifications: 12/12 passed
- Tree-entry SHA/size verifications: 12/12 passed

## 5. Manifest and sidecar independent verification (Stage D)

### Manifest (`V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json`)

- Size: 1896 bytes
- SHA-256: `84791c3337e58e60111cd953131e2f89185020e4bd6d5307035d59851d287c9c`
- Git blob SHA-1: `e59d7a37997b82167e6c8a16776db5fe43a2c129` (matches tree entry)
- Tree entry size: 1896 (matches actual)
- `total_files`: 12
- Includes `.gitignore` in payload: YES

### Sidecar (`V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256`)

- Size: 111 bytes
- SHA-256: computed from sidecar bytes
- Git blob SHA-1: `6ae4c4c2df71b2331c594686066ebd6059a2a097` (matches tree entry)
- Tree entry size: 111 (matches actual)
- Content equals SHA-256 of exact manifest bytes: YES
  - Sidecar content: `84791c3337e58e60111cd953131e2f89185020e4bd6d5307035d59851d287c9c  V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json`

The manifest and sidecar were NOT added to their own payload manifest.

## 6. Historical preservation (Stage E)

Original V6 FAIL log at
`F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_2027-01-01/fetchback_log.txt`:

- Git blob SHA-1: `44dad615025f59350b444646c04f1671d30c4cb7` — INDEPENDENTLY CONFIRMED UNCHANGED
- Size: 7782 bytes

Recorded as a separate preservation check. The log remains immutable.

## 7. Stale log classification (Stage F)

`post_publication_fetchback_log.txt` at the target commit is classified as:

**SUPERSEDED — verifies an earlier package snapshot, not the final 317e1f3 snapshot**

Two discrepancies:

1. The log's 11-file result and old manifest metadata (manifest size 1768 bytes,
   SHA-256 `a98e3689...`) do not cover the current 12-file manifest (1896 bytes,
   SHA-256 `84791c33...`). The stale log's manifest omits `.gitignore`.
2. The log's stated parent for `7a1cbfd` is `b4951ba774a2eb9a512d156fc749fcfcd631e016`,
   which conflicts with GitHub commit metadata (actual parent of `7a1cbfd` is
   `af3917cbb4fa161cd138fa8ac9fcb0b1097fa281`).

The stale log does NOT establish a successful 12/12 verification of the target
snapshot `317e1f3`. It was not rewritten in place.

## 8. Verification summary

| Check | Result |
|---|---|
| Commit metadata (full SHA, parent, tree, truncated=false) | PASS |
| Exact package tree (14 files) | PASS |
| `.gitignore` in manifest payload | PASS |
| 12 payload files: size, SHA-256, Git blob SHA-1, tree entry | 12/12 PASS |
| Manifest: size, SHA-256, Git blob SHA-1, tree entry | PASS |
| Sidecar: size, SHA-256, Git blob SHA-1, tree entry, == manifest SHA-256 | PASS |
| Historical V6 FAIL log preserved (blob SHA-1) | PASS |
| Stale log classified as SUPERSEDED | PASS |
| **Total failures** | **0** |

## 9. Limitations

- This is an additive-only evidence correction task. It does not claim formal
  F-F03-01 closure or D9 verification.
- No confirmatory research, Protected Holdout access, Monte Carlo, or
  Gate/Registry workflows were performed.
- `user_data/autonomous_stop.txt` was not modified.
