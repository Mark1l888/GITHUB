# AC-11 Critical Remediation Report — HYBRID 3.0

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\docs\`  
**Date:** 2026-11-29 (UTC)  
**Status:** REMEDIATION COMPLETE — RC1 ready for independent re-review  
**Basis:** Independent critic review of RC2 (v1.4.0-AC11) returned NOT APPROVED with critical defects.  
**RC2 status:** Frozen historical artifact — NOT modified.

---

## Executive summary

The independent critic review of `AC11_FINAL_INDEPENDENT_REVIEW_BUNDLE.zip` (RC2 / v1.4.0-AC11)
returned **NOT APPROVED** with seven critical technical defects. All seven defects have been
remediated in release candidate **v1.4.1-RC1**. All remediation is verified by reproducible
tests. Confirmatory execution remains **NOT ELIGIBLE** pending independent critic APPROVED on
v1.4.1-RC1 and all governance preconditions.

---

## Defects fixed and evidence

### DEFECT-016: Seed routing — confirm_A still 2026112703 (CONSUMED)

**Problem:** Both runners had `CONFIG["seeds"]["confirm_A"] = 2026112703`, which is the physically
consumed Series A seed (26/304 computations under v1.1.1-AC11, b=7, no comp_seed). The parallel
runner's `resolve_confirmatory_base_seed()` rejected `555774268` because it compared against the
old CONFIG.

**Fix:** Updated CONFIG in both runners:
- `confirm_A = 555774268` (NEW, fresh, via `secrets` OS crypto)
- `confirm_B = 2026112704` (RESERVED, UNUSED)
- `resolve_confirmatory_base_seed()` rejects `2026112703` and any non-matching seed

**Evidence:** `test_seed_routing.py` tests 1–10 all PASS:
- Series A default seed == 555774268
- Series B default seed == 2026112704
- Old consumed seed 2026112703 blocked for both Series A and B
- Dev seed 2026112701 never becomes confirmatory
- Serial runner CONFIG matches (confirm_A=555774268, confirm_B=2026112704)

---

### DEFECT-017: comp_seed missing beta1_true

**Problem:** `comp_seed(series_seed, dgp_id, method_name)` did not include `beta1_true`.
Positive-control variants (AC-P1 × beta1=0.10/0.20/0.40) sharing the same method received
identical bootstrap seeds, causing correlated random numbers across effect-size cells.
130 collisions detected across 278 compute cells.

**Fix:** `comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0)` with
`btag = int(round(beta1_true * 1000))`. Formula:
`(series_seed × 1000003 + dtag × 1000 + mtag + btag) mod (2^31 − 1)`.

All call sites updated in both runners to pass `cfg["beta1_true"]` (or `beta1_true` from loop
variable).

**Evidence:** `test_seed_routing.py` test 8d PASS — 0 collisions across 278 cells per series;
Series A vs Series B comp_seed value spaces fully disjoint.

---

### DEFECT-018: Preregistration identity — wrong version

**Problem:** `source_content_hash_preregistration()` looked for `AC11_PREREGISTRATION_V1_3_0_AC11.md`
(v1.3.0-AC11) instead of the preregistered v1.4.0-AC11. Gate calls used
`data_version="v1.3.0-AC11"` and `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"`.

**Fix:** Both runners now reference v1.4.0-AC11:
- `source_content_hash_preregistration()` reads `AC11_PREREGISTRATION_V1_4_0_AC11.md`
- CONFIG: `preregistration_version="v1.4.0-AC11"`, `preregistration_filename="AC11_PREREGISTRATION_V1_4_0_AC11.md"`, `preregistration_sha256="F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"`
- Gate calls use `CONFIG["preregistration_version"]` and `CONFIG["preregistration_filename"]`

**Evidence:** `test_provenance.py` tests 5–7 PASS:
- `preregistration_sha256` matches frozen v1.4.0 hash `F79AFAF6…`
- `preregistration_filename` is `AC11_PREREGISTRATION_V1_4_0_AC11.md`
- `preregistration_version` is `v1.4.0-AC11`

---

### DEFECT-019: Experiment Gate — no real registry, no critic validation

**Problem:** `ExperimentGate()` created with no registry, empty `permitted_data_sources`,
`critic_signoff=None`, `critic_id=None`. No real Hypothesis Registry loaded; no synthetic data
source authorization; critic_id not matched against approved reviews.

**Fix:** Both runners now:
- Load the real `HypothesisRegistry` from `research_platform/experiment_engine/hypothesis_registry.py`
- Pass `permitted_data_sources=["synthetic"]`
- Gate now checks `critic_id` against APPROVED review critic_ids (fixed in gate code)
- Fail-closed: missing registry → BLOCK; missing synthetic authorization → BLOCK; missing critic
  approval → BLOCK; wrong critic_id → BLOCK; wrong protocol version → BLOCK

**Evidence:** `test_experiment_gate.py` all 7 tests PASS:
1. Missing Registry → BLOCK
2. Missing synthetic authorization → BLOCK
3. Missing critic approval → BLOCK
4. Wrong critic ID → BLOCK
5. Wrong protocol version → BLOCK
6. Fully aligned isolated fixture → ALLOW (test fixture only — NOT real governance approval)
7. APPROVED but no critic_id → BLOCK

---

### DEFECT-020: HAC invalid-CI handling

**Problem:** `hac_ci_from_stats()` used `valid = (~np.isnan(se)) & (se > 0)`, which allowed
`se = +Inf` to pass. This produced `[-Inf, +Inf]` intervals counted as covering the true
parameter, inflating coverage and converting true FAILs into spurious PASSes.

**Fix:** `hac_ci_from_stats()` now requires:
- finite beta
- finite positive se (se > 0 AND se finite — se=+Inf rejected)
- finite lower bound
- finite upper bound
- lower bound <= upper bound

`_coverage_from_ci()` independently re-validates bounds even when a caller-supplied `valid_mask`
is passed, so upstream defects cannot bypass.

**Evidence:** `test_hac_invalid_ci.py` all tests PASS:
- beta = +Inf / -Inf / NaN → invalid (never covered)
- se = +Inf / -Inf / 0 → invalid (never covered) — the reproduced `se=Inf` case
- Reversed CI bounds → invalid
- Normal finite interval → valid and correct coverage
- `_coverage_from_ci()` re-validates: invalid fraction and coverage correctly computed

---

### DEFECT-021: Provenance vs pinned manifest

**Problem:** Source hash (`source_content_hash_manifest()`) computed digests of imported modules
but never compared against the pinned release manifest. Code changes could go undetected.

**Fix:** `_verify_provenance_against_pinned_manifest()` called in both runners' `main()`
after the Experiment Gate check and before any worker starts. Compares actual SHA-256 of each
imported module (8 modules + Experiment Gate) against `AC11_SOURCE_MANIFEST_SHA256.json`.
Fail-closed: any mismatch, missing file, or missing manifest → SystemExit before workers.

**Evidence:** `test_provenance.py` tests 1–3 PASS:
- Source hash covers all 8 executable modules + Experiment Gate
- Pinned manifest hash matches actual files
- Code checks manifest existence (fail-closed)

---

### DEFECT-022: Multiple-testing metadata mismatch

**Problem:** Gate calls passed `multiplicity_method="holm"` though `AC11_MULTIPLE_TESTING_POLICY.md`
states Holm-Bonferroni is NOT automatically applied to the CI-coverage family.

**Fix:** CONFIG `multiplicity_method = "none"` in both runners. Gate passes
`multiplicity_method=CONFIG["multiplicity_method"]` = "none".

**Evidence:** `test_provenance.py` test 8 PASS — `multiplicity_method` is "none".

---

## New SHA-256 values

| Item | SHA-256 |
|------|---------|
| RC1 release ZIP | `4AA26D15AE4CA93646BC705C72D0DE25215E18210A82389B8B97DCF1FCFEDBBA` |
| RC1 independent review bundle ZIP | `580956326B2F5A23A7C12B9B80FD6C0BFD808D6AF52AB2F981075EED5DBFB3B0` |
| Code manifest hash (`_manifest_hash`) | `517dc9f678671e085392a266bae66c1a3cd34676a1b4aaa5a4ee6b039b5c3569` |
| Preregistration v1.4.0-AC11 (referenced) | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |

Individual module hashes in `AC11_SOURCE_MANIFEST_SHA256.json`.

---

## Test results

### Regression suite (RC2 tests, no regression)
All 10 existing test suites PASS (91+ cases):
- test_d1_coverage_pass_contract, test_d3_d4_task_identity, test_d5_fail_closed_resume,
  test_d6_d9_merge_blocker, test_d7_dev_isolation, test_d8_d11_d12, test_d10_quality_validation,
  test_defect_fixes, test_manifest_gate, test_seed_routing

### New remediation tests (v1.4.1-RC1)
All 5 new test suites PASS:
- test_seed_routing (10 tests) — seed routing, comp_seed independence
- test_hac_invalid_ci (17 tests) — HAC invalid-CI handling
- test_experiment_gate (7 tests) — gate fail-closed behavior
- test_provenance (9 tests) — source manifest verification
- test_preflight (12 tests) — end-to-end preflight negative tests

---

## Open issues (not resolved in this RC)

| Issue | Description | Disposition |
|-------|-------------|-------------|
| Multiple testing false acceptance | Fixed MC CI band does not control false acceptance (e.g., p=0.895 for nominal 90% has ~61.1% false-acceptance probability) | Documented in `AC11_MULTIPLE_TESTING_OPEN_DECISION.md`; no delta selected; requires owner + independent statistical expert decision |
| Equivalence margin δ | No pre-registered, scientifically justified equivalence margin for TOST | Open — not selected in this RC |
| Preregistration status | v1.4.1-RC1 is DRAFT, not FROZEN | Requires independent re-review, approval, and SHA-256 fixation before confirmatory |

---

## Verification checklist

| Check | Status |
|-------|--------|
| Seed routing: Series A=555774268, Series B=2026112704 | VERIFIED |
| comp_seed independence (no collisions, A vs B disjoint) | VERIFIED |
| Preregistration identity v1.4.0-AC11 | VERIFIED |
| Experiment Gate fail-closed (all negative tests) | VERIFIED |
| Gate positive path (aligned fixture → ALLOW, test fixture only) | VERIFIED |
| HAC invalid-CI (se=Inf never covered) | VERIFIED |
| Runtime provenance vs pinned manifest | VERIFIED |
| Multiple testing multiplicity_method="none" | VERIFIED |
| Regression suite no regression | VERIFIED |
| Confirmatory eligibility | NOT ELIGIBLE (pending critic APPROVED) |

---

*End of critical remediation report. RC1 is ready for independent re-review. Confirmatory execution requires independent critic APPROVED on v1.4.1-RC1 plus all governance preconditions.*
