# AC-11 Stage 1 — Independent Re-Audit Errata

**Package:** `AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19`
**Audited commit (immutable pre-audit baseline):** `d412faadd6c7626db6833ecffa02302dbce6fc5f`
**Branch:** `ac11-stage1-statistical-remediation-2026-12-19`
**Frozen preregistration:** v1.4.0-AC11, SHA-256 `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e`

**Status:** This document is an **additive erratum**. It supersedes inaccurate or ambiguous headline wording in earlier Stage 1 documentation without overwriting or deleting the historical source evidence. It does NOT constitute statistical sign-off, method validation, owner authorization, or confirmatory execution authorization. Research Status remains PAUSED; D1–D4 remain OPEN.

---

## 9.1 Eligibility — precise predicate labels

The two eligibility predicates must never be conflated. The following labels are authoritative for this package:

| Label | Meaning | Count (all 278 inventory rows) | Count (proposed APPLICABLE, 188 rows) |
|---|---|---:|---:|
| `pass_primary` composite failure | at least one series has `pass_primary=false` | **153** | 65 (any series) / 47 (both series)\* |
| `pass_primary` both-series failure | both series have `pass_primary=false` | 135 | 47\* |
| `size_valid` failure | at least one series has `size_valid=false` | **111** | 61 (any series) / 43 (both series) |
| `size_valid` both-series failure | both series have `size_valid=false` | 89 | 43 |

\* Independently recomputed from the primary Validation A/B JSONs (0 missing files/records). The recomputed `pass_primary` both-series failure within APPLICABLE is **47**. The earlier task-stated value of 43 is internally inconsistent with `any fail = 65` and the 18 A/B `pass_primary` disagreements (65 − 47 = 18 single-series failures = the 18 disagreements); 43 matches the `size_valid` both-series count and appears to be a transcription carry-over. Primary data governs: **47**, not 43.

Additional verified distinctions:
* 42 rows fail `pass_primary` only because of power (size valid in both series, power < 0.8), while `size_valid` remains true in both series.
* 18 rows disagree on `pass_primary` between A and B; 22 rows disagree on `size_valid`. The `pass_primary` disagreement set is contained in the `size_valid` disagreement set; four additional rows disagree on `size_valid` without disagreeing on `pass_primary`.
* Within APPLICABLE, `size_valid` any-fail (61) minus both-fail (43) = **18 rows failing the size criterion in only one series**.

**Prohibited usages (corrected by this erratum):**
* Do NOT state "153 size-invalid rows". 153 is the composite `pass_primary` failure count across the 278-row inventory.
* Do NOT state "111 pass_primary-failure rows". 111 is the `size_valid` failure count across the 278-row inventory.
* Do NOT treat every `pass_primary`/`size_valid` failure as an admitted or authorized method. These are proposal-level inventory rows, not authorized tasks.
* Do NOT choose `any-fail` vs `both-fail` for A/B combination — that is owner decision D4, left OPEN.

All counts were recomputed by deterministic AST+JSON reading of `DGP_SIZE_VALID_CI` (38 keys, 278 entries) against the primary `validation_A`/`validation_B` JSONs. No Validation A/B computation was re-run. Historical Validation A/B JSON was not modified.

**Evidence:** `ELIGIBILITY_CROSSWALK.md`; `docs/INDEPENDENT_DATA_AUDIT_EVIDENCE.md`; `tests/test_remediation.py` (tests B01, B02); `docs/reproduce_crosscheck_counts.py` (reproduces 153 / 18 / 22 / 0 missing).

---

## 9.2 AC-N12 — regression vs studentized CI

* `subsampling_regression`: its primary null-size records are reported as size-valid in Validation A/B. This is a size/procedure result about the regression variant.
* `subsampling_studentized`: the CI method with a different inferential target and a separate eligibility question.

Do NOT write "all methods are size-invalid" if the evidence supports only a coverage/procedure exclusion. Do NOT use the regression-size result as evidence of CI-coverage validity for the studentized variant. The transfer of a bootstrap-null-imposed rejection test to an unrestricted studentized bootstrap-t CI procedure is not demonstrated (Section 9 of ELIGIBILITY_CROSSWALK.md; classified PARTIALLY VERIFIED / INFERRED for the transfer question).

---

## 9.3 AC-N11 — n=300 recorded vs n=600 generated

The generating function `dgp_AC_N11_dependent_hypotheses` (`dgp_ac.py:224-241`) builds a **combined 600-row design from two blocks of 300** (two dependent hypotheses sharing `x`, pooled via `np.concatenate([y_A, y_B], axis=1)` producing shape `(R, 2*n, 2)`), while the primary JSON records `n=300`.

What IS established (static source inspection): the code concatenates two blocks and reports `n=300` in the primary record, so the recorded `n` refers to one block, not the pooled 600-row regression actually estimated.

What is NOT established: any CI-coverage or size conclusion for AC-N11, any effective-sample-size/df inflation claim, and any inclusion of N11 in the CI-coverage acceptance family. These are owner decisions (OWNER_DECISIONS_REQUIRED.md item 8). Historical primary JSON and the frozen DGP are unchanged. `test_H02` verifies the static structure only (no RNG, no DGP call).

---

## 9.4 C06-B

* The I01 test helper (`tests/test_remediation.py::_c06_slope_se`) previously unpacked the corrected `_t_irls_and_scores` return as `beta, u, w, bread_irls, jac_bread, score`, but the actual corrected contract is `beta, u, w_final, score, bread_irls, jac_bread` (`docs/c06_evidence/c06_feasible_variants_dev_corrected.py:247`). The helper received the wrong matrix as score and the wrong matrix as the Jacobian bread.
* The prior numerical comparison (a reported ×26 ratio, and the corrected value 0.98618276 hardcoded in the old test) is **not established** by that helper because of the unpacking error.
* Independently re-derived on the tiny deterministic input (x=sin(0.4·idx), y=0.5·cos(0.3·idx), R=2, n=30):
  * frozen SE = 0.0382686142 (matches the old test's frozen expectation);
  * corrected SE with correct unpacking = 0.0482110625;
  * corrected/frozen ratio = **1.25980685** (NOT ×26).
  The ×26 figure was an artifact of the swapped operands.
* C06-B remains **development-only and not validated/deployable**. Its method validity, historical provenance, and deployability are unverified. No Monte Carlo evidence exists for C06-B (forbidden to generate).
* C01/C08 evidence remains unverified where primary artifacts are absent (OWNER_DECISIONS_REQUIRED.md item 16: `UNVERIFIED / NOT ELIGIBLE FOR PROMOTION`).

**Evidence:** `tests/test_remediation.py` (test I01, corrected); `docs/c06_evidence/c06_feasible_variants_dev_corrected.py`; `docs/C06B_C01_C08_N12_STATIC_AUDIT.md`.

---

## 9.5 DWB — null-validation path vs CI implementation

The DWB (dependent wild bootstrap) has two distinct paths:
* **Null-validation path** (`stats_ac.py:774-787`, `:822-823`): pools ρ across replications and applies one global RMS divisor, coupling replications through one random scalar and altering unstudentized β_b. VERIFIED as a defect; not established as Shao DWB; long-run-variance consistency under the 12 DGPs unproven.
* **CI implementation** (studentized bootstrap-t CI): a different inferential target with its own studentization and invalid-output handling.

Do NOT transfer null-path eligibility evidence (or the lack thereof) to the CI method without a demonstrated source-level equivalence argument. Realized DWB validity is UNKNOWN and forbidden to test here. `F-12`/`F-13` in `STATISTICAL_FINDINGS_REGISTER.md` keep these strictly separated.

---

## 9.6 Finite-B argument (BOOTSTRAP_FINITE_B_ANALYSIS.md)

For iid Uniform order statistics: `U_(j) ~ Beta(j, B+1-j)`, `E[U_(j)] = j/(B+1)`, `Var(U_(j)) = μ_j(1−μ_j)/(B+2)`. For a nonlinear quantile functional Q, `E[Q(U_(j))]` must not be replaced by `Q(E[U_(j)])` without accounting for variance and curvature.

* The Type-7 effective probability `p_eff = (1+(B−1)p)/(B+1)` and the idealized uniform-pivot binomial calculation may be **exact under the stated uniform-pivot assumptions**.
* They do **not** prove the same quantitative effect for the actual bootstrap-t procedure. The package's nonlinear quantile expansion was found to be missing an order-statistic variance term.
* Do NOT claim the real method's coverage is shifted by the idealized amount (e.g. ΔC ≈ −0.00090/−0.00095/−0.0099) without evidence. The empirical magnitude for the real bootstrap-t implementation is unverified and forbidden to measure here.

Wording correction: the phrase "18% of replications" must refer to the probability that a **series-level coverage estimate** falls below a specified band (under the idealized assumptions), not to the share of replications of the real procedure. Distinguish clearly:
1. Exact under uniform-pivot assumptions;
2. Idealized asymptotic/smoothness arguments;
3. Unverified magnitude for the real bootstrap-t implementation.

No bootstrap experiment was run.

---

## 9.7 Prewhitening wording — quasi-differenced intercept

For the first transformed row, the quasi-differenced intercept is `1`. For subsequent rows it is `1 − φ`, **not** `1`. Do NOT describe the slope variance factor as a universal double-counting error. The audit indicates the intercept and slope behave differently: the AR scale is already embedded in `(X*'X*)^{-1}` (for an intercept column `x*_t = 1−φ` for t≥1, so the sandwich variance `σ²(X*'X*)^{-1}` already contains `1/(1−φ)²`), and applying a second `se *= 1/|1−φ|` recolouring double-counts it for the intercept column. State only what follows from the actual algebra. No source change was made (prospective only).

---

## 9.8 Finding IDs — finite-B collision resolved

The package's internal finding register and `STATISTICAL_FINDINGS_REGISTER.md` use **`F-14`** for the finite-B / Type-7 quantile finding (the register already records F-14 there). The external auditor's finite-B finding may carry a different number (e.g. "F-07" in an external numbering). To avoid collision: cite the package register ID as `F-14`, and label any external auditor numbering explicitly as external (not a package ID). Do not treat external numbering as the package's.

---

## Source and governance note

This erratum corrects documentation and labels only. No statistical algorithm in `corrected_candidate/` was changed, no frozen Validation A/B JSON was modified, no preregistration or governance state was altered, and no confirmatory computation was performed. `STATISTICAL SIGN-OFF REMAINS BLOCKED`.
