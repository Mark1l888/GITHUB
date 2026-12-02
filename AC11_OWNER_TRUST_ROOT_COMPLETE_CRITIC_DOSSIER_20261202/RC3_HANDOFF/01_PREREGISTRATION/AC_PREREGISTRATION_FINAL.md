# HYBRID 3.0 — PHASE AC PREREGISTRATION (FINAL)

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Workspace:** `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\`  
**Date:** 2026-11-25  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Version:** v1.1.0-FIXED  
**Status:** FIXED — SHA-256 recorded; no changes permitted after this point  
**Code SHA-256:** dgp_ac.py=13a66086..., stats_ac.py=f0491342..., runner_ac.py=2f7e1ee6...

---

## 0. Relationship to original Phase AC (20261123)

This preregistration replaces the original Phase AC protocol (20261123) whose acceptance criteria were not met (`AC_NOT_READY`). The original AC artifacts are preserved read-only and are NOT overwritten. This is a new, independent validation with remediated code.

Key changes from original Phase AC:
- Code base remediated (v1.1.0-FIXED): fixed KV critical value (n=300 not 500), KV-based p-value, fixed `pass_primary` → `power >= min_power AND size_valid`
- New methods: dependent wild bootstrap (serial-dependence robust), block wild bootstrap, studentized dependent wild bootstrap, subsampling regression, HC-robust regression, HAC pre-whitening
- Size validity assessed per DGP×method (capability matrix, D-5 Option B), not via one universal method
- Seeds changed (2026112501/02/03, distinct from all Phase AB/AC seeds)

---

## 1. Governing constraints (all honored, read-only)

- Read-only on AA/AB/AC/remediation/audit staging; no source changes to historical code.
- No production changes; no deployment; no STOP-file changes; `Research Status = PAUSED` remains.
- No market data; synthetic-only RNG (NumPy SeedSequence hierarchy).
- No backtests, outcome tests, forward-return regressions.
- No Protected Holdout access; Phase G not accessed.
- No real/demo/paper orders; no API keys.
- Python built-in `hash()` prohibited for seed creation.
- Validation results NOT used to tune code or criteria (frozen validation).
- No confirmatory research (requires `can_run_confirmatory` + critic signoff APPROVED).
- Stop conditions: seed collision, source hash mismatch vs manifest, stop file changed, PAUSED lifted, method returns NaN for >50% of replications on a DGP, crash without checkpoint.

---

## 2. Elements fixed in advance (MUST NOT change after seeing results)

| # | Element | Fixed value |
|---|---------|-------------|
| 1 | Full DGP list | 12 negative controls AC-N1…N12 (β₁=0) + 10 positive controls AC-P1…P10 × 3 effect sizes {0.10 weak, 0.20 medium, 0.40 strong} = 42 DGP×effect cells. Canonical namespace AC-N*/AC-P*, NOT AB D1-D7. |
| 2 | Exact DGP configurations | y = β₀ + β₁·x + ε; tested coefficient index = 1 (slope); β₀=0; k=2 regressors; n=300 observations per replication. DGP structures per `AC_42_DGP_INVENTORY.md` (IID, AR errors, persistent x, time-varying hetero, x-linked hetero, serial+hetero, heavy tails, structural breaks, overlapping H=5, dependence between hypotheses, combination, regime-dependent effect). |
| 3 | Replications & alpha | n_rep = 10,000 primary (frozen validation); α = 0.05 two-sided. |
| 4 | Estimands | Negative: Type I error = P(reject H₀ \| β₁=0). Positive: Power = P(reject H₀ \| β₁=effect). Estimand = regression slope coefficient (index 1), NOT mean(y). CI coverage = P(CI contains true β₁) against the actual true β₁ of the DGP. Direction of effect verified (sign of β̂₁ matches true sign). |
| 5 | Null & positive controls | Null: β₁=0 exactly (12 DGPs). Positive: β₁∈{0.10, 0.20, 0.40} (10 DGPs × 3). β₁=0.10 exploratory (report only, not required for detection). |
| 6 | Method set | 17 methods: hac_fixed_lag (lag=4), hac_andrews (Andrews bandwidth), hac_fixedb_kv (fixed-b b=0.1, KV crit, simulated at n=300), block_bootstrap (n_boot=2000, block_len=11), stationary_bootstrap (n_boot=2000, p=1/11), wild_bootstrap_rademacher (n_boot=2000), wild_bootstrap_mammen (n_boot=2000), permutation (n_perm=5000, exchangeability-gated), dependent_wild_bootstrap_rademacher (n_boot=2000, AR(1) weights), dependent_wild_bootstrap_mammen (n_boot=2000), dependent_wild_bootstrap_studentized_rademacher, dependent_wild_bootstrap_studentized_mammen, block_wild_bootstrap_rademacher, block_wild_bootstrap_mammen, subsampling_regression (block_len=11, studentized), hc_robust_hc0, hc_robust_hc1, hc_robust_hc3, hac_prewhiten. |
| 7 | Alpha & Type I error rule | α=0.05. Size-valid iff per-DGP rejection rate within MC CI [0.0457, 0.0543] at n_rep=10,000. No power interpreted on size-invalid cells. Per-DGP results govern; aggregates reference only (no pooling). |
| 8 | Monte Carlo CIs | Wald/binomial CI on rejection rates; Wilson CI where used; power CI = p ± 1.96·√(p(1−p)/n_rep); CI coverage MC CI vs nominal per DGP × method × conf level. |
| 9 | Replications & seeds | n_rep=10,000 per DGP×effect×method. Three seeds: development=2026112501, validation_A=2026112502 (primary), validation_B=2026112503 (confirmation). Seeds distinct from all Phase AB/AC seeds (1001, 20261122, 20261123, 2026112301, 2026112310, 2026112320, 20261124). Seed-collision rule halts execution. RNG: NumPy SeedSequence hierarchy, separate data vs resampling streams. |
| 10 | Power targets | power ≥ min_power at β₁=0.20 (medium) and β₁=0.40 (strong) WHERE size controlled (AC-1 satisfied). β₁=0.10 exploratory (report only, FNR reported, HIGH_FNR_RISK if >0.20). min_power = 0.80 for quantitative-primary designs (D-1, OWNER_DELEGATED_TO_EXECUTOR). |
| 11 | MDE | MDE@min_power reported per DGP × method (interpolated from effect grid, labeled interpolated); if no tested effect reaches target, MDE beyond tested range → design underpowered. |
| 12 | CI coverage criteria | Empirical CI coverage within MC CI of nominal (90/95/99) on size-valid (calibrated) DGPs with constant β₁. Computed for HAC AND bootstrap/wild-bootstrap/subsampling. Reported per DGP × method × conf level. Regime-switching DGPs (AC-P9) reported descriptively only; coverage acceptance not gated on them. Both Validation_A and Validation_B compute coverage. |
| 13 | Multiple-testing policy | Holm-Bonferroni (FWER, arbitrary dependence) for confirmatory primary family. Nominal α=0.05. Family: DGPs per method × effect size; family size = number of DGPs per effect size. BH (independence/PRDS) and BY (arbitrary dependence) computed and reported alongside raw. Adjusted non-rejections NOT treated as REJECTED/REFUTED. Applied only after size-validity gating (AC-1) and power gating. Adjusted-CI mapping: raw ci_upper used against preregistered MME (staging default). (D-8, OWNER_DELEGATED_TO_EXECUTOR) |
| 14 | Method capability criteria | Each method × DGP cell classified: VALIDATED / CONDITIONALLY_VALIDATED / SIZE_INVALID / LOW_POWER / INAPPLICABLE / UNVERIFIED. No method universal. Terminal decision only through size-valid method. If no validated method for a DGP structure → INCONCLUSIVE / METHOD_INAPPLICABLE, not REFUTED. Permitted application modes per method fixed (see §4). (D-5, APPROVED_BY_OWNER Option B, 25.11.2026) |
| 15 | Terminal-negative rule (REFUTED vs INCONCLUSIVE) | Not size-valid → METHOD_INAPPLICABLE. Underpowered or power not reported → INCONCLUSIVE. MME not preregistered → INCONCLUSIVE. Size-valid + powered + one-sided + CI_upper < MME → REFUTED. Size-valid + powered + CI_upper ≥ MME → INCONCLUSIVE. Two-sided / no usable CI bound → INCONCLUSIVE (equivalence framework, Owner-defined per D-3). Never rejects on p > 0.05 alone. Three levels: implementation / variant / mechanism; L1 does not auto-escalate to L3. (D-3, OWNER_DELEGATED_TO_EXECUTOR) |
| 16 | MME | `economic_minimum_meaningful_effect` preregistered per hypothesis or per mechanism class (D-2, OWNER_DELEGATED_TO_EXECUTOR), in same units as the slope estimand (β₁ units), recorded before trial start via `record_mme_preregistration()`; `record_trial()` never auto-assigns timestamp; chronology: MME strictly before trial start. Missing MME → INCONCLUSIVE. No numerical MME assigned autonomously. For synthetic AC DGPs, MME is fixed per DGP estimand (mathematical parameters, not real economic thresholds). |
| 17 | Conditions for successful AC | (a) Every negative-control DGP has ≥1 size-valid method — per D-5 condition 2, each of the 12 null DGPs must have ≥1 pre-determined, calibrated, size-valid method; (b) at least one size-valid method per DGP structure used for decisions; (c) power ≥ min_power at β₁=0.20 and β₁=0.40 on size-valid cells; (d) CI coverage within MC CI of nominal on calibrated constant-β₁ DGPs; (e) Validation B reproduces detection status of Validation A (divergences documented as seed-sensitivity); (f) `pass_primary = power >= min_power AND size_valid` (not size CI). |
| 18 | Early-stopping on implementation errors | Halt on: seed collision; source hash mismatch vs recorded manifest; stop file changed; PAUSED lifted; method returns NaN for >50% of replications on a DGP; crash without checkpoint. On halt: preserve results, save logs, record seed/config, verify SHA-256, confirm no duplicate instance. |
| 19 | Independent reproduction | Full source SHA-256 manifest recorded; per-DGP checkpointing; independent recomputation of aggregates from per-DGP files; Validation B as confirmation run; clean-room independent reproduction by separate reviewer/subagent. External pre-results timestamp on preregistration (Owner to arrange); independent re-verification by external auditor (different model provider). |

---

## 3. Permitted application modes per method (D-5, Option B)

| Method | Permitted DGP structures | Not permitted |
|--------|-------------------------|---------------|
| dependent_wild_bootstrap_rademacher/mammen | All 12 DGP structures (serial-dependence robust via AR(1) weights) | — |
| subsampling_regression (block_len=11, studentized) | All 12 DGP structures (valid under stationarity + weak dependence) | — |
| wild_bootstrap_rademacher/mammen | IID, heteroskedastic-only, heavy tails | Serial dependence, persistent predictor, combined |
| permutation | IID only (exchangeability) | All non-IID structures |
| hac_fixed_lag (lag=4) | IID, heteroskedastic-only | Serial dependence, persistent predictor, combined |
| hc_robust_hc0/hc1/hc3 | IID, heteroskedastic-only | Serial dependence |
| hac_prewhiten | Serial dependence (with pre-whitening) | — |
| dependent_wild_bootstrap_studentized_* | All 12 DGP structures | — |
| block_wild_bootstrap_* | Serial + heteroskedasticity | IID-only, heteroskedastic-only |
| hac_andrews | IID | Serial dependence, overlapping MA |
| hac_fixedb_kv | NOT permitted (KV critical value was simulated at n=500, applied to n=300; size-invalid everywhere) | All |

---

## 4. Fixation rule (binding)

After this preregistration is fixed (SHA-256 recorded), the following MUST NOT be changed before validation:

- DGP list and mathematical specifications
- Effect sizes {0.10, 0.20, 0.40}
- Sample sizes (n=300 primary), n_rep=10,000, α=0.05
- Seeds (development / validation_A / validation_B)
- Acceptance criteria (this section)
- Methods and parameters
- Multiple-testing policy
- Power target (min_power = 0.80 for quantitative-primary)
- MME values and timing
- CI coverage estimand definition

Any deviation during execution must be documented as a protocol violation in the execution log. Thresholds are NOT changed after viewing results.

---

## 5. Outputs to be preserved (frozen validation)

| Output | Description |
|--------|-------------|
| Per-DGP × effect-size results JSON | rejects, denominator, rate/power, FNR, MC CI, pass/fail vs criteria, size-distortion flag, applicable/inapplicable, method capability classification, size_valid |
| Aggregate results JSON | per-method combined rate, z-statistic, n_dgp_passing, n_dgp_inapplicable, n_dgp_size_valid (reference only; per-DGP governs) |
| CI coverage JSON | nominal vs empirical coverage per DGP × method × conf level (HAC + bootstrap + wild + subsampling); both validations |
| Multiple-testing JSON | Holm/BH/BY adjusted results per method × effect size (reported alongside raw; adjusted non-rejections not REFUTED) |
| MDE report | MDE@min_power per DGP × method (interpolated) |
| MME ledger entries | `economic_minimum_meaningful_effect` per hypothesis, with preregistration timestamp, entry hash, chain hash |
| Execution manifest JSON | source SHA-256, seeds, n_rep, n, alpha, versions, timestamps, stop conditions |
| Execution logs | start/end, seeds, per-DGP progress, deviations, flags, halt events |
| Seed manifest | all seeds and derivation; seed-collision checks |
| Source hash manifest | SHA-256 for dgp_ac.py, stats_ac.py, runner_ac.py (version-locked) |
| Frozen source snapshot | byte-identical copy at validation time |

Each result linked to a specific code version (SHA-256), DGP, effect size, method, seed.

---

## 6. Prohibited actions (during validation)

- No market data; no backtests; no forward-return regressions; no Protected Holdout; no Phase G.
- No parameter optimization after seeing results (lag, block length fixed in advance).
- No re-running the batch after seeing results.
- No changing acceptance criteria, effect sizes, DGPs, seeds, or thresholds after seeing results.
- No declaring detection without AC-1 (size) satisfied.
- No p-values for confirmatory inference until calibration independently reproduced.
- No merging of partial results from different runs/versions.
- No Python built-in `hash()` for seeds.
- No changes to stop files or Research Status.
- No confirmatory research without `can_run_confirmatory` + critic signoff APPROVED.

---

## 7. Owner decisions recorded

| Decision | Status | Date | Record |
|----------|--------|------|--------|
| D-5 | APPROVED_BY_OWNER — Option B (capability matrix with Full DGP Coverage + INCONCLUSIVE / METHOD_INAPPLICABLE fallback) | 25.11.2026 | `OWNER_DECISIONS_LOG.md` |
| D-1 | OWNER_DELEGATED_TO_EXECUTOR — min_power = 0.80 for quantitative-primary only | 25.11.2026 | `OWNER_DELEGATED_METHOD_POLICY.md` |
| D-2 | OWNER_DELEGATED_TO_EXECUTOR — MME per hypothesis/mechanism class, β₁ units, pre-trial | 25.11.2026 | `OWNER_DELEGATED_METHOD_POLICY.md` |
| D-3 | OWNER_DELEGATED_TO_EXECUTOR — REFUTED iff size-valid + powered + one-sided + CI_upper < MME | 25.11.2026 | `OWNER_DELEGATED_METHOD_POLICY.md` |
| D-8 | OWNER_DELEGATED_TO_EXECUTOR — Holm-Bonferroni FWER, α=0.05, family = DGPs per method×effect | 25.11.2026 | `OWNER_DELEGATED_METHOD_POLICY.md` |

---

## 8. SHA-256 manifest (code fixation)

Recorded at `AC/code/BASELINE_MANIFEST_v1.0.0.json` and in each validation manifest:

| File | SHA-256 |
|------|---------|
| dgp_ac.py | 13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03 |
| stats_ac.py | f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace |
| runner_ac.py | 2f7e1ee66429a76cf6b8be8acd03aea8c759e41a15986941cc486a5a48faa6da |

*End of AC_PREREGISTRATION_FINAL.md*
