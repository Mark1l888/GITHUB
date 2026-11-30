# AC-11 / AF Architecture Comparison

**Project:** HYBRID 3.0 Phase 15 — AF Transition  
**Campaign directory:** `D:\ft_userdata\PHASE15_AC_N12_RESOLUTION\`  
**Date:** 2026-11-28  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  

---

## 1. Context

AC-N12 (combined serial dependence + heteroskedasticity + heavy tails) has been resolved by C06 (Student-t QMLE + sandwich SE) at n=300. All acceptance criteria pass at development precision (N_REP=5000). The question is now: what is the legitimate route from AC-11 completion to `READY_FOR_AF_OWNER_REVIEW`?

Source: Phase 14 decision package (`PHASE14_FINAL_OWNER_DECISION.md`) — Reading A vs Reading B tension, three scenarios, 12 owner decisions.

---

## 2. Five Paths Compared

| Dimension | PATH A — Complete original AC-11 | PATH B — Authorized AC-11 interpretation | PATH C — Replace/supplement AC-11 | PATH D — Decouple AC-11 from AF | PATH E — No authorized route |
|---|---|---|---|---|---|
| **Basis** | Reading B (strict per-DGP) | Reading A (per-method-family, v1.3.0-AC11) | New two-layer toolkit | AF proceeds with documented limitations | No route exists |
| **AC-N12 status** | Must pass CI coverage (blocked) | Documented blocker, excluded from CI | Solved via C06 (toolkit) | Documented limitation, abstention | Unresolved |
| **AC-11 completion** | Blocked at AC-N12 | Conditional (per-family) | Via toolkit qualification | Via AF with restrictions | Not possible |
| **Statistical guarantee** | Universal CI coverage on all 12 DGPs | Method-family-scoped coverage | Toolkit-scoped validity | Restricted scope + abstention | None |
| **Governance changes** | None | v1.4.0-AC11 approval | Preregistration amendment | AF gate modification | N/A |
| **Confirmatory required** | Yes (A+B) | Yes (A+B) | Yes (toolkit validation) | No (development only) | N/A |
| **Owner decisions** | 12 decisions (Phase 14 §7) | 12 decisions + toolkit approval | Amendment + critic signoff | AF gate change | N/A |
| **AC-N12 solved?** | No | No | **Yes (C06)** | No (documented) | No |
| **Route to AF** | Blocked | Conditional (Reading A) | Via toolkit + AF approval | Via AF with restrictions | None |

---

## 3. Path A — Complete Original AC-11 (Reading B)

**Basis:** Strict per-DGP reading of v1.1.0-FIXED §12/§17(d): CI coverage required "on all size-valid DGPs with constant β₁."

**AC-N12:** Size-valid via subsampling (per D-5 matrix), so CI coverage required. No CI method passes → formal acceptance failure.

**Outcome:** AC-11 = NOT READY. Blocked at AC-N12. No route to AF under current conditions.

**Verdict:** Not viable without amendment.

---

## 4. Path B — Authorized AC-11 Interpretation (Reading A)

**Basis:** v1.3.0-AC11 (active) per-method-family reading (§7 item 7, §12 item 7): HAC AND bootstrap AND wild-bootstrap each need ≥1 passing method×DGP combination. AC-N12 documented as genuine blocker (§5.3).

**AC-N12:** Documented blocker, excluded from CI coverage computation. Remains for Type I/size and power.

**Requirements (Phase 14 §4.10):**
1. Owner approves v1.4.0-AC11 (or accepts Reading A scope)
2. Critic signoff APPROVED
3. Research Status lifted from PAUSED
4. Fresh confirmatory seeds generated + collision-checked
5. Code/preregistration aligned at b=6
6. New versioned preregistration SHA-256 fixed
7. can_run_confirmatory = ALLOW (Experiment Gate all 8 checks)
8. Confirmatory A AND B complete
9. Independent self-audit + critic review
10. AC-11 COMPLETED (with AC-N12 documented blocker)
11. READY_FOR_AF_OWNER_REVIEW set
12. AF owner review (separate gate)

**Guarantees provided:** CI coverage validity for each method family (≥1 passing method×DGP); AC-1 size validity (12/12); AC-2/4/5 power; AC-10 confirmation.

**Guarantees NOT provided:** Universal CI coverage on all 12 DGPs; AC-N12 CI coverage validity; claim that AC-N12 is solved.

**Verdict:** Viable conditionally. AC-N12 remains NOT READY for CI coverage.

---

## 5. Path C — Replace or Supplement AC-11 (Two-Layer Toolkit)

**Basis:** New qualification architecture (GATE_4): Layer 1 method applicability profiles + Layer 2 toolkit-level qualification with statistical abstention.

**AC-N12:** Solved via C06 (Student-t QMLE + sandwich SE) — passes all acceptance criteria at n=300.

**Requirements:**
1. Preregistration amendment (owner approval + critic signoff APPROVED)
2. New acceptance architecture (method-specific validity + abstention)
3. Toolkit validation over all 12 DGPs (without DGP-label leakage)
4. Confirmatory execution on accepted scope
5. AF owner review

**Guarantees provided:** Method-specific validity; statistical abstention when no method valid; transparent decision provenance; AC-N12 solved.

**Guarantees NOT provided:** Universal coverage with any single method; coverage on DGPs where no method passes (abstention instead).

**Verdict:** Viable but requires preregistration amendment + new confirmatory evidence.

---

## 6. Path D — Decouple AC-11 from AF

**Basis:** AF owner review proceeds with AC-11 having documented limitations; AC-N12 remains unresolved.

**Requirements:**
1. AF requirements permit controlled progression with documented limitations
2. AC-N12 limitation disclosed in AF reporting
3. Compensating controls (abstention, restricted scope)
4. Owner approval for AF gate modification

**Verdict:** Viable only if AF requirements permit. AC-11 approval does NOT automatically approve AF (separate gate).

---

## 7. Path E — No Authorized Route

**Basis:** No owner decision, no critic signoff, no confirmatory authorization.

**Verdict:** Current state. AC-11 NOT COMPLETED. `READY_FOR_AF_OWNER_REVIEW` NOT SET.

---

## 8. Recommendation on Architecture

Given that **C06 solves AC-N12 at n=300** (all acceptance criteria pass), the optimal path is:

**Modified PATH C:** Use the two-layer Statistical Toolkit (C06 as the validated method for AC-N12) as the basis for AC-11 completion, with AC-N12 no longer a blocker.

This requires:
1. Preregistration amendment to incorporate C06 as a validated method for AC-N12
2. Confirmatory execution at N_REP=10,000 with fresh seeds
3. Owner approval + critic signoff

If the owner prefers not to amend the preregistration, **PATH B (Reading A)** is the fallback: AC-11 completes with AC-N12 as a documented blocker, and AC-N12 research continues as a separate exploratory track.

---

## 9. Source

- `PHASE14_FINAL_OWNER_DECISION.md` — Phase 14 decision package (authoritative)
- `AC11_PREREGISTRATION_V1_3_0_AC11.md` — active preregistration v1.3.0-AC11
- `AC11_AMENDMENT_V1_4_0_AC11_DRAFT.md` — v1.4.0-AC11 draft
