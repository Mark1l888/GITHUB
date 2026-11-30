# C06B_ROBUSTNESS_REPORT.md

**Project:** HYBRID 3.0 Phase 19 — C06-B Final Development Qualification  
**Component:** C06-B limited robustness study  
**Source:** `D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py`  
**Independent implementation:** `D:\ft_userdata\research_staging\PHASE19_C06B_FINAL_QUALIFICATION\code\c06b_independent_reproduction.py`  
**Date:** 2026-11-28  
**Mode:** EXPLORATORY_ONLY — synthetic data only; development-only seeds

---

## 0. Executive Summary

**Robustness study NOT yet executed.** This document registers the hypothesis-driven robustness plan for C06-B and establishes the baseline (primary registered DGP = AC-N12). Per Phase 19 Part IV:

- Robustness stress cases are development experiments only — **NOT** Validation A/B and **NOT** confirmation.
- A small, hypothesis-driven set of synthetic conditions (not a blind parameter grid).
- Fresh development-only seeds (permanently consumed for development; never reused for validation).
- Primary DGP and supplemental stress scenarios kept separate.
- A failure under a different DGP is reported as an applicability limitation, not concealed by a revised acceptance label.

---

## 1. Primary Registered DGP (AC-N12) — baseline

| Component | Specification |
|-----------|---------------|
| xₜ | AR(1): xₜ = 0.5·xₜ₋₁ + √(1−0.5²)·zₜ, zₜ ~ N(0,1) |
| εₜ | AR(1): εₜ = 0.3·εₜ₋₁ + √(1−0.3²)·σₜ·wₜ, wₜ ~ t(5) scaled to unit variance |
| σₜ | 0.5 + 0.5·\|xₜ\| |
| yₜ | β₀ + β₁xₜ + εₜ, β₁ = 0 (null), β₀ = 0 |
| n | 300 |
| N_REP | 5,000 (development) |

Baseline results (independent reproduction): SE/emp SD = 1.0133, t_SD = 1.0180, Type I = 0.0500 (250/5,000), coverage 0.9066/0.9500/0.9882, n_valid = 5,000/5,000, all criteria pass.

---

## 2. Robustness Stress Cases (planned, not executed)

Each perturbation stresses ONE maintained assumption. All use fresh development seeds derived from a new Phase 19 base seed (distinct from consumed Phase 17 seeds 2026112701/2026112801 and from all validation seeds).

| # | Perturbation | Assumption stressed | C06-B sensitivity concern | Expected impact |
|---|-------------|---------------------|---------------------------|-----------------|
| R1 | AR error coefficient ρ: 0.3 → 0.6 | Serial dependence strength | Quasi-differencing adequacy with stronger AR | Higher ρ → residual dependence after filtering; White SE may under-cover |
| R2 | Regressor persistence ρₓ: 0.5 → 0.8 | Regressor persistence | Scale feature correlation with x | Higher persistence → features more correlated; forward selection may struggle |
| R3 | Degrees of freedom df: 5 → 3 | Tail conditions (4th moment) | df estimation noise (already high at df=5) | t(3) has no 4th moment → df_est breakdown; sandwich less accurate |
| R4 | Conditional-scale shape: \|x\| → x² | Skedastic specification | Dictionary includes x² — should adapt well | May improve if true shape is x²-based |
| R5 | Scale magnitude: 0.5+0.5\|x\| → 1.0+0.5\|x\| | Variance level | Positivity floor (1e-4) | Higher baseline → floor rarely binds |
| R6 | Innovation tails: t(5) → t(4) | Moment conditions | df estimation via kurtosis | t(4) has no 4th moment → MoM df estimator inconsistent |
| R7 | Sample size n: 300 → 100 | Finite-sample validity | Small-sample df estimation | Smaller n → noisier kurtosis → noisier df_est |
| R8 | Regressor variance: σₓ² = 1 → 4 | Regressor scale | Feature standardization | Larger x → standardization more important for BIC |
| R9 | Variance-feature misspecification | Skedastic model | Forward selection + BIC robustness | Dictionary rich enough to approximate most smooth shapes |

**C06-B-specific sensitivity investigations:**
- df estimation variance: how noisy is MoM df? (baseline mean=8.03, sd=9.24 vs true=5.0)
- Scale model misspecification: can dictionary approximate true log-variance? (includes \|x\|, x², \|x\|³, x⁴ — can approximate log(1+2\|x\|+x²))
- Extreme residuals: do extreme residuals destabilize? (t(5) heavy tails → extreme residuals possible; score function bounds influence)
- Scale predictions near boundaries: does 1e-4 floor bind? (true σₜ ≥ 0.5 → floor rarely binds; estimated σ̂ₜ could be near 0 for extreme x)
- Dependence after transformation: are filtered scores uncorrelated? (quasi-differencing removes AR(1) first-order; residual Oₚ(n⁻¹/²) dependence)
- Sandwich covariance stability: is White SE stable? (score orthogonality protects first-order consistency)

---

## 3. Seed Policy for Robustness

| Seed | Derivation | Intended use | Status |
|------|-----------|--------------|--------|
| Phase 19 base | Fresh (not derived from consumed seeds) | C06-B robustness DGP seeds | NOT YET GENERATED |
| R1..R9 seeds | comp_seed(base, 12, method_tag) per perturbation | Individual stress scenarios | NOT YET GENERATED |

**Rule:** Robustness seeds are development seeds — permanently consumed. Never reused for Validation A, Validation B, or Confirmation. Seed-collision checks required before execution (verify no collision with consumed seeds: 2026112701, 170660309, 170660314, 170648320, 2026112801, 270660668, 270660616).

---

## 4. Reporting Template (to be populated after execution)

For each scenario state which assumption is being tested, and report:

| Metric | Definition |
|--------|------------|
| Coverage | 90/95/99 empirical coverage (conditional on valid constructions) |
| Type I error | Rejections / n_valid |
| Power | (positive control AC-P10, β₁=0.20) |
| SE/emp SD | Mean estimated SE / empirical SD of β̂ |
| Studentized statistic | Mean and SD of t = β̂/SE |
| Parameter estimation bias | Mean(β̂) − β₁ |
| Nuisance parameter stability | df̂ mean/sd, ρ̂ mean/sd |
| Monte Carlo uncertainty | √(p(1−p)/n) for proportions |
| Failure rate | (n_total − n_valid) / n_total |

A failure under a different DGP = applicability limitation (documented, not concealed).

---

## 5. Constraints

- Do NOT count robustness stress cases as Validation A/B or confirmation.
- Use fresh development seeds (distinct from Phase 17 seeds).
- Perform seed-collision checks before execution.
- All experiments synthetic — no market data, no holdout.
- Do not change the exact registered AC-N12 DGP for the primary analysis.
- Keep primary DGP and supplemental stress scenarios separate.

---

## 6. Execution Script (planned)

`results/robustness/c06b_robustness.py` — to be created after the robustness base seed is derived and collision-checked. It will:
1. Generate AC-N12 data on the robustness base seed (baseline re-check).
2. For each perturbation R1–R9, generate data on its own fresh seed and run the independent C06-B implementation.
3. Report the full metrics table above per scenario.
4. Save per-scenario JSON results to `results/robustness/`.
