# Eligibility Crosswalk — `DGP_SIZE_VALID_CI` vs primary Validation A/B

**Status: PROTOCOL CONFORMANCE FAIL (frozen); EVIDENCE COMPLETE (new candidate).**

## 1. Scope and method

All 38 `(dgp_id, kind, beta1_true)` keys and 278 `(key, method)` entries of
`DGP_SIZE_VALID_CI` (`corrected_candidate/ac11_inventory.py:40+`) were parsed by
AST without executing candidate code. For every entry the corresponding primary
JSON in
`AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_{A,B}/`
was read. No Validation A/B computation was re-run. Secondary audit narratives
were not used as substitutes for primary JSON.

Method-name bridge (eligibility name → validation `methods` key):
`block_bootstrap_studentized→block_bootstrap`,
`stationary_bootstrap_studentized→stationary_bootstrap`,
`wild_bootstrap_studentized_{rademacher,mammen}→wild_bootstrap_{rademacher,mammen}`,
`dependent_wild_bootstrap_studentized_*→dependent_wild_bootstrap_*`,
`block_wild_bootstrap_studentized_*→block_wild_bootstrap_*`,
`subsampling_studentized→subsampling_regression`; HAC names identical.
Every bridge target exists in every validation JSON (0 missing primary records).

**Full 278-row table:** `docs/INDEPENDENT_DATA_AUDIT_EVIDENCE.md` §1.
**Reproduction script:** `docs/reproduce_crosscheck_counts.py` (read-only, no RNG).

## 2. Frozen size criterion

For α=0.05, N=10,000: `[0.045728279035330145, 0.05427172096466986]`
(`primary_mc_ci` in the primary JSONs). `pass_primary=false` means the observed
rejection rate lies outside this band (or, for positive controls, that
`size_valid` is false and/or power < 0.8).

**Critical semantic distinction (verified from primary records):** for negative
controls β=0, `rate` is a size rejection rate and `pass_primary` is a size test.
For positive controls, `rate` equals `power` and `pass_primary` combines size
validity with `min_power=0.8`. A `pass_primary=false` positive row therefore does
not by itself prove size distortion; it may be a low-power row. This does not
excuse inheriting eligibility for CI coverage, but it changes the reason.

## 3. AC-N1 — the reproduced contradiction

| Field | Validation A | Validation B |
|---|---|---|
| `rate` | 0.0567 | 0.0546 |
| `primary_mc_ci` upper | 0.05427172096466986 | 0.05427172096466986 |
| `pass_primary` | false | false |
| `size_valid` | false | false |
| `size_distorted` | true | true |

Both series exceed the upper bound by 0.00243 / 0.00033 respectively.
Nevertheless `hac_fixed_lag` is listed in
`DGP_SIZE_VALID_CI[('AC-N1','negative',0.0)]` (line 49 of `ac11_inventory.py`).
Astra's finding is **VERIFIED**.

Additional primary evidence (not previously emphasized): the same primary files
contain a `ci_coverage` block for `hac_fixed_lag` on AC-N1:

| Level | Frozen band | A coverage | B coverage |
|---|---|---:|---:|
| 90% | [0.894120, 0.905880] | 0.8899 (out, low) | 0.8958 (in) |
| 95% | [0.945728279, 0.954271721] | 0.9424 (out, low) | 0.9445 (out, low) |
| 99% | [0.988049825, 0.991950175] | 0.9876 (out, low) | 0.9872 (out, low) |

So this method×DGP fails both its size gate and its own observed CI coverage in
the primary artifacts.

Also on AC-N1: `subsampling_studentized` (0.0207/0.0191, both false) and
`hac_andrews` (A 0.0544 false, B 0.0504 true) are eligible despite a failing
primary series. `hac_prewhiten` is not in the AC-N1 eligible list.

## 4. Aggregate results (independently recomputed)

| Quantity | Count |
|---|---:|
| Total `DGP_SIZE_VALID_CI` entries | 278 |
| Rows with ≥1 series `pass_primary=false` while eligible | **153** |
| — β=0.00 | 36 |
| — β=0.10 | 63 |
| — β=0.20 | 29 |
| — β=0.40 | 25 |
| A/B `pass_primary` disagreements | **18** |
| A/B `size_valid` disagreements | **22** |
| Primary JSON files/records missing | **0** |

Representative disagreements: AC-N11 `hac_fixed_lag` A=true/B=false;
AC-N11 `hac_andrews` A=true/B=false; AC-N11 `hac_prewhiten` A=true/B=false;
AC-N1 `hac_andrews` A=false/B=true; AC-N2 `block_wild_*` A=true/B=false.

## 5. Procedure mismatch (eligibility transfer)

The Validation A/B `rate`/`pass_primary`/`size_valid` values come from a
**bootstrap-null-imposed rejection test**; the eligibility set is consumed by the
unrestricted **studentized bootstrap-t CI coverage** procedure. They are not the
same statistical procedure:

* different null imposition (residual/bootstrap-null vs unrestricted CI);
* different studentization and invalid-output handling paths;
* different bootstrap implementations in several cases.

The frozen preregistration even states "Positive controls inherit size-validity
from the corresponding null DGP" (§6) — an inheritance that is asserted, not
demonstrated. Therefore `pass_primary=true` is **not** proof that the CI is
valid, and `pass_primary=false` cannot be silently overridden. This finding is
classified **PARTIALLY VERIFIED / INFERRED** for the transfer question itself;
the procedure difference is VERIFIED from source.

## 6. Deterministic safeguards added

`tests/test_remediation.py::test_B01` asserts that AC-N1 `hac_fixed_lag` is
currently in the frozen eligible set while both primary rates exceed the frozen
upper bound; the test is a **detector of the frozen defect**, not a repair.
`test_B02` reads the primary JSONs and checks the exact fields. `test_B03`
ensures an incomplete eligibility record never yields PASS. No test re-runs
Validation A/B.

## 7. Required disposition (not taken here)

* AC-N1 `hac_fixed_lag` must be moved to a **non-eligible** state in any
  prospective candidate; the frozen set must not be edited retroactively.
* The other 152 mismatches and 18 A/B conflicts require an owner rule; no
  tie-break was invented.
* Any eligibility transfer from a historical rejection test to a CI procedure
  needs explicit statistical justification and owner approval.

**Result: no acceptance-bearing eligibility set can be honestly certified under
the frozen artifacts.**
