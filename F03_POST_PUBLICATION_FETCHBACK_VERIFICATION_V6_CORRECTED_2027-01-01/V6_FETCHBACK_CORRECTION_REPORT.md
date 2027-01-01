# V6 Fetch-Back Correction Report

**HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — V6 Post-Publication Fetch-Back Verification Correction**

## 1. Objective

Correct the two confirmed defects (P-01, P-02) in the V6 post-publication
verification process and publish a corrected, reproducible fetch-back
verification to GitHub `Mark1l888/GITHUB`, branch `main`.

This is an additive-only correction package. No existing files are modified.

## 2. Original Verification Result (preserved, immutable)

The original fetch-back log at
`F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_2027-01-01/fetchback_log.txt`
records:

```
FETCH-BACK VERIFICATION: FAIL (3 failures)
  - In tree but missing from manifest: ['V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json', 'V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256']
  - Git SHA-1 mismatch .gitattributes: tree dfe0770424b2a19faf507a501ebfc23be8f54e7b != actual 1293fad8e6694bf8e035991b33e8eeef7c5c6a72
  - Git SHA-1 mismatch README.md: tree b4180444a5bc0c848c0ff0f170d3ff182d52a4ef != actual 667388006c19a352e5719095b8ee36a4bbafc063
```

The original log is **not altered** and remains as the superseded record.

## 3. Root Causes

### P-01 — Git tree path collision (2 false SHA mismatches)

The original verifier called `tree_lookup.get(rel_path)` before trying the
package-prefixed path. For package files whose relative names also exist in the
repository root (`.gitattributes`, `README.md`), this matched repository-root
blobs instead of package-local blobs.

| File | Root blob (wrong) | Package blob (correct) |
|------|-------------------|------------------------|
| `.gitattributes` | `dfe0770424b2a19faf507a501ebfc23be8f54e7b` | `1293fad8e6694bf8e035991b33e8eeef7c5c6a72` |
| `README.md` | `b4180444a5bc0c848c0ff0f170d3ff182d52a4ef` | `667388006c19a352e5719095b8ee36a4bbafc063` |

These are **not** line-ending normalization failures. They are distinct Git
objects.

### P-02 — Manifest/control-file exclusion (1 false missing-path failure)

The V6 manifest intentionally lists exactly 15 payload files and excludes
itself (`V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json`) and its sidecar
(`V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256`). The original verifier
compared the complete 17-file tree path set with the 15-file manifest path set
and reported two expected control files as missing from the manifest. This is a
verifier defect, not a manifest integrity defect.

## 4. Corrections Applied

### P-01 fix (path collision)

For every manifest-relative path:
1. Construct the exact package path: `full_path = f"{package_dir}/{rel_path}"`.
2. Look up only `tree_lookup[full_path]`.
3. Never prefer an unqualified repository-root path.
4. Fail if the exact package path does not exist.
5. Compare raw-file Git blob SHA-1 against the exact package-tree blob SHA.
6. Do not silently fall back to another path.

### P-02 fix (control-file exclusion)

Define:
- `control_paths = {manifest_filename, sidecar_filename}`
- `expected_tree_paths = manifest_payload_paths ∪ control_paths`

Then verify:
1. Actual package tree path set exactly equals `expected_tree_paths`.
2. Manifest payload path set equals all package blob paths except the two control files.
3. No extra files exist.
4. No payload file is absent.
5. Manifest independently fetched via immutable raw URL and verified against byte size, SHA-256, and Git blob SHA-1 from exact package tree.
6. Sidecar independently fetched via immutable raw URL and verified against byte size, SHA-256, and Git blob SHA-1 from exact package tree.
7. Sidecar content equals SHA-256 of exact manifest bytes.

The manifest and sidecar are NOT added to their own manifest. Self-exclusion is preserved.

## 5. Corrected Verification Result

Running `verify_v6_publication_corrected.py` against commit
`d15daeac2692f976568b5ef6acba88cb7c3070f7`:

```
FETCH-BACK VERIFICATION: PASS (0 failures)
  Payload files verified: 15/15
  Parent SHA: e5eb9d0958491baed80872384e1470a891ae1124
  Tree SHA: 2688091e05f7df4b01931f59d78a08c4ed25580e
  Current main HEAD: b4951ba774a2eb9a512d156fc749fcfcd631e016
  Recursive tree: truncated=false, 4384 entries
```

All 15 payload files, the manifest, and the sidecar pass independently.

| Check | Result |
|-------|--------|
| Commit SHA matches requested | PASS |
| Recursive tree truncated=false | PASS |
| Package tree entries: 17 | PASS |
| Manifest fetched via immutable raw URL | PASS |
| Sidecar fetched via immutable raw URL | PASS |
| Sidecar SHA-256 matches manifest bytes | PASS |
| Manifest vs tree (exact path) | PASS |
| Sidecar vs tree (exact path) | PASS |
| Manifest payload paths vs tree payload paths | PASS |
| Tree path set = payload + 2 controls | PASS |
| Per-file payload verification: 15/15 | PASS |
| Historical V5/V4 preservation | PASS |
| **Overall** | **PASS (0 failures)** |

## 6. Unit Tests

23 tests run, all PASS. Test file: `test_verify_v6_publication_corrected.py`

Required cases (16/16):
1. Valid V6 package, 15 payload + 2 controls: PASS
2. Package-local README differs from repository-root README: correct package blob selected
3. Package-local `.gitattributes` differs from repository-root `.gitattributes`: correct package blob selected
4. Manifest and sidecar excluded from payload manifest but independently checked: PASS
5. Missing manifest: FAIL
6. Missing sidecar: FAIL
7. Missing payload path: FAIL
8. Extra unexpected package file: FAIL
9. Manifest SHA mismatch: FAIL
10. Sidecar SHA mismatch: FAIL
11. Manifest Git blob SHA mismatch: FAIL
12. Sidecar Git blob SHA mismatch: FAIL
13. Wrong file size: FAIL
14. Wrong Git blob SHA for a payload file: FAIL
15. Malformed manifest: FAIL
16. Duplicate paths/invalid records: FAIL

Additional helper tests: sha256_bytes, git_blob_sha1, full_package_path,
validate_full_sha. Integration test: live GitHub verification against commit
`d15daeac...` — PASS.

Every negative test starts from a valid baseline and introduces one targeted
defect. Tests assert the exact failed stage/diagnostic.

## 7. Publication

- Correction directory: `F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/`
- Published to: GitHub `Mark1l888/GITHUB`, branch `main`
- Publication method: additive-only commit (no force-push, reset, rebase or amend)
- Prior files: NOT modified
- Original FAIL log: preserved and linked as superseded

## 8. Governance

Preserved unchanged:
- `STOP = ACTIVE`
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`
- `H-09 = BLOCKED BY OWNER`
- `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`
- `D9 = NOT VERIFIED`
- `P-07 PowerShell runtime = NOT_EXECUTED / NOT_VERIFIED`

No confirmatory research, protected holdout access, orders, production changes,
owner keys, signatures, trust anchors or modification of
`user_data/autonomous_stop.txt`.
