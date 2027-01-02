# HYBRID AC-11 — Remediation Changelog (AC11_REMEDIATION_CHANGELOG.md)

**Program:** AC-11 Comprehensive Remediation and Reconciliation
**Date:** 2027-01-02
**Repository:** https://github.com/Mark1l888/GITHUB
**Base commit:** `20fa8437` (parent `c37545c3` = reviewed F-01 HEAD)
**Branch:** non-canonical candidate `AC11_CANDIDATE_REMEDIATION_20270102/`
**Canonical trees modified:** NONE (`02_SOURCE_CODE/` and the RC2 canonical tree are
intentionally unmodified pending the AUD-11 owner decision).

All changes below are confined to the non-canonical candidate directory
`AC11_CANDIDATE_REMEDIATION_20270102/`. They are proposed remediation; adoption
into a canonical tree requires the AUD-11 owner decision.

---

## Change C-1 — AUD-08: non-finite standard-error handling (stats_ac.py)

**File:** `source/stats_ac.py` (candidate copy of root-tree `stats_ac.py`,
baseline commit c37545c3; identical to RC2 canonical blob cdcf5795)

**What was wrong:** The three t-statistic validity masks used
`~np.isnan(se) & (se > 0)`, which accepts `se = +Inf`. With `beta` finite,
`t = beta / +Inf = 0.0`, `p = 1.0`, and the replication was silently counted as
a valid non-rejection. `_safe_se_from_var` had no `np.isfinite`/`np.isinf`
guard, so `+Inf` variance (e.g. vcov overflow) passed through to `+Inf SE`.
`rejection_mask_from_t` used `~np.isnan(col)`, so `+/-Inf t` was counted as a
valid rejection.

**What changed:**
1. `_safe_se_from_var`: `+Inf` / `-Inf` variance input now returns `NaN SE`
   (new `elif np.isinf(v)` branch), so infinite variance cannot yield an
   infinite SE.
2. `newey_west_regression` mask (~line 194): `np.isfinite(se) & (se > 0)`.
3. `hc_robust_regression` mask (~line 1258): `np.isfinite(se) & (se > 0)`.
4. `hac_prewhiten_regression` mask (~line 1356): `np.isfinite(se_recolored) &
   (se_recolored > 0)`; `t_stat_recolored` is now `NaN` where the SE is
   invalid (previously `t = beta / +Inf = 0.0`).
5. `rejection_mask_from_t` (~line 409): `np.isfinite(col) & (np.abs(col) > crit)`.

**Why valid:** `np.isfinite(se) & (se > 0)` preserves all existing semantics
(NaN, -Inf, zero, negative SE all excluded as before) and adds the one missing
case: `+Inf SE` is excluded. No invalid SE can become t=0/p=1. Non-finite t /
p are excluded rather than silently counted.

**Tests:** `tests/test_aud08_non_finite_se.py` (12 cases): finite/+/-Inf/NaN
variance in `_safe_se_from_var`; zero/negative SE semantics preserved;
rejection mask excludes +/-Inf/NaN t (including 2-D coef_index); `hac_confidence_intervals`
rejects +/-Inf/NaN/zero/negative SE.

---

## Change C-2 — AUD-09: infinite CI bounds and downstream consumers (stats_ac.py)

**File:** `source/stats_ac.py`

**What was wrong:** `hac_confidence_intervals` used
`valid = (~np.isnan(se)) & (se > 0)`, so `se = +Inf` produced `valid = True`
with `lo = -Inf`, `hi = +Inf` bounds marked valid. Downstream consumers that
honored `valid` could serialize or count infinite bounds as covering.

**What changed:** `hac_confidence_intervals` valid mask (~line 1389):
`np.isfinite(se) & (se > 0)`. `+Inf` / `-Inf` / `NaN` / zero / negative SE now
`valid = False`, leaving `lo`/`hi` as `NaN` (no infinite bounds marked valid).
The coverage consumer `_coverage_from_ci` (in `stats_ac_ci.py`) already
independently re-validates finite bounds via `_validate_ci_bounds`, so invalid
bounds are counted as invalid with denominator = total.

**Why valid:** Invalid bounds are never treated as valid; the invalid result is
counted (invalid_fraction) with the total denominator preserved; no silent
denominator change; serial/parallel paths both route through `_coverage_from_ci`.

**Tests:** `tests/test_aud09_infinite_bounds.py` (9 cases): `_validate_ci_bounds`
rejects +/-Inf/NaN bounds and lo>hi; `_coverage_from_ci` re-validates caller
masks (infinite bounds marked invalid even when caller says valid);
denominator = total (coverage not inflated); empty arrays; all-invalid case.

---

## Change C-3 — AUD-10: shape, broadcasting and mask integrity (stats_ac_ci.py)

**File:** `source/stats_ac_ci.py`

**What was wrong:** `_coverage_from_ci` combined a caller-supplied `valid_mask`
with `bounds_valid` via `&`, which silently broadcasts (e.g. mask (2,1) with
bounds (2,) -> (2,2)), changing the coverage denominator from 2 to 4 without
warning. Truly incompatible shapes raised a confusing ValueError.

**What changed:** `_coverage_from_ci` now enforces an explicit shape contract:
- `ci_lo` and `ci_hi` must have identical shapes (else ValueError).
- `true_beta` must match (else ValueError).
- `valid_mask`: a scalar (0-d) mask is applied uniformly to all intervals;
  an array mask must match `ci_lo.shape` exactly (else ValueError). Broadcasting
  of array masks is NOT permitted, because it silently changes the denominator.

**Why valid:** The coverage denominator is always `ci_lo.size` (the number of
intervals), never a broadcasted size. Scalar masks are permitted (explicit,
uniform application). Shape mismatches fail fast with ValueError rather than
silently producing wrong denominators. Documented as the exact shape contract.

**Tests:** `tests/test_aud10_shape_broadcasting.py` (11 cases): identical
shapes; scalar True/False masks; (2,1) mask vs (2,) bounds raises ValueError;
(3,) mask vs (1,) bounds raises ValueError; ci_lo/ci_hi mismatch raises;
true_beta mismatch raises; denominator = ci size; empty arrays.

---

## Change C-4 — Documentation: P-01 / P-02 / P-03 metadata correction

**File:** `F01_METADATA_CORRECTION_REPORT.md` (new; additive, non-rewriting)

- P-01: This report IS the previously-missing "final metadata correction
  report" referenced by F-01 closure documentation (dangling reference
  resolved; no historical file edited).
- P-02: Documents actual encodings: the two F-01 evidence logs
  (`runtime_run_package_cwd.txt`, `runtime_run_external_cwd.txt`) are UTF-16 LE
  with BOM, not UTF-8; the blanket "all 15 documents are UTF-8" claim is
  inaccurate; payload count (15) is consistent; manifest must record encoding
  and must not equate normalized text with byte identity.
- P-03: Documents the duplicated README sentence ("The implementation-origin V2
  branch is preserved explicitly as provenance and is not relabelled or removed."
  appears twice) and the incomplete latest-branch provenance.

**No historical F-01 file was edited.** Historical provenance retained.

---

## Change C-5 — Tests added

**Files:** `tests/test_aud08_non_finite_se.py`, `test_aud08_production_path.py`
(new), `test_aud09_infinite_bounds.py`, `test_aud10_shape_broadcasting.py`,
`test_f02_quality_validation.py`, `test_f05_gate_import_identity.py`,
`test_f06_seed_policy.py`

53 deterministic tests collected; current local run: 52 passed, 1 failed, exit
code 1 (NOT claimed as a pass) (Python 3.12.10, pytest 9.2.0, numpy 2.5.5,
scipy 1.18.1 via the `py` launcher). No runner, DGP, seed, Monte Carlo,
calibration, power simulation, Experiment Gate, Registry, HoldoutGuard, or
confirmatory execution. Confirmatory seed values are not printed. The 10 new
production-path cases in `test_aud08_production_path.py` call the actual
candidate regression functions (`newey_west_regression`, `hc_robust_regression`,
`hac_prewhiten_regression`) with a monkeypatched `_safe_se_from_var` returning
`+Inf`, and assert `t_stat`/`p_val` = NaN with no `t = 0, p = 1`.

---

## Change C-6 — Supporting documents

- `AC11_SOURCE_TREE_IDENTITY_MATRIX.csv`: file-identity matrix for
  `stats_ac.py` / `stats_ac_ci.py` / runners / gate / manifest across RC2
  canonical, root 02_SOURCE_CODE, F-01 candidate, and remediation candidate
  (git blob SHA-1, file SHA-256, baseline commit, differences, materiality).
  Documents the stale-digest discrepancy (audit claimed root `stats_ac_ci.py` =
  E242A294; actual bytes = 973A4650).
- `AC11_MASTER_ISSUE_REGISTER.csv`: 16-issue register (F-01, AUD-08/09/10/11,
  F-02/03/04/05/06, D9, P-01/02/03, ADD-01/02).
- `AC11_OWNER_DECISION_REQUIRED.md`: 8 owner decisions (AUD-11 target, F-03
  multiplicity/family size, F-04 power/delta, F-02 threshold, AUD-08 mandatory?,
  D9, F-M02 V4, STOP/Research Status).
- `AC11_REMAINING_BLOCKERS.md`: 6 blockers (B-1..B-6); overall verdict
  TECHNICAL REMEDIATION COMPLETE — OWNER DECISIONS PENDING.

## Change C-7 — Final evidence integrity and AUD-08 verification closure (this pass)

**Branch:** `ac11-final-evidence-aud08-verification-closure-20270102` created
from `404c092bba594b35688e53d1b6b12c91ed1988db` (parent `81b0436`).

**What changed:**
- Manifest `AC11_MANIFEST_SHA256.txt` + sidecar recalculated: payload count
  corrected from the stale 16/17 claims to the actual 20 payloads (all 20
  SHA-256 hashes recomputed from raw bytes and verified); encoding note
  corrected (one UTF-16 LE payload with BOM + one UTF-8 readability derivative;
  both added to the manifest).
- New payloads: `tests/test_aud08_production_path.py` and
  `AC11_RUNTIME_EVIDENCE/test_execution_full_out.utf8.txt` (decoded copy of
  the UTF-16 LE runtime log, labelled as a readability derivative; original
  preserved byte-for-byte).
- Stale hashes corrected in the master report, self-review and test execution
  report (notably `stats_ac_ci.py` = `89AF3B28...`, not the stale
  `5C5C9826...`).
- Master report, self-review (relabeled as INTERNAL, not independent),
  test execution report and issue register updated for the current counts
  (53 tests, 20 payloads), actual encodings, corrected publication history
  (`81b0436` initial publication -> `404c092` metadata correction -> current
  corrective branch), and F-05 scope limitation.
- AUD-08 production-path integration tests added (10 cases, all passing).

**Governance:** No governance flag changed. No confirmatory execution. No
production configuration changes. No orders or exchange API activity. STOP
files untouched. Canonical trees unmodified (AUD-11 owner decision pending).

## Change C-8 — Final publication metadata and 53-test evidence alignment (this pass)

**Branch:** `ac11-final-publication-metadata-evidence-alignment-20270102`, created
from exactly `336ee3cc103de0bb59fb2f091b525b64092fd894` (verified tip of
`ac11-final-evidence-aud08-verification-closure-20270102`).

**What changed:**
- Manifest `AC11_MANIFEST_SHA256.txt` + sidecar: header corrected (no longer
  identifies `404c092` as current HEAD; records verified starting commit `336ee3c`,
  its parent `814530c`, historical base `20fa8437`, corrective branch creation
  base `404c092`; states the final publication commit is the child of `336ee3c`
  and is resolved via the GitHub branch ref). Payload count 20 -> 22; new payloads
  `AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt` and
`AC11_PRIOR_EXTERNAL_CRITIC_REVIEW_814530c.md` added
  (SHA-256 `DB33528B9A8CB58644B2A63E58DAAEC4533760538481D215E3E25F7FDFB2D242`,
  12566 bytes, UTF-8 no BOM).
- Internal self-review `AC11_INDEPENDENT_SELF_REVIEW.md`: provenance corrected
  (HEAD `336ee3c`, linear parent chain, branch created from `336ee3c`);
  external-critic verdict of predecessor `814530c` (PARTIALLY VERIFIED, two doc
  corrections applied in `336ee3c`) represented accurately.
- Test execution report `AC11_TEST_EXECUTION_REPORT.md`: aligned to the actual
  53-test runtime output artifact; distinguishes the 43-test historical log, its
  UTF-8 derivative, and the new 53-test output; records the honest result
  (52 passed, 1 failed, exit code 1; NOT claimed as a pass).
- Master report `AC11_COMPREHENSIVE_REMEDIATION_AND_RECONCILIATION_REPORT.md`:
  test results corrected (52 passed, 1 failed, exit code 1); publication history
  corrected (`336ee3c` is the tip, `814530c` is its parent); chronology and
  self-reference limitation documented (Section 27).
- Encoding note updated: UTF-16 LE 43-test log preserved byte-for-byte; UTF-8
  derivative and new 53-test output documented; no payload is UTF-16 other than
  the historical log.

**Governance:** No governance flag changed. No confirmatory execution. No
production configuration changes. No orders or exchange API activity. STOP
files untouched. Canonical trees unmodified (AUD-11 owner decision pending).
Source/stats_ac.py and source/stats_ac_ci.py unchanged from the `336ee3c` base.
F-01 candidate source files unchanged.

---

## Governance

No governance flag changed. No confirmatory execution. No production
configuration changes. No orders or exchange API activity. STOP files untouched.
