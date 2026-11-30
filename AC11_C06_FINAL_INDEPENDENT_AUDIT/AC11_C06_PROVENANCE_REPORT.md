# AC-11 C06 — Provenance and Manifest Report

Project: HYBRID 3.0 AC-11
Component: C06 sandwich covariance
Mode: EXPLORATORY_ONLY — Research Status PAUSED
Date: 2026-11-30

## 1. Purpose

This report establishes the provenance of the corrected AC-11 C06 package:
a precise file inventory, SHA-256 hashes and byte sizes computed from actual
bytes (no guessed hashes), the authoritative archive, and the verification that
the archive retrieved from the delivery location matches the locally generated
archive.

## 2. Authoritative artifacts

- Authoritative archive: `AC11_C06_SANDWICH_CORRECTION_PACKAGE.zip`
- Authoritative manifest: `AC11_C06_SANDWICH_MANIFEST.json`

One archive and one manifest are published. All previous/duplicate archives,
stale manifests, bytecode caches and redundant helper scripts are excluded from
the package.

## 3. File inventory (every package file accounted for)

The manifest `files` array lists every content file in the package with its
SHA-256 and size. The manifest itself is accounted for separately via the
`manifest_file` field (it is not self-inventoried, to avoid a circular
self-referential hash). The archive package hash (`package_sha256`) is the
SHA-256 of the zip archive; the manifest hash (`manifest_sha256`) is the
SHA-256 of the **manifest body** — the manifest object with the
`package_sha256` and `manifest_sha256` metadata fields omitted, serialized with
`json.dumps(body, indent=2) + "\n"` (UTF-8). It is NOT the hash of the
standalone manifest file (which additionally carries the two metadata fields).

Manifest entries (see `AC11_C06_SANDWICH_MANIFEST.json`, 23 content files):

| # | File | Role |
|---|------|------|
| 1 | `c06_feasible_variants_dev_corrected.py` | corrected development implementation (changed) |
| 2 | `c06_feasible_variants_frozen_original.py` | frozen production source (unchanged, frozen reference) |
| 3 | `dgp_ac.py` | frozen DGP reference (unchanged, frozen reference) |
| 4 | `ac11_sandwich_microtest.py` | independent verification microtest (unchanged, frozen reference) |
| 5 | `test_sandwich_correction.py` | deterministic test suite |
| 6 | `test_output.txt` | captured test-suite output (clean-directory run) |
| 7 | `AC11_C06_MATHEMATICAL_DERIVATIONS.md` | mathematical re-derivation |
| 8 | `AC11_C06_DEVELOPMENT_DIFF.md` | full frozen -> development diff (incl. unified diff) |
| 9 | `README.md` | package overview and reproduction |
| 10 | `AC11_C06_PROVENANCE_REPORT.md` | this report |
| 11 | `AC11_C06_NUISANCE_PARAMETER_ANALYSIS.md` | nuisance-parameter estimation procedure analysis |
| 12 | `AC11_C06_SCALE_ESTIMATOR_AUDIT.md` | scale estimator audit (intercept + cross-replication defects) |
| 13 | `AC11_C06_HISTORICAL_EVIDENCE_IMPACT_FINAL.md` | historical evidence impact register |
| 14 | `AC11_C06_TEST_INDEPENDENCE_AUDIT.md` | test quality / independence audit |
| 15 | `AC11_C06_FROZEN_HASH_VERIFICATION.md` | frozen-source hash verification report |
| 16 | `run_tests.ps1` | test runner |
| 17 | `compute_hashes.ps1` | SHA-256 helper |
| 18 | `verify_published_files.ps1` | published-file verification helper |
| 19 | `compute_manifest_body_hash.py` | manifest-body hash helper |
| 20 | `_build_manifest.py` | manifest + archive build helper |
| 21 | `_publish.ps1` | GitHub publish helper |
| 22 | `_sync.ps1` | GitHub sync helper |
| 23 | `_final_extract_github.py` | GitHub directory extract helper |

Every manifest entry corresponds to an actual file shipped in the archive; no
required package file is missing; ZIP entries exactly match the manifest file
list plus the internal manifest body.

## 4. Hash and size verification

Every SHA-256 and file size in the manifest was computed from the actual bytes
of the corresponding file (see `compute_hashes.ps1`). No hash was guessed or
copied from a prior (defective) manifest.

Specific defects from the previous manifest that are corrected here:
- `ac11_sandwich_microtest.py` (14,537 B) and `ac11_microtest_out.txt`
  previously declared IDENTICAL SHA-256 despite different sizes. The output
  file is not part of the corrected package; each remaining file has its own
  independently computed hash.
- The PHASE20 historical reference previously carried a fabricated patterned
  SHA-256 (`3A4B5C6D...`). No such placeholder appears here; all hashes are
  real.
- The manifest package hash previously differed from the archive SHA-256. Here
  `package_sha256` is computed from the published archive bytes and
  `manifest_sha256` is computed from the **manifest body** (the manifest object
  with `package_sha256` and `manifest_sha256` omitted), NOT from the standalone
  manifest file bytes. Both are recomputed from actual bytes at archive build
  time (see `_build_manifest.py` and `compute_manifest_body_hash.py`).
- Two manifest paths previously referred to external project files
  (`research_staging\...`). The corrected package is self-contained: every
  dependency (`dgp_ac.py`) is shipped inside the package.
- The manifest is accounted for (via `manifest_file`) rather than omitted from
  its own inventory.

## 5. Archive verification

After the archive is built, its SHA-256 is recomputed from the archive bytes
and compared to `package_sha256` in the manifest. The archive is also retrieved
from the publication location and its hash compared to the locally generated
archive hash. Both must match.

## 6. Frozen artifacts (integrity scope)

### 6.1 Packaged frozen references — verified against the package manifest (3 of 3)

These files ship inside the package and are byte-identical to the originals.
Their SHA-256 hashes are recorded in `AC11_C06_SANDWICH_MANIFEST.json` and
verified against the packaged bytes (detail in
`AC11_C06_FROZEN_HASH_VERIFICATION.md` §1):

| Artifact | Path (in package) | SHA-256 (prefix) | Size (bytes) | Status |
|----------|-------------------|------------------|--------------|--------|
| Frozen production source | `c06_feasible_variants_frozen_original.py` | `2E005219...` | 41626 | VERIFIED (matches manifest) |
| Frozen DGP reference | `dgp_ac.py` | `13A66086...` | 15710 | VERIFIED (matches manifest) |
| Independent verification microtest | `ac11_sandwich_microtest.py` | `5CAC8949...` | 14537 | VERIFIED (matches manifest) |

### 6.2 External frozen artifacts — baseline-dependent verification (23 external)

External governance, preregistration, historical, and STOP artifacts live
outside the package. Per `AC11_C06_FROZEN_HASH_VERIFICATION.md` §2:

- **VERIFIED MATCH (4 of 23):** items 1, 2, 15, 16 — an independently recorded
  full baseline hash exists and equals the computed hash.
- **NOT_INDEPENDENTLY_VERIFIED (19 of 23):** items 3, 4–14, 17–23 — the
  recorded baseline is a placeholder (patterned truncated hash) or missing, so
  no baseline comparison is possible. The computed hash is shown for
  transparency only and is **not** claimed as verified evidence. No claim of
  unchanged status is made for them, and a missing baseline is **not**
  interpreted as proof of modification.

The packaged frozen references are separate from these external artifacts and
retain their verified hashes.

### 6.3 Distinction observed

"No modification was performed during this correction" (development work was
done in an isolated copy; no writes to any frozen artifact path) is distinct
from "integrity independently verified" (requires a matching independently
recorded baseline). Independent verification holds for the 3 packaged frozen
references and the 4 external artifacts with full baselines; it does not hold
for the 19 external artifacts without valid baselines.

No frozen production source, preregistration, governance artifact, Experiment
Gate, HoldoutGuard, or STOP control was modified.

## 7. Governance

- Research Status: PAUSED (unchanged).
- No Monte Carlo executed. No Validation A/B executed. No seeds generated.
- No confirmatory experiments. No protected holdout access.
- No production or production-config changes.

## 8. Final verdict

`DEVELOPMENT_CORRECTION_VERIFIED`

All acceptance criteria are met:
- HAC formula correct and independently verified (Gamma_l + Gamma_l', symmetric by construction).
- HAC full matrix symmetric by mathematical construction.
- HAC covariance independently verified (every element matches the first-principles reference).
- White covariance remains correct (matches independent reference).
- All output dimensions coherent (beta (R,), se (R,)).
- All five complete development pipelines pass deterministic integration tests.
- No silent variance clipping remains (fail-closed validation).
- Singular/ill-conditioned Bread handled explicitly (raises; no silent pinv).
- Reference tests are independent (never call the development HAC helper).
- No tautological assertions remain.
- Old defects caught by regression tests (old 2*Gamma_l V is non-symmetric).
- Scale and nuisance limitations accurately documented (conditional sandwich; full nuisance Jacobian not established).
- Clean-directory reproduction succeeds (archive extracted to a fresh directory, all 214 checks pass).
- Manifest covers the entire package; every hash and file size matches computed bytes.
- Packaged frozen references unchanged and hash-verified against the manifest (3 of 3). External artifacts: 4 of 23 VERIFIED MATCH with independently recorded baselines; 19 of 23 NOT_INDEPENDENTLY_VERIFIED (placeholder/missing baseline — no integrity claim made). No frozen production source, preregistration, governance, Experiment Gate, HoldoutGuard, or STOP control was modified during this correction.
- No prohibited experiment or governance action occurred.

Recorded in the manifest `verdict` field.
