# AC-11 C06 Sandwich — Development Correction Package

Project: HYBRID 3.0 AC-11
Component: C06 sandwich covariance (Student-t QMLE + robust sandwich SE)
Mode: EXPLORATORY_ONLY — Research Status PAUSED
Date: 2026-11-30

## Contents

| File | Role |
|------|------|
| `c06_feasible_variants_dev_corrected.py` | Corrected development implementation (isolated copy) |
| `c06_feasible_variants_frozen_original.py` | Frozen production source (reference, byte-identical, UNCHANGED) |
| `dgp_ac.py` | Frozen DGP reference (reference, UNCHANGED) |
| `ac11_sandwich_microtest.py` | Independent verification microtest (reference, UNCHANGED) |
| `test_sandwich_correction.py` | Deterministic test suite (83 checks, all pass) |
| `test_output.txt` | Captured test-suite output |
| `AC11_C06_MATHEMATICAL_DERIVATIONS.md` | Re-derivation and reassessment of all math ingredients |
| `AC11_C06_DEVELOPMENT_DIFF.md` | Full diff: frozen -> development (incl. unified diff) |
| `AC11_C06_PROVENANCE_REPORT.md` | Manifest, hash inventory, archive verification |
| `AC11_C06_SANDWICH_MANIFEST.json` | Authoritative manifest (SHA-256 + size for every file) |
| `run_tests.ps1` | PowerShell runner for the deterministic test suite |
| `compute_hashes.ps1` | SHA-256 helper for package files |
| `README.md` | This file |

## Reproduction (clean directory)

1. Extract this package to a clean directory (no `D:\ft_userdata` dependency).
2. Open a PowerShell console in the package directory.
3. Run: `.\run_tests.ps1`

The test suite is fully deterministic, uses fixed fixtures (no RNG, no seeds,
no Monte Carlo), and imports `dgp_ac.py` from the package directory
(package-relative path — no absolute `D:\ft_userdata` paths).

Expected result: ALL TESTS PASSED (83 checks, 0 failed).

## What was corrected (vs. the rejected previous package)

1. HAC meat: exact symmetric Newey-West `Gamma_l + Gamma_l'` instead of
   `2 * Gamma_l` (which used a non-symmetric `Gamma_l`).
2. Output dimensions: `beta_slope (R,)` and `se_slope (R,)`; no `(R,)` vs
   `(R,k)` mixing.
3. No silent variance clipping: `_validate_covariance` raises on materially
   negative diagonals.
4. No silent pseudoinverse fallback: `_validate_bread` raises on singular /
   ill-conditioned bread.
5. Independent HAC reference; tautological test replaced; old-formula
   regression test added.
6. All five C06 pipelines exercised end-to-end.
7. Package-relative paths; runnable from a clean extracted directory.
8. Manifest recomputed from actual bytes; package is self-contained.

## Claims (kept separate, never conflated)

- Mathematical correctness of the CONDITIONAL sandwich (fixed scale & df):
  verified by derivation + central finite differences + deterministic tests.
- Software correctness of the implementation: verified by the test suite.
- Full nuisance-parameter inferential validity: NOT established (documented
  limitation; the full nuisance Jacobian including BIC/Lasso selection is not
  derived).
- Historical evidence validity: not re-adjudicated here; frozen artifacts
  unchanged.
- AC-11 governance status: Research Status PAUSED; no governance, gate, or
  holdout changes.

## Restrictions observed (all still in force)

- Frozen production source unchanged. No Monte Carlo. No Validation A/B.
- No new seeds. No confirmatory experiments. No protected holdout access.
- No changes to governance, Experiment Gate, HoldoutGuard, or STOP controls.
- All work in an isolated development copy; no statistical simulation.

## Final status

The verdict associated with this remediation is determined by the acceptance
criteria in the remediation mandate and is recorded in
`AC11_C06_PROVENANCE_REPORT.md` and the manifest `verdict` field.
