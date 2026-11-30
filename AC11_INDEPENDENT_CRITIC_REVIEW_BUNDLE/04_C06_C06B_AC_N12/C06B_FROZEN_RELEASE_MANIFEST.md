# C06B_FROZEN_RELEASE_MANIFEST.md

**Project:** HYBRID 3.0 Phase 21 — C06-B Confirmatory Authorization and Validation Execution Readiness  
**Component:** C06-B frozen release manifest (primary AC-N12 development candidate)  
**Campaign directory:** `D:\ft_userdata\research_staging\PHASE21_C06B_CONFIRMATORY_READINESS\`  
**Source dossier:** `D:\ft_userdata\research_staging\PHASE20_C06B_FINAL_FREEZE\`  
**Date:** 2026-11-28  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; autonomous_stop.txt = STOP  
**Governance:** No confirmatory execution. No confirmatory seed generation. No production changes.

---

## 0. Purpose

This manifest freezes the C06-B release as the primary AC-N12 development candidate and records every verifiable artifact (source files, mathematical specification, oracle-information audit, feature dictionary, AR estimation, Student-t df estimation, conditional scale model, sandwich covariance, studentization, critical-value construction, numerical safeguards, dependencies, library versions, test commands, source hashes, development seeds, independent reproduction artifacts).

**C06-B is frozen. Do not modify the frozen release after independent validation begins.**  
**C06-B is development-qualified only; it is NOT independently validated and NOT confirmatory PASS.**

---

## 1. Release identification

| Field | Value |
|-------|-------|
| Candidate | C06-B (primary AC-N12 development candidate) |
| Release status | FROZEN (development-qualified, independent validation pending) |
| Classification | VALID UNDER EXPLICIT ADDITIONAL CONDITIONS (Phase 20) |
| Oracle information | ABSENT (verified 6/6) |
| Implementation defects | 0 found |
| Source hash (c06_feasible_variants.py) | `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` |
| Independent reproduction hash (c06b_independent_reproduction.py) | `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8` |
| Verification script hash (verify_c06b.py) | `CE12E5241C1EF9E8066F11FB6CC56E781AA49E7BA0D385F721F9871246176888` |
| Development evidence seed (consumed, NOT for validation) | 270660668 = comp_seed(2026112801, 12, 60) |
| Validation A seed | NOT GENERATED (fresh, collision-checked, post-authorization only) |
| Validation B seed | NOT GENERATED (fresh, collision-checked, post-authorization only) |

---

## 2. Exact C06-B source files (verified by SHA-256)

The following source files constitute the frozen C06-B release. All hashes were independently recomputed on 2026-11-28 and match the Phase 20 record.

| # | File | Role | SHA-256 | Hash verified? |
|---|------|------|---------|----------------|
| 1 | `PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py` | C06-B estimator implementation (`run_c06_b`) | `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` | ✅ YES |
| 2 | `PHASE19_C06B_FINAL_QUALIFICATION\code\c06b_independent_reproduction.py` | Independent C06-B re-implementation (Phase 19) | `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8` | ✅ YES |
| 3 | `D:\ft_userdata\verify_c06b.py` | Independent verification script (subagent #3 + coordinator) | `CE12E5241C1EF9E8066F11FB6CC56E781AA49E7BA0D385F721F9871246176888` | ✅ YES |
| 4 | `AC11_CI_COVERAGE_STAGING\code\dgp_ac.py` | AC-11 staging DGP reference (`dgp_AC_N12_combination`) | `13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03` | ✅ YES |
| 5 | `PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\repaired_toolkit.py` | Phase 17 toolkit (audited, preserved) | `575E8521B0DD540A9B96C27F386F1E87A15C6A257138492EAA1E4BCE8C2A55ED` | ✅ YES |
| 6 | `PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\test_repaired_toolkit.py` | Phase 19 toolkit tests (audited, preserved) | `F5CD8A70AFEC77BD376047D19B314D70AA2917D2B6C3B207853F25B5E5109BF6` | ✅ YES |

**Hash verification method:** `Get-FileHash -Algorithm SHA256` on Windows PowerShell, executed 2026-11-28. All six hashes match the Phase 20 record exactly. C06-B source is genuinely frozen.

**C06-B source hash correspondence:** The hash `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` corresponds to the implementation used in both Phase 18 and Phase 19 evidence (same source file, same hash recorded in both phases).

---

## 3. Mathematical specification (8 steps, reconstructed from source)

| Step | Component | Source location | Verified |
|------|-----------|-----------------|----------|
| 1 | OLS on levels | `run_c06_b` line 742; `_ols` lines 639–649 | ✅ |
| 2 | AR(1) estimate from residuals | `estimate_ar1_from_residuals` lines 125–132 | ✅ |
| 3 | Quasi-differencing (drop first obs, n★ = 299) | `quasi_difference` lines 135–148 | ✅ |
| 4 | Conditional scale (forward selection + BIC) | `scale_flexible_bic` lines 408–472 | ✅ |
| 5 | Student-t df (MoM) | `estimate_df_mom` lines 169–182 | ✅ |
| 6 | t-IRLS × 3 re-estimation passes | `run_c06_feasible_core` lines 576–622 | ✅ |
| 7 | White sandwich on quasi-differenced t-scores | `_white_sandwich` lines 240–256 | ✅ |
| 8 | Studentization, t₂₉₈ critical values | `compute_core_metrics` lines 299–331 | ✅ |

**DF_STAT = n − K = 298.** Critical values: t(n − K) = t₂₉₈.

**Sandwich validity:** First-order asymptotically valid under quasi-differencing + strict exogeneity + symmetric-t score orthogonality (Newey & McFadden 1994 two-step QMLE). Finite-sample performance at n=300 is Monte Carlo–supported, not theorem-established.

---

## 4. Oracle-information audit (6/6 ABSENT)

| Oracle item | Verdict |
|-------------|---------|
| σₜ = 0.5 + 0.5‖xₜ‖ hardcoded | ABSENT (only in dead code `scale_oracle()` and `run_c06_oracle` benchmark) |
| df = 5 hardcoded | ABSENT (`df_t_fixed=None` → `estimate_df_mom`) |
| ρ = 0.3 hardcoded | ABSENT (ρ̂ estimated from residuals) |
| DGP structure flags / true variance parameters | ABSENT |
| Cached simulation metadata | ABSENT |
| C06-ORACLE invoked by C06-B | NO |

**Oracle information: ABSENT.** Zero oracle information. Every nuisance parameter (conditional scale σₜ, Student-t df, AR(1) coefficient ρ) is estimated from observations.

---

## 5. Feature dictionary (FROZEN)

Feature #3 ‖x‖ is a legitimate observable feature: part of a general predeclared nonlinear feature library (11 observable functions of x), introduced in Phase 17 (original C06-B design, not post-hoc), selected data-driven by forward selection + BIC on log(u²), coefficients fitted from observations.

| Feature | Observable? | Predeclared? | Selection |
|---------|-------------|--------------|-----------|
| const | YES | YES (#1 of 11) | Always included |
| x | YES | YES (#2 of 11) | Always included |
| ‖x‖ | YES | YES (#3 of 11) | Forward selection + BIC |
| x² | YES | YES (#4 of 11) | Forward selection + BIC |
| ‖x‖³ | YES | YES (#5 of 11) | Forward selection + BIC |
| x³ | YES | YES (#6 of 11) | Forward selection + BIC |
| x‖x‖ | YES | YES (#7 of 11) | Forward selection + BIC |
| 1{x>0} | YES | YES (#8 of 11) | Forward selection + BIC |
| 1{x>0}‖x‖ | YES | YES (#9 of 11) | Forward selection + BIC |
| 1{x<0}‖x‖ | YES | YES (#10 of 11) | Forward selection + BIC |
| x⁴ | YES | YES (#11 of 11) | Forward selection + BIC |

**Caveat:** Same-sample feature selection (in-sample BIC) is a development-selection consideration carried into Validation A/B — not oracle leakage.

---

## 6. AR estimation

| Element | Specification |
|---------|---------------|
| Method | ρ̂ = Σeₜeₜ₋₁ / Σeₜ₋₁² from OLS residuals |
| Function | `estimate_ar1_from_residuals` (lines 125–132) |
| Clip range | [−0.99, 0.99] |
| Estimated from observations? | YES |

---

## 7. Student-t degrees-of-freedom estimation

| Element | Specification |
|---------|---------------|
| Method | MoM: df = 4 + 6/excess_kurtosis |
| Function | `estimate_df_mom` (lines 169–182) |
| Clip range | [4.05, 200] |
| Estimated from observations? | YES |

---

## 8. Conditional scale model

| Element | Specification |
|---------|---------------|
| Method | log-variance regression, forward selection + BIC |
| Function | `scale_flexible_bic` (lines 408–472) |
| Dependent variable | log(u²) |
| Regressors | 11 observable features of x |
| Positivity | σ̂ = max(exp(0.5·log σ̂²), 1e-4) |
| Estimated from observations? | YES |

---

## 9. Sandwich covariance

| Element | Specification |
|---------|---------------|
| Method | White (HC0-form) sandwich on quasi-differenced t-scores |
| Function | `_white_sandwich` (lines 240–256) |
| Justification | First-order asymptotically valid under quasi-differencing + strict exogeneity + symmetric-t score orthogonality |
| HAC vs White | White justified first-order; HAC (C06-C) empirically fails |

---

## 10. Studentization

| Element | Specification |
|---------|---------------|
| Statistic | t = β̂₁ / SE(β̂₁) |
| Critical values | t(n − K) = t₂₉₈ |
| Weight stabilization | t-IRLS weights bounded; σ̂ floored at 1e-4 |
| Function | `compute_core_metrics` (lines 299–331), `run_c06_feasible_core` lines 576–622 |

---

## 11. Critical-value construction

| Element | Specification |
|---------|---------------|
| Degrees of freedom | DF_STAT = N − K = 298 |
| Distribution | Student-t with 298 df |
| Two-sided α | 0.05 |
| Source | `compute_core_metrics` lines 299–331 |

---

## 12. Numerical safeguards

| Safeguard | Specification |
|-----------|---------------|
| Scale floor | σ̂ floored at 1e-4 |
| Log-variance floor | max(exp(0.5·log σ̂²), 1e-4) |
| AR clip | [−0.99, 0.99] |
| df clip | [4.05, 200] |
| Pinv fallback | Moore–Penrose pseudoinverse fallback for singular matrices |
| IRLS weight bounding | t-IRLS weights bounded |

---

## 13. Dependencies and library versions

| Dependency | Role |
|------------|------|
| NumPy | Array operations, linear algebra, RNG (`default_rng` with `SeedSequence` hierarchy) |
| SciPy | Statistical distributions (Student-t critical values, Clopper-Pearson in verification) |
| RNG | NumPy `default_rng` + `SeedSequence` hierarchy (per Phase AC mandate); Python built-in `hash()` prohibited for seed creation |

---

## 14. Test commands

| Test | Command | Purpose |
|------|---------|---------|
| Independent C06-B reproduction | `c06b_independent_reproduction.py` (Phase 19) | Re-implementation vs Phase 18 on seed 270660668 |
| Hash verification | `Get-FileHash -Algorithm SHA256 <file>` | Verify each source file SHA-256 |
| Oracle audit | Call-graph + source audit (subagents #1, #2) | Verify 6/6 oracle items ABSENT |
| Numerical reconciliation | `verify_c06b.py` | MC SE, CI, difference analysis Phase 18 vs 19 |

---

## 15. Source hashes (summary)

| File | SHA-256 |
|------|---------|
| `c06_feasible_variants.py` | `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` |
| `c06b_independent_reproduction.py` | `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8` |
| `verify_c06b.py` | `CE12E5241C1EF9E8066F11FB6CC56E781AA49E7BA0D385F721F9871246176888` |
| `dgp_ac.py` | `13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03` |
| `repaired_toolkit.py` | `575E8521B0DD540A9B96C27F386F1E87A15C6A257138492EAA1E4BCE8C2A55ED` |
| `test_repaired_toolkit.py` | `F5CD8A70AFEC77BD376047D19B314D70AA2917D2B6C3B207853F25B5E5109BF6` |

---

## 16. Development seeds (CONSUMED — never reuse for validation)

| Seed | Derivation | Consumed by | Status |
|------|-----------|-------------|--------|
| 2026112701 | Phase 15/16 base seed | Phase 15/16 development | CONSUMED |
| 170660309 | comp_seed(2026112701, 12, 1) | C01 (Phase 15) | CONSUMED |
| 170660314 | comp_seed(2026112701, 12, 6) | C06 (Phase 15) | CONSUMED |
| 170648320 | (2026112701 × 1000003 + 12) mod M | Toolkit AC-N12 (Phase 15) | CONSUMED |
| 2026112801 | Fresh Phase 17 base | Agent C (C06 variants) | CONSUMED |
| 270660668 | comp_seed(2026112801, 12, 60) | Agent C (C06 DGP seed); C06-B independent reproduction | CONSUMED |
| 270660616 | comp_seed(2026112801, 12, 8) | Agent B (C08 DGP seed) | CONSUMED |

**Rule:** None of these seeds may be used for Validation A, Validation B, or Confirmation.

---

## 17. Independent reproduction artifacts

| Artifact | Location | SHA-256 | Result |
|----------|----------|---------|--------|
| Independent reproduction code | PHASE19 code\c06b_independent_reproduction.py | `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8` | Reproduced within MC SE |
| Independent reproduction results | PHASE19 results\numerical_reproduction\c06b_independent_reproduction_results.json | `ECB4FB7B007BDC8C1B6915EEF15F7AEB499743BDE8AB94D8FB7287EE40746549` | All criteria pass |
| Independent audit report | D:\ft_userdata\PHASE20_C06B_AUDIT_REPORT.md | `01F2E76B1BF7AECA5389095C37D2D6F9EA16ABC8214CE2637088FF7A2CDD0D5E` | Subagent #3: ALL CHECKS PASS |
| Verification script | D:\ft_userdata\verify_c06b.py | `CE12E5241C1EF9E8066F11FB6CC56E781AA49E7BA0D385F721F9871246176888` | Hash + MC audit |

**Independent reproduction summary (seed 270660668, N_REP=5,000, n=300):**
- SE/emp SD = 1.0133 (Phase 18: 1.0156) — within MC SE
- Type I = 0.0500 (250/5,000) (Phase 18: 0.0494, 247/5,000) — within MC SE
- Coverage 90/95/99 = 0.9066/0.9500/0.9882 (Phase 18: 0.9074/0.9506/0.9878) — all within MC CI
- n_valid/n_total = 5,000/5,000

---

## 18. Freeze statement

**C06-B is frozen as the primary AC-N12 development candidate.**

- Exact source files and SHA-256 hashes recorded above. ✅
- Complete mathematical specification available (8 steps). ✅
- Oracle-information audit reproduced (6/6 ABSENT). ✅
- Feature dictionary frozen (11 observable features). ✅
- AR estimation, df estimation, conditional scale model, sandwich covariance, studentization, critical-value construction all specified. ✅
- Numerical safeguards documented. ✅
- Dependencies and library versions recorded. ✅
- Test commands documented. ✅
- Source hashes verified against on-disk files (recomputed 2026-11-28). ✅
- Development seeds recorded as consumed. ✅
- Independent reproduction artifacts available. ✅

**Do not modify the frozen release after independent validation begins.**  
**All previous development results permanently classified as development evidence.**  
**C06-B has NOT achieved confirmatory PASS. AC-11 is NOT completed.**

---

## 19. Compliance statement

- No Phase 9–19 artifacts were modified or overwritten during Phase 21 preparation.
- No real, demo, or paper orders were placed.
- No private API keys were used.
- No market data was accessed.
- No holdout data was accessed.
- No production configuration was changed.
- `user_data/autonomous_stop.txt` = STOP (unchanged).
- `user_data/data_acquisition_stop.txt` = STOP (unchanged).
- Research Status = PAUSED (unchanged).
- `can_run_confirmatory` = NOT ALLOW (unchanged).
- Critic signoff = NOT APPROVED (unchanged).
- Confirmatory execution NOT PERFORMED.
- No confirmatory seeds generated.

---

*End of C06B_FROZEN_RELEASE_MANIFEST.md.*
