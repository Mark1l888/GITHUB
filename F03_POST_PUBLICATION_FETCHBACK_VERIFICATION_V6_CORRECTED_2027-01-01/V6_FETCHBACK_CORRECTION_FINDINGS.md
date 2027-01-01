# V6 Fetch-Back Correction Findings

**HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — V6 Post-Publication Fetch-Back Verification Correction**

## Summary of Findings

| ID | Finding | Severity | Status |
|----|---------|----------|--------|
| P-01 | Git tree path collision: unqualified root path preferred over package-prefixed path | High | CORRECTED |
| P-02 | Manifest/control-file exclusion not handled by verifier | High | CORRECTED |

## P-01 — Git tree path collision

### Description

In `verify_v6_publication.py`, the per-file logic called
`tree_lookup.get(rel_path)` before trying the package-prefixed path. This is
incorrect for package files whose relative names also exist in the repository
root.

### Evidence

The repository root contains `.gitattributes` and `README.md`. The V6 package
contains its own `.gitattributes` and `README.md` with different Git blob IDs:

| File | Repository-root blob | V6 package blob |
|------|---------------------|-----------------|
| `.gitattributes` | `dfe0770424b2a19faf507a501ebfc23be8f54e7b` | `1293fad8e6694bf8e035991b33e8eeef7c5c6a72` |
| `README.md` | `b4180444a5bc0c848c0ff0f170d3ff182d52a4ef` | `667388006c19a352e5719095b8ee36a4bbafc063` |

The original fetch-back log incorrectly compared the V6 raw-file hash against
the repository-root blobs, producing two false Git SHA-1 mismatches.

These are **not** line-ending normalization failures. They are distinct Git
objects.

### Original failure output

```
  FAIL: Git SHA-1 mismatch .gitattributes: tree dfe0770424b2a19faf507a501ebfc23be8f54e7b != actual 1293fad8e6694bf8e035991b33e8eeef7c5c6a72
  FAIL: Git SHA-1 mismatch README.md: tree b4180444a5bc0c848c0ff0f170d3ff182d52a4ef != actual 667388006c19a352e5719095b8ee36a4bbafc063
```

### Correction

In `verify_v6_publication_corrected.py`:
- `full_path = f"{package_dir}/{rel_path}"` is constructed for every manifest-relative path.
- Only `tree_lookup[full_path]` is consulted; no fallback to `tree_lookup[rel_path]`.
- If the exact package path is not in the tree, the check fails.

### Regression tests

- `test_02_package_local_readme_selected_over_root`: verifies package-local README blob is selected over root blob.
- `test_03_package_local_gitattributes_selected_over_root`: verifies package-local `.gitattributes` blob is selected over root blob.

## P-02 — Manifest/control-file exclusion

### Description

The V6 package tree has 17 files: 15 payload files + 1 manifest + 1 sidecar.
The V6 manifest intentionally lists exactly 15 payload files and excludes
itself and its sidecar. The original verifier compared the complete 17-file
tree path set with the 15-file manifest path set and reported two expected
control files as missing from the manifest.

This is a verifier defect, not a manifest integrity defect.

### Evidence

V6 package tree entries (17):
```
F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01/.gitattributes
F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01/README.md
F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01/V3_1_3_1_EXPECTED_INVENTORY_C17.json
F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01/V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json
F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01/V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json   <-- control (excluded from manifest)
F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01/V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256  <-- control (excluded from manifest)
F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01/V6_FINDINGS.md
... (11 more payload files)
```

Manifest lists 15 payload files only. Original verifier reported:
```
  FAIL: In tree but missing from manifest: ['V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json', 'V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256']
```

### Correction

In `verify_v6_publication_corrected.py`:
- `control_paths = {manifest_filename, sidecar_filename}`
- `expected_tree_rel = manifest_paths | control_paths`
- Tree path set is compared against `expected_tree_rel` (17 entries).
- Manifest payload path set is compared against tree paths minus control files (15 entries).
- Manifest and sidecar are independently fetched via immutable raw URLs and verified against size, SHA-256, and Git blob SHA-1.
- Sidecar content equals SHA-256 of manifest bytes.
- Manifest and sidecar are NOT added to their own manifest. Self-exclusion preserved.

### Regression tests

- `test_04_manifest_and_sidecar_excluded_but_checked`: verifies control files are excluded from payload manifest but independently checked.
- `test_05_missing_manifest_fails`: verifies missing manifest causes FAIL.
- `test_06_missing_sidecar_fails`: verifies missing sidecar causes FAIL.

## Corrected Result

| Item | Original | Corrected |
|------|----------|-----------|
| Result | FAIL (3 failures) | PASS (0 failures) |
| .gitattributes check | FALSE MISMATCH (root blob) | PASS (package blob) |
| README.md check | FALSE MISMATCH (root blob) | PASS (package blob) |
| Manifest/sidecar missing from manifest | FALSE MISSING | PASS (controls excluded) |
| Payload files verified | 13/15 | 15/15 |

## Preservation

- Original fetch-back log: **not modified**, preserved as superseded record.
- V6 package: **not modified**.
- V6 manifest: **not modified**.
- V6 sidecar: **not modified**.
- V5/V4 historical artifacts: verified preserved in the target commit tree.
