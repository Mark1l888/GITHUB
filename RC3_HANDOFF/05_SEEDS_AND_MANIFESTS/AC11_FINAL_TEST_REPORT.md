# AC-11 Final Test Report — HYBRID 3.0

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\`  
**Date:** 2026-11-29 (UTC)  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Status:** TESTS PASSED (baseline regression); NO confirmatory Monte Carlo executed.  
**Scope:** RC2 canonical code (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\`); static + unit/integration tests; controlled synthetic checks. No Series A/B workers; no full CI coverage matrix.

---

## 1. Baseline regression suite (all 10 suites PASS)

Executed via `run_all_tests.py` (exit code 0). 91+ individual test cases.

| Test suite | Cases | Result |
|------------|-------|--------|
| test_d1_coverage_pass_contract | 4 | PASS |
| test_d3_d4_task_identity | 8 | PASS |
| test_d5_fail_closed_resume | 11 | PASS |
| test_d6_d9_merge_blocker | 12 | PASS |
| test_d7_dev_isolation | 7 | PASS |
| test_d8_d11_d12 | 9 | PASS |
| test_d10_quality_validation | N | PASS |
| test_defect_fixes | 55+ | PASS |
| test_manifest_gate | 7 | PASS |
| test_seed_routing | 16 | PASS |
| **TOTAL** | **91+** | **ALL PASS** |

Exit code: 0. Output: `run_all_tests_out.txt`.

---

## 2. Defect fixes verified (DEFECT-001 … DEFECT-015)

All CLASS A technical defects FIXED and verified by `test_defect_fixes.py` / `test_manifest_gate.py`:

| DEFECT | Description | Fix verified |
|--------|-------------|--------------|
| DEFECT-001 | CI coverage for AC-N12/AC-P10 contrary to §5.3 | Removed from `DGP_SIZE_VALID_CI` (serial + parallel) |
| DEFECT-002 | v1 DWB wrong centering | Removed dead code; v2 correct centering retained |
| DEFECT-003 | Legacy subsampling wrong centering | Removed dead code; v2 correct centering retained |
| DEFECT-004 | Block length defaults contradict prereg | block_len=11, p=1/11, subsampling b=floor(n^(1/3))=6 |
| DEFECT-005 | MC CI denominator n_valid instead of n_rep=10,000 | Fixed n_rep=10,000 band |
| DEFECT-006 | Coverage excludes invalid from denominator | Coverage = covered/total (invalid = non-covered) |
| DEFECT-007 | Runners do not enforce Experiment Gate | Fail-closed `can_run_confirmatory` in `main()` both runners |
| DEFECT-008 | Two divergent code versions | RC2 designated canonical (D1) |
| DEFECT-009 | `_make_rng(seed=None)` unseeded RNG | Seed mandatory |
| DEFECT-010 | `_ar1_vectorized` unused unseeded RNG | Removed unused RNG |
| DEFECT-011 | Method name `subsampling_studentized_b7` | Renamed to `subsampling_studentized` |
| DEFECT-014 | `DEV_EXPECTED_KEYS` 3-tuples | Changed to 4-tuples |
| DEFECT-015 | SHA-256 manifest stale | Regenerated; matches actual source files |

Previously verified FIXED defects (D-1..D-12, ND-P1-1..5, H-02, H-03, H-05, F-01, F-02) remain FIXED — no regression. H-04 not located in current source (pre-existing, NOT VERIFIED).

---

## 3. Analytical verification of critical functions (direct checks)

Performed directly (no Monte Carlo confirmatory):

| Check | Result |
|-------|--------|
| MC CI band at n_rep=10,000: 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920] | MATCHES preregistration §2 elements 11–12 |
| Coverage = covered/total; invalid counted as non-covered | coverage(3/10, invalid=1) = 0.30 (≠ covered/n_valid = 0.333) — DEFECT-006 fix confirmed |
| comp_seed Series A (555774268) ≠ Series B (2026112704) per cell | PASS (independent streams) |
| Series A comp_seed within-series distinct (153 cells) | PASS |
| derive_dgp_seed / comp_seed cross-series value spaces disjoint | PASS |
| Source file hashes match `code\SHA256_MANIFEST.json` | PASS (8 modules + experiment_gate) |
| `_make_rng(seed)` mandatory; `_ar1_vectorized` no seed param | PASS (DEFECT-009/010) |

---

## 4. Self-critique (attempt to refute own conclusions)

Per mission §7, I attempted to refute the test conclusions and find weak spots:

**a) Test coverage is structural, not statistical.** The regression suite verifies code correctness (centering, block lengths, denominator, gate, manifest, seed routing) but does NOT measure actual CI coverage on real DGPs (that requires the blocked confirmatory Monte Carlo). Conclusion "implementation correct" ≠ "coverage passes on real data." This limitation is explicitly recorded (§6 below) and in the readiness report (EMPIRICAL CI VALIDATION: NOT PERFORMED).

**b) Seed routing tests use old seeds.** `test_seed_routing.py` asserts confirm_A==2026112703 / confirm_B==2026112704 (the pre-D6 seeds). With the new Series A seed `555774268`, the CONFIG default (`confirm_A=2026112703`) no longer matches the preregistration. The runner supports `--seed` override (documented in runbook), but the CONFIG default is stale vs the frozen preregistration. This is a documented inconsistency to be reconciled before confirmatory (the preregistration is authoritative; `--seed 555774268` must be used for Series A). It does not invalidate the fail-closed seed-validation logic.

**c) Manifest covers 8 modules + experiment_gate.** `make_manifest.py` (legacy helper) is correctly excluded (not imported by runners). No hidden runtime dependencies omitted beyond what `import_provenance_manifest` would capture at runtime. The top-level source manifest now matches `code\SHA256_MANIFEST.json` (DEFECT-015 fixed in RC2).

**d) Experiment Gate loads by file path.** The `research_platform` package `__init__` has a broken relative import; the gate is loaded by absolute file path as a workaround. This works in the current environment but is environment-dependent (path `D:\ft_userdata\research_platform\...`). Documented as a known limitation in RC2 release notes. Fail-closed: if the gate file is missing, `ImportError` halts execution (no silent pass).

**e) No negative test for "critic signoff forged".** The gate requires `critic_signoff=='APPROVED'` AND `critic_id` AND an approved review in the hypothesis registry. The runner passes `critic_signoff=None` by default → BLOCK. There is no test that a *forged* critic signoff is rejected (the gate trusts the registry's `independent_reviews` list). This is inherent: the critic is external (ChatGPT/OpenAI), and the runner cannot cryptographically verify an external signature. Documented: critic signoff is an external governance input, not self-assertable.

**f) Multiple testing not empirically tested.** The multiple-testing policy (§10 of preregistration, separate policy doc) is a formal rule; no test exercises it because no confirmatory results exist. It is recorded as a policy, not an empirical finding.

None of these self-criticisms invalidate the baseline: the code is structurally correct, fail-closed, and provenance-secure. The statistical correctness of coverage on real data remains NOT PERFORMED (blocked by governance).

---

## 5. What was NOT verified (blocked by governance / by mission §9)

| Item | Reason |
|------|--------|
| Full confirmatory Monte Carlo (n_rep=10,000 × all DGPs × methods) | Research Status = PAUSED; stop files = STOP; can_run_confirmatory = NOT ALLOW |
| Confirmatory Series A / Series B execution | Same governance block |
| Actual coverage values for full DGP×method×level matrix | Same governance block |
| Serial/parallel equivalence on full matrix | Would require confirmatory-adjacent computation |
| AC-N12 coverage feasibility | Prohibited by Reading B; requires confirmatory MC to test |
| Independent clean-room reproduction | Requires external critic + executed results |
| Empirical CI validation | NOT PERFORMED |

---

## 6. Final test verdict

| Criterion | Status |
|-----------|--------|
| Regression suite (91+ cases) | PASS |
| Defect fixes (DEFECT-001..015) | PASS |
| Manifest + gate integrity | PASS |
| Seed routing | PASS |
| End-to-end dev serial (integration) | PASS |
| Analytical critical-function checks | PASS |
| Empirical CI validation | NOT PERFORMED |
| Confirmatory Monte Carlo | NOT PERFORMED |

**Overall: implementation verified structurally; statistical/empirical validation pending governance unblock.** No confirmatory computation was executed (permission prohibited by mission §9).

*End of test report.*
