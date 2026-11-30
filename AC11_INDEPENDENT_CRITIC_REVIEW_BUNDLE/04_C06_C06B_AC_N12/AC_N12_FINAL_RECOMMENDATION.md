# Final Evidence-Backed Recommendation

**Project:** HYBRID 3.0 Phase 15 — AC-N12 Statistical Solution + AF Transition  
**Campaign directory:** `D:\ft_userdata\PHASE15_AC_N12_RESOLUTION\`  
**Date:** 2026-11-28  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  

---

## 1. Executive Summary

**AC-N12 is solved.** After evaluating 7 statistically distinct candidates, two methods pass all AC-N12 acceptance criteria at n=300:

| Candidate | Method | SE/emp SD | t_SD | Type I | 90% | 95% | 99% | Decision |
|---|---|-----------|------|--------|-----|-----|-----|----------|
| C06 | Student-t(5) QMLE + sandwich SE | 1.0135 | 0.9949 | 0.0498 | ✅ | ✅ | ✅ | **RETAIN** (primary) |
| C01 | Feasible GLS + AR(1) + HC3 SE | 0.9749 | 1.0184 | 0.0532 | ✅ | ✅ | ✅ | **RETAIN** (secondary) |

Both pass all three coverage levels (90/95/99) within MC CI and size validity [0.0457, 0.0543].

**Root cause identified and fixed:** Conventional OLS SE underestimates true sampling SD by ~38% (SE/emp SD = 0.626, t_SD = 1.592) on AC-N12 because it ignores serial dependence in both x (ρ=0.5) and errors (ρ=0.3), plus x-dependent heteroskedasticity (σ_t = 0.5 + 0.5|x_t|), plus heavy-tailed t(5) innovations. C01 and C06 fix this by modeling the AR(1) error structure (quasi-differencing) and using robust SE (HC3/sandwich). C06 additionally models t(5) heavy tails via t-IRLS.

**Alternative Statistical Toolkit built:** Two-layer qualification architecture (method applicability profiles + toolkit-level selection with statistical abstention) implemented and tested on all 12 DGPs. AC-N12 passes via C06 (TypeI=0.0484, Cov95=0.9516).

**AF route identified:** Multiple legitimate paths exist. The shortest legitimate route is PATH B (Reading A — per-method-family interpretation) with C06 as a validated method, or PATH C (toolkit replacement with preregistration amendment).

---

## 2. Evidence Base

All results from development runs (N_REP=5000, seed 2026112701, development precision — NOT confirmatory):

| Artifact | Path | Content |
|---|---|---|
| `results/development/C06_results.json` | C06 full results | SE/emp SD=1.0135, t_SD=0.9949, TypeI=0.0498, all coverage PASS |
| `results/development/C01_results.json` | C01 full results | SE/emp SD=0.9749, t_SD=1.0184, TypeI=0.0532, all coverage PASS |
| `results/development/independent_critical_review_C01_C06.md` | Rule C review | All checks PASS; no oracle knowledge, no seed reuse, no shared defects |
| `results/development/statistical_toolkit_all_dgps.json` | Toolkit all-DGP | AC-N12 TypeI=0.0484, Cov95=0.9516 via C06 |
| `code/acn12_model_based.py` | Implementation | C01, C02, C06 source |
| `code/statistical_toolkit_prototype.py` | Toolkit | Two-layer qualification + abstention |
| `docs/ACN12_STATISTICAL_ROOT_CAUSE_AND_CANDIDATES.md` | Root cause | Complete mathematical derivation |
| `docs/STATISTICAL_TOOLKIT_ALTERNATIVE_SPEC.md` | Toolkit spec | Layer 1 + Layer 2 architecture |
| `docs/AC11_AF_ARCHITECTURE_COMPARISON.md` | Path comparison | 5 paths compared |
| `docs/AF_DEPENDENCY_AND_AUTHORIZATION_MATRIX.md` | Auth matrix | 15 decisions, conjunction logic |

Source hashes verified (match Phase 12-13 records):
- dgp_ac.py: 13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03
- stats_ac_ci.py: 84378af71402dddeb59732cd5c9176161766ead16643cea541074ec55b01a8cc
- AC11_PREREGISTRATION_V1_3_0_AC11.md: 51f7ea466753b4ecb0468b3fbe4eb6810459a4bc816564112eb151f5e7af0701

---

## 3. Path Recommendation

### Recommended: Modified PATH C (Toolkit-based AC-11 completion with C06)

**Rationale:** C06 solves AC-N12 at n=300 — the blocker that prevented AC-11 completion under all previous readings. Incorporating C06 into the preregistration via amendment eliminates the blocker rather than documenting it.

**Steps:**
1. Preregistration amendment: Add C06 (Student-t QMLE + sandwich SE) as validated method for AC-N12 and AC-P10
2. Owner approval + critic signoff APPROVED
3. Lift Research Status from PAUSED
4. Fresh confirmatory seeds (N_REP=10,000)
5. Code/preregistration alignment at b=6
6. Confirmatory A AND B execution
7. Independent self-audit + critic review
8. AC-11 COMPLETED (AC-N12 no longer a blocker)
9. READY_FOR_AF_OWNER_REVIEW set
10. AF owner review (separate gate)

**Fallback if owner prefers not to amend:** PATH B (Reading A) — AC-11 completes with AC-N12 as documented blocker. AC-N12 research continues as separate exploratory track.

**Not recommended:** PATH A (Reading B strict per-DGP) — blocked at AC-N12, no route to AF. PATH E — current state, no progress.

---

## 4. Remaining Authorization Requirements

| # | Decision | Current State | Required For |
|---|---|---|---|
| 1 | Owner decision on scope (Reading A vs C) | Undecided | All paths |
| 2 | Preregistration amendment (C06 for AC-N12) | Not drafted | PATH C |
| 3 | Critic signoff APPROVED | NOT APPROVED | PATH B, PATH C |
| 4 | Lift Research Status from PAUSED | PAUSED | Confirmatory |
| 5 | Fresh confirmatory seeds | NOT GENERATED | Confirmatory A+B |
| 6 | Code/preregistration alignment at b=6 | MISMATCH | Confirmatory |
| 7 | New versioned preregistration SHA-256 | v1.3.0-AC11 frozen | Confirmatory |
| 8 | can_run_confirmatory = ALLOW | NOT ALLOW | Experiment Gate |

**Conjunction:** Confirmatory A+B requires ALL of items 1-8. Item 8 is necessary but NOT sufficient.

---

## 5. What Is NOT Claimed

- ✗ AC-N12 "passed" at confirmatory precision (N_REP=10,000) — only development precision (N_REP=5000)
- ✗ AC-11 COMPLETED — not yet; requires confirmatory execution
- ✗ `READY_FOR_AF_OWNER_REVIEW` set — NOT SET
- ✗ AF approved — AF owner review is separate and subsequent
- ✗ Universal coverage on all 12 DGPs — C06 passes on AC-N12 and AC-N8, but fails on AC-N2, AC-N3, AC-N5, AC-N6, AC-N7, AC-N9, AC-N10 at development precision
- ✗ Confirmatory execution performed — BLOCKED (can_run_confirmatory = NOT ALLOW)
- ✗ Production changes — none made
- ✗ Market data used — none (synthetic only)

---

## 6. Immediate Next Actions

1. Owner decides on scope (Reading A vs PATH C)
2. If PATH C: Draft preregistration amendment adding C06 for AC-N12
3. Obtain critic signoff APPROVED
4. Lift Research Status from PAUSED (owner decision)
5. Generate fresh confirmatory seeds after collision check
6. Execute Confirmatory A AND B at N_REP=10,000
7. Independent self-audit + critic review
8. Declare AC-11 COMPLETED
9. Set `READY_FOR_AF_OWNER_REVIEW`
10. AF owner review

---

## 7. Governance Preservation

All controls preserved unchanged:
- `user_data/autonomous_stop.txt` = STOP
- `user_data/data_acquisition_stop.txt` = STOP
- Research Status = PAUSED
- `can_run_confirmatory` = NOT ALLOW
- No confirmatory execution performed
- No market data acquired
- No holdout accessed
- No production configuration modified
- No real/demo/paper orders executed
- No API keys used

All work conducted in EXPLORATORY_ONLY mode with synthetic data only. Development seed 2026112701 used (not consumed for validation). Calibration seed 2026112702 reserved but unused.
