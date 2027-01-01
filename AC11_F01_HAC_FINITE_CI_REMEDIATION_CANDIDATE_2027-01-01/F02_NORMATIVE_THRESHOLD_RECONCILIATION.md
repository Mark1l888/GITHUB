# F-02 Normative Threshold Reconciliation

**Status:** Clarification only — no implementation in this candidate.
**Related defect:** F-02 (unused `stop_invalid_fraction_max` parameter).
**Baseline commit:** `d2ab82175bac9b627cfbc2919ad9b48f469b6ea0` (RC2 canonical code).

---

## 1. Parameter declaration

In `ac11_runner_common.py::quality_validate_results()`:

```python
def quality_validate_results(all_results, expected_dgps, expected_methods,
                             ci_levels, n_rep, stop_invalid_fraction_max=None):
```

- The parameter `stop_invalid_fraction_max` is declared with default `None`.
- The parameter is **unused in the function body** — it is accepted but never
  read, compared, or acted upon.

## 2. Exact call-site count and source locations

Verified against the immutable baseline commit `d2ab82175bac9b627cfbc2919ad9b48f469b6ea0`:

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` | ~1405 | `quality_validate_results()` call in `run_serial()` |
| 2 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` | ~1727 | `quality_validate_results()` call (second call site in serial runner) |
| 3 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory_parallel.py` | ~1405 | `quality_validate_results()` call in parallel runner |
| 4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory_parallel.py` | ~1727 | `quality_validate_results()` call (second call site in parallel runner) |

**Total: 4 actual `quality_validate_results()` call sites** (2 in the serial runner,
2 in the parallel runner). Additionally, the function is imported from
`ac11_runner_common` at line ~45 in both runners (import, not a call).

> Note: The task description's estimate of "three actual calls (one serial, two
> parallel)" was not confirmed against the exact commit. Verification against
> commit `d2ab8217...` shows 2 calls in each runner, for a total of 4.

Neither call site passes `stop_invalid_fraction_max` as an argument; the
parameter's default `None` is always used.

## 3. No runtime enforcement through this parameter

- `stop_invalid_fraction_max` is declared but never referenced inside
  `quality_validate_results()`.
- The function performs structural validation only (DGP presence, method
  presence, CI level presence, finite fields, count sanity, coverage bounds,
  MC CI bounds). It does not compute an invalid fraction and does not compare
  it against any threshold.
- No runtime enforcement of any invalid-fraction stop condition exists through
  this parameter in the reviewed runner sources.

## 4. Preregistration §8's separate >50% NaN stop condition

Frozen preregistration v1.4.0-AC11 §8 states:

> "Method returns NaN for >50% of replications on a DGP → stop condition;
> method×DGP marked FAILED."

This is a **separate** normative rule from the invalid-CI fraction:

- The §8 rule concerns a **method returning NaN** for >50% of replications on a
  DGP — i.e., the method itself fails to produce results for most replications.
- The invalid-CI fraction (which `stop_invalid_fraction_max` might relate to)
  can include conditions such as infinite CI bounds and `lo > hi` — conditions
  where the method *did* produce a CI but the CI is invalid.

**Do not automatically equate these quantities.** The >50% NaN rule and the
invalid-CI fraction address different failure modes.

## 5. Semantic decision still needed

Before `stop_invalid_fraction_max` can be mapped to the preregistration §8
>50% NaN stop condition (or to any invalid-CI-fraction stop condition), the
following semantic decision is required:

> **Should `stop_invalid_fraction_max` enforce the §8 >50% NaN rule, an
> invalid-CI-fraction rule, both independently, or neither? And what is the
> exact threshold semantics (is the value a fraction in [0,1], a percentage,
> or a count)?**

This decision is **not** made in this candidate. The owner must specify:
1. Whether `stop_invalid_fraction_max` maps to the §8 >50% NaN rule at all;
2. Whether it also (or instead) governs the invalid-CI fraction from
   `_coverage_from_ci()`;
3. The numeric interpretation of the parameter value;
4. What action is triggered when the threshold is exceeded (FAIL marking,
   stop condition, canonical suppression, etc.).

No threshold is invented, no preregistration is altered, and no semantics are
decided on the owner's behalf in this candidate.

---

## Scope boundary

- F-02 implementation remains **pending semantic clarification**.
- This document does **not** implement F-02.
- F-01 (finite-CI remediation) is a separate defect and is addressed
  independently in this candidate.
