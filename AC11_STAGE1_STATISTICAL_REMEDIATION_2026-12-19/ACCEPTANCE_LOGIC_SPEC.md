# Acceptance Logic Specification — exact predicates and their limits

**Status: EVIDENCE + DETERMINISTIC EVALUATOR; statistical sign-off BLOCKED.**

## 1. Frozen predicates (prereg §5, §9, §10)

For series `s`, method–DGP cell `j`, confidence level `l ∈ {90,95,99}`:

  `A_{sjl} = 1{ coverage_{sjl} ∈ [l − 1.96√(l(1−l)/N), l + 1.96√(l(1−l)/N)] }`,
  with `N = 10,000`, coverage = covered/total, invalid CIs non-covered in the
  total denominator.

  `W_{sj} = ⋀_{l} A_{sjl}`  (all three levels required).

  `G_{sf} = ⋁_{j ∈ eligible(f)} W_{sj}` for each required family
  `f ∈ {HAC, bootstrap, wild-bootstrap}` (existential within family).

  Series completion: `G_s = ⋀_f G_{sf}`.

The frozen text adds: subsampling family cannot be met at n=300 (documented
blocker); AC-N12/AC-P10 excluded by Reading B; AC-P9 descriptive only; all three
levels must be in band; no band expansion; no "not rejected → PASS as proof of
validity"; equivalence margin left open.

## 2. Implemented evaluator (`remediation/guardrails.py`)

| Function | Predicate | Fail-closed behaviour |
|---|---|---|
| `acceptance_band(l,N,z)` | frozen band | invalid inputs raise |
| `descriptive_coverage_report(...)` | counts, deviation, Clopper–Pearson, in-band flag | count-identity violations raise; claim status always `DESCRIPTIVE_ONLY` |
| `evaluate_cell(levels)` | `W = ⋀_l in_band` | missing level ⇒ False |
| `evaluate_family(cells, eligible)` | `G_f = ⋁ eligible W` | empty eligible set ⇒ False |
| `evaluate_series(families)` | `⋀_f G_f` | missing family ⇒ False |
| `evaluate_series_pair(A,B,interpretation)` | see §3 | unspecified interpretation ⇒ `BLOCKED / OWNER DECISION REQUIRED` |

`quality_validate_results()` is **not** used as a substitute for this logic;
it only checks structural integrity. Structural completion is a separate status
from statistical acceptance.

## 3. A/B witness ambiguity — two exact predicates

Let `E_{sf}` be the eligible witness set in family `f` for series `s`, and
`P_{sf} = { j ∈ E_{sf} : W_{sj} }`.

**Interpretation I — same witness in both series:**

  `∀ f: P_{Af} ∩ P_{Bf} ≠ ∅`.

**Interpretation II — independent witness per series:**

  `(∀ f: P_{Af} ≠ ∅) ∧ (∀ f: P_{Bf} ≠ ∅)`.

Both are implemented diagnostically in `evaluate_series_pair()`. Interpretation
II uses the per-series family results; Interpretation I requires **explicit
passing-witness sets per family** and computes their actual intersection — if
those sets are not supplied, the result is `BLOCKED`, never a boolean pass-through.
The frozen preregistration does not unambiguously select one; therefore the
cross-series statistical result is `BLOCKED / OWNER DECISION REQUIRED` when the
interpretation argument is absent. Neither interpretation is marked owner-approved.

## 4. Distinct levels that must never be merged

1. **Execution complete** — all assigned computations finished.
2. **Data-quality status** — structural checks and invalid-fraction rule.
3. **Computation validity** — finite, consistent, full-denominator results.
4. **Coverage measurement** — descriptive empirical coverage + exact CI.
5. **Cell in-band** — descriptive `A_{sjl}`, which is non-rejection only.
6. **Cell/triplet result** — `W_{sj}`.
7. **Family result** — `G_{sf}`.
8. **Series result** — `G_s`.
9. **Overall statistical sign-off** — requires owner-authorized claim mode,
   equivalence margins, witness rule and governance authorization.

A true value at level 5 never implies level 9. Test G04 explicitly asserts that
a fully "passing" descriptive triplet still returns
`statistical_signoff = NOT GRANTED`.

## 5. Evidence units and effect-size duplication

The 188 proposed APPLICABLE task records are **not** 188 independent
experiments. For the shift-equivariant estimator with `y = β₁x + ε` and common
random draws, β₁=0.2 and β₁=0.4 reuse the same design and the same innovations;
the bootstrap-t pivot is location/scale equivariant and therefore reproduces
the same coverage experiment. Positive β=0.10 remains exploratory/report-only.

Evidence-unit registry (qualitative; no new computation):

| Unit | Count / status |
|---|---|
| Raw task records | 278 |
| Unique `(dgp, method)` procedures | 148 (per frozen audit) |
| Distinct DGP error mechanisms | 12 negative + 10 positive (P9 descriptive; N12/P10 blocked) |
| Shared-draw effect-size variants | β=0.10/0.20/0.40 not independent of the null experiment |
| Independent Series A/B datasets | 2, by separate allocated seeds; A/B witness identity unresolved |

Holm–Bonferroni belongs to the original Validation A/B detection family and
controls false **rejection**. It does not control false **acceptance** in the
CI-coverage family; the frozen preregistration explicitly declines to import it.
No multiplicity correction is applied to coverage pass/fail.

## 6. Missing-data and invalid handling

* `covered + uncovered = n_rep` with invalid counted as uncovered.
* `valid + invalid = n_rep`.
* `coverage = covered / n_rep`, never `covered / n_valid`.
* `invalid_fraction > 0.50` ⇒ method×DGP FAILED/stop (frozen §8).
* Missing replicate-level results ⇒ NOT TESTED, never PASS.

Implemented in `_coverage_from_ci()` (frozen, verified) and
`enforce_invalid_fraction_stop()` (new). Tests F01–F05.
