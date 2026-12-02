# AC-11 Defect Ledger — HYBRID 3.0 (v1.4.1-RC1)

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\docs\`  
**Date:** 2026-11-29  
**Status:** All CLASS A defects FIXED and verified by tests.

---

## Defects fixed in v1.4.1-RC1 (critic remediation)

| ID | Severity | Description | Fix | Verified by |
|----|----------|-------------|-----|-------------|
| DEFECT-016 | CRITICAL | Seed routing: CONFIG seeds still had confirm_A=2026112703 (CONSUMED) instead of fresh 555774268 | CONFIG seeds updated: confirm_A=555774268, confirm_B=2026112704; resolve_confirmatory_base_seed rejects 2026112703 | test_seed_routing.py (tests 1-10) |
| DEFECT-017 | CRITICAL | comp_seed missing beta1_true: positive-control variants (0.10/0.20/0.40) shared bootstrap streams | comp_seed(series_seed, dgp_id, method, beta1_true) with btag = int(round(beta1×1000)); 0 collisions across 278 cells | test_seed_routing.py (test 8d) |
| DEFECT-018 | CRITICAL | Preregistration identity: source_content_hash_preregistration() pointed to v1.3.0-AC11 | Points to v1.4.0-AC11 (AC11_PREREGISTRATION_V1_4_0_AC11.md); CONFIG data_version = v1.4.0-AC11 | test_provenance.py (tests 5-7) |
| DEFECT-019 | CRITICAL | Experiment Gate: ExperimentGate() with no registry, empty permitted_data_sources, critic_signoff=None, critic_id=None | Loads real Hypothesis Registry; permitted_data_sources=["synthetic"]; critic_id matched vs approved reviews | test_experiment_gate.py (tests 1-7) |
| DEFECT-020 | CRITICAL | HAC invalid-CI: hac_ci_from_stats() validity mask (~isnan(se)) & (se > 0) allowed se=+Inf → [-Inf,+Inf] covering interval | Requires finite beta, finite se>0, finite lo/hi, lo<=hi; _coverage_from_ci() re-validates independently | test_hac_invalid_ci.py (all tests) |
| DEFECT-021 | CRITICAL | Provenance: source hash not compared against pinned release manifest | Fail-closed _verify_provenance_against_pinned_manifest() before any worker | test_provenance.py (tests 1-3) |
| DEFECT-022 | MEDIUM | Multiple-testing metadata: Gate passed multiplicity_method="holm" though not auto-applied to CI-coverage family | multiplicity_method="none" in CONFIG | test_provenance.py (test 8) |

---

## Previously verified FIXED defects (RC2 / v1.4.0-AC11 — no regression)

| ID | Severity | Description | Fix |
|----|----------|-------------|-----|
| DEFECT-001 | CRITICAL | CI coverage for AC-N12/AC-P10 contrary to §5.3 | Removed from DGP_SIZE_VALID_CI (both runners) |
| DEFECT-002 | HIGH | v1 DWB wrong centering | Removed dead code; v2 correct centering retained |
| DEFECT-003 | HIGH | Legacy subsampling wrong centering | Removed dead code; v2 correct centering retained |
| DEFECT-004 | MEDIUM | Block length defaults contradict preregistration | block_len=11, p=1/11, subsampling b=floor(n^(1/3))=6 |
| DEFECT-005 | MEDIUM | MC CI denominator n_valid instead of n_rep=10,000 | Fixed n_rep=10,000 band |
| DEFECT-006 | MEDIUM | Coverage excludes invalid from denominator | Coverage = covered/total (invalid = non-covered) |
| DEFECT-007 | HIGH | Runners do not enforce Experiment Gate | Fail-closed can_run_confirmatory in main() both runners |
| DEFECT-008 | MEDIUM | Two divergent code versions | RC1 designated canonical |
| DEFECT-009 | LOW | _make_rng(seed=None) unseeded RNG | Seed mandatory |
| DEFECT-010 | LOW | _ar1_vectorized unused unseeded RNG | Removed unused RNG |
| DEFECT-011 | LOW | Method name subsampling_studentized_b7 | Renamed to subsampling_studentized |
| DEFECT-014 | LOW | DEV_EXPECTED_KEYS 3-tuples | Changed to 4-tuples |
| DEFECT-015 | CRITICAL | SHA-256 manifest stale | Regenerated; matches actual source files |

---

## Open defects (not fixed in this RC)

| ID | Severity | Description | Disposition |
|----|----------|-------------|-------------|
| DEFECT-023 | MEDIUM | Multiple testing: false acceptance not controlled by fixed MC band | Documented in AC11_MULTIPLE_TESTING_OPEN_DECISION.md; no delta selected |
| H-04 | LOW | Referenced in audit but not located as distinct fix | NOT VERIFIED (pre-existing) |

---

*End of defect ledger.*
