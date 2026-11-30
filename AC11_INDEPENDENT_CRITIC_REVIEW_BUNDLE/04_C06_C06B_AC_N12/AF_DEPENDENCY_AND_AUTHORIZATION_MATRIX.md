# AF Dependency and Authorization Matrix

**Project:** HYBRID 3.0 Phase 15 — AF Transition  
**Campaign directory:** `D:\ft_userdata\PHASE15_AC_N12_RESOLUTION\`  
**Date:** 2026-11-28  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  

---

## 1. AC-11 → AF Dependency (Actual Implementation)

Source: `research_staging/PHASE13_AC11_FINAL_GOVERNANCE/AC11_AF_TRANSITION_DEPENDENCY_GRAPH.md` and `PHASE14_FINAL_OWNER_DECISION.md` §8-§9.

### 1.1 Is AC-11 a hard technical dependency?

**No.** AC-11 is NOT a hard technical dependency in the code. `READY_FOR_AF_OWNER_REVIEW` is a separate governance gate (`AC_FINAL_ACCEPTANCE.md` §8, `AF_PACKAGE_README_UPDATED.md` §5). AC-11 completion does not automatically set the AF readiness flag.

### 1.2 Is AC-11 an administrative acceptance dependency?

**Yes.** AC-11 completion is an administrative prerequisite for `READY_FOR_AF_OWNER_REVIEW`. The AF owner review is a separate, subsequent gate (not automatically triggered by AC-11).

### 1.3 Can an alternative qualification gate satisfy the same purpose?

**Potentially.** A two-layer Statistical Toolkit (GATE_4) with method-specific validity and statistical abstention could provide equivalent or better statistical protection. Requires preregistration amendment.

### 1.4 Can AF owner review proceed with restricted statistical applicability?

**Only if AF requirements permit.** AC-11 approval does NOT automatically approve AF. AF proceeds on a method-family-scoped (Reading A) or toolkit-scoped (PATH C) statistical basis, not universal coverage.

### 1.5 Can AC-N12 remain unresolved?

**Under Reading A (PATH B):** Yes — AC-N12 documented as blocker, excluded from CI coverage.
**Under Reading B (PATH A):** No — blocks AC-11 acceptance.
**Under PATH C:** No — AC-N12 solved via C06.

### 1.6 Compensating controls required

| Control | Description | Status |
|---|---|---|
| AC-N12 limitation disclosure | Must be disclosed in AF reporting | Not yet done |
| Method-family-scoped claims | Reliability claims limited to tested method×DGP cells | Required |
| Statistical abstention | Toolkit abstains when no method valid | Implemented in prototype |
| Owner approval | Required for any scope change | Pending |
| Critic signoff | APPROVED required for amendment/confirmatory | Not yet obtained |

### 1.7 Other AF dependencies remaining

| Dependency | Description | Status |
|---|---|---|
| AF owner review | Separate gate after `READY_FOR_AF_OWNER_REVIEW` | Not started |
| AD-5 / AE-5 external audits | Require separate Owner authorization | Not done |
| AD/AE production deployment | Requires AF-2 + AF-3 + Owner decision | Not done |
| Production remediation | Not done (production not remediated) | Not done |

---

## 2. Authorization Matrix (Current State)

| # | Decision | Options | Current State | Required For |
|---|---|---|---|---|
| 1 | AC-11 scope: Reading A vs Reading B | Scenario A vs B | Undecided | All paths |
| 2 | Approve v1.4.0-AC11 amendment | Approve / Reject / Defer | DRAFT, NOT approved | PATH B |
| 3 | Critic signoff APPROVED (amendment) | APPROVED / not | NOT APPROVED | PATH B, PATH C |
| 4 | Lift Research Status from PAUSED | Lift / keep PAUSED | PAUSED | Confirmatory execution |
| 5 | Authorize fresh confirmatory seeds | Authorize / not | NOT GENERATED | Confirmatory A+B |
| 6 | Code/preregistration alignment at b=6 | Required / not | MISMATCH (code b=7 vs b=6) | Confirmatory |
| 7 | New versioned preregistration SHA-256 fixed | Required / not | v1.3.0-AC11 frozen | Confirmatory |
| 8 | can_run_confirmatory = ALLOW | ALLOW / blocked | NOT ALLOW | Experiment Gate |
| 9 | Confirmatory A + B execution | Execute / not | NOT executed | AC-11 completion |
| 10 | Independent self-audit + critic review | Pass / fail | Not done | AC-11 completion |
| 11 | AC-11 COMPLETED declaration | COMPLETED / not | NOT COMPLETED | READY_FOR_AF |
| 12 | READY_FOR_AF_OWNER_REVIEW set | SET / not set | NOT SET | AF owner review |
| 13 | AF owner review | Approve / not / conditions | NOT STARTED | AF deployment |
| 14 | AD-5 / AE-5 external audit authorization | Authorize / not | Not done | External audit |
| 15 | Production deployment decision | Approve / not | Not done | Production |

### Conjunction logic (confirmatory execution):
Confirmatory A + B requires ALL of: items 1 (if Reading B, no route), 2, 3, 4, 5, 6, 7, 8. `can_run_confirmatory=ALLOW` (item 8) is NECESSARY but NOT sufficient — it does not override Research Status=PAUSED or stop files=STOP.

---

## 3. Items That Must Remain Unchanged

| Control | Value | Can Change? |
|---|---|---|
| `user_data/autonomous_stop.txt` | STOP | NO |
| `user_data/data_acquisition_stop.txt` | STOP | NO |
| Research Status | PAUSED | Only via owner explicit decision (item 4) |
| `can_run_confirmatory` | NOT ALLOW | Only via item 8 after items 1-7 |
| Confirmatory execution | Not executed | NO (until items 1-8 complete) |
| Production configuration | Unchanged | NO |
| Holdout access | PROHIBITED | NO |
| Market data | PROHIBITED | NO |
| Real/demo/paper orders | PROHIBITED | NO |
| API keys | PROHIBITED | NO |

---

## 4. Path-Specific Authorization Requirements

### PATH B — Reading A (per-method-family)

```
Owner approves v1.4.0-AC11 (item 2)
    ↓
Critic signoff APPROVED (item 3)
    ↓
Research Status lifted from PAUSED (item 4)
    ↓
Fresh confirmatory seeds + collision check (item 5)
    ↓
Code/preregistration aligned at b=6 (item 6)
    ↓
New versioned preregistration SHA-256 fixed (item 7)
    ↓
can_run_confirmatory = ALLOW (item 8)
    ↓
Confirmatory A AND B (item 9)
    ↓
Independent self-audit + critic review (item 10)
    ↓
AC-11 COMPLETED with AC-N12 documented blocker (item 11)
    ↓
READY_FOR_AF_OWNER_REVIEW set (item 12)
    ↓
AF owner review (item 13)
```

### PATH C — Toolkit replacement

```
Preregistration amendment for toolkit architecture
    ↓
Owner approval + critic signoff APPROVED
    ↓
Toolkit validation over all 12 DGPs
    ↓
Confirmatory execution on accepted scope
    ↓
AC-11 COMPLETED with toolkit qualification
    ↓
READY_FOR_AF_OWNER_REVIEW set
    ↓
AF owner review
```

### PATH D — Decoupling

```
AF requirements permit restricted progression
    ↓
AC-N12 limitation disclosed in AF reporting
    ↓
Compensating controls (abstention, restricted scope)
    ↓
Owner approval for AF gate modification
    ↓
READY_FOR_AF_OWNER_REVIEW set with restrictions
    ↓
AF owner review
```

---

## 5. Current Status Summary

| Item | Value |
|---|---|
| AC-11 status | NOT COMPLETED (blocked at AC-N12 under Reading B; documented blocker under Reading A) |
| AC-N12 status | **SOLVED** via C06 (GATE_2 complete) at development precision |
| `READY_FOR_AF_OWNER_REVIEW` | NOT SET |
| AF owner review | NOT STARTED |
| Confirmatory execution | BLOCKED (can_run_confirmatory = NOT ALLOW) |
| Critic signoff | NOT APPROVED |
| Research Status | PAUSED |

---

## 6. Recommendation

**Shortest legitimate route to AF:**

Given C06 solves AC-N12 at n=300:

1. **Option 1 (Fastest if owner accepts):** PATH B (Reading A) — AC-11 completes with AC-N12 as documented blocker. AC-N12 research continues separately. Requires items 2-12 above.

2. **Option 2 (Most statistically defensible):** PATH C — Incorporate C06 into preregistration via amendment. AC-N12 no longer a blocker. Requires amendment + confirmatory at N_REP=10,000.

3. **Option 3 (If AF permits restricted scope):** PATH D — Decouple with documented limitations.

**Immediate blocker:** Items 2-8 require owner decision and authorization. No confirmatory execution can proceed without items 1-8.
