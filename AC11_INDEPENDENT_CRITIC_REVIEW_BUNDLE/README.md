# AC11 Independent Critic Review Bundle

**Project:** HYBRID 3.0 — Phase AC-11 (CI coverage confirmatory validation)  
**Bundle date:** 2026-11-30  
**Prepared by:** autonomous agent (OpenCode Research) — documentation and evidence-packaging only  
**Bundle location:** `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\`  
**SHA-256 manifest:** `MANIFEST_SHA256.csv` (46 files)

---

## NOTICE — READ FIRST

**AC-11 IS NOT COMPLETED.**  
**C06-B IS NOT AN APPROVED AC-N12 REMEDY.**  
**NO CONFIRMATORY AUTHORIZATION IS IMPLIED BY THIS BUNDLE.**

This bundle is an evidence package prepared for two independent external critics (ChatGPT — statistical/methodological reviewer; Claude — adversarial reviewer). It contains primary evidence only. No experiments were run, no seeds were generated, no governance was changed, no holdout data was accessed, and no source code was modified.

---

## 1. Purpose of the Independent Review

This bundle gives both critics access to exactly the same primary evidence so they can independently assess whether the AC-11 completion package (V2) is sound, whether the statistical blockers are correctly established, and what the minimum scientifically defensible path to AC-11 completion is.

The critics must not assume that another critic has approved the package. Each critic provides an independent verdict with evidence citations.

---

## 2. Current AC-11 Status

AC-11 (CI coverage per preregistration §12) **cannot be closed** and **cannot be transferred to `READY_FOR_AF_OWNER_REVIEW`** at the current specification and governance flags.

### Governance state (verified from primary files on disk)

| Control | Value | Required for confirmatory | Allowed now? |
|---|---|---|---|
| `autonomous_stop.txt` | STOP | preserve (do not change) | — |
| `data_acquisition_stop.txt` | STOP | preserve | — |
| Research Status | PAUSED | Lifted from PAUSED | No |
| `can_run_confirmatory` | NOT ALLOW / BLOCKED | ALLOW | No |
| Critic signoff (independent) | NOT APPROVED / PENDING | APPROVED | No |
| Confirmatory A / B | not executed | execute after unblocking | No |
| Holdout / Protected Holdout | closed | forbidden without separate authorization | No |
| `READY_FOR_AF_OWNER_REVIEW` | NOT SET | set after AC-11 COMPLETED | No |

**AF is blocked.** `READY_FOR_AF_OWNER_REVIEW` = NOT SET.

---

## 3. What Has Been Completed

- **Validation A** (seed 2026112502) and **Validation B** (seed 2026112503) are **VERIFIED COMPLETE** — Type I error, power, multiple testing. They do not need to be repeated. They are reusable.
- CI coverage in the original validation was computed **only for `hac_fixed_lag`**; bootstrap / wild-bootstrap / subsampling CI coverage — **NOT TESTED** (0/42 DGPs in the original).
- A separate diagnostic **Variant A** run (825 rows / 275 cells, `subsample_b=6`, `execution_mode=diagnostic`) completed — but it is diagnostic screening, not validation, not claim-bearing, and not part of §12.
- The C06 oracle-assisted approach was independently shown to fail without hardcoding the true DGP conditional-variance function (Type I error = 0.097 without it).
- C06-B was investigated at feasible scale (Phases 17–21) but remains **development-qualified only**, unvalidated on fresh seeds, unvalidated at N_REP=10,000, unvalidated outside AC-N12.

---

## 4. What Remains Incomplete

- Confirmatory A and B execution (blocked by governance).
- A new versioned preregistration (owner-approved, independently reviewed, SHA-256 fixed) — required before any new confirmatory computation.
- Fresh confirmatory seeds (not yet generated; generation is prohibited in this task).
- Independent critic signoff (`critic_signoff = APPROVED`) — not yet obtained.
- Lifting Research Status from PAUSED.
- Setting `can_run_confirmatory = ALLOW`.
- Setting `READY_FOR_AF_OWNER_REVIEW`.

---

## 5. Authoritative Documents

The following are the authoritative (primary) documents in this bundle:

| Document | Role |
|---|---|
| `01_OWNER_PACKAGE/AC11_UNIFIED_COMPLETION_PLAN_V2.md` | Owner decision package V2 (corrected per adversarial review) |
| `01_OWNER_PACKAGE/AC11_UNIFIED_PLAN_ADVERSARIAL_REVIEW.md` | Independent adversarial review of V1 plan (verdict: OWNER_DECISION_PACKAGE_NOT_READY) |
| `01_OWNER_PACKAGE/AC11_UNIFIED_COMPLETION_PLAN_READING_A_B.md` | V1 Reading A / Reading B plan (superseded by V2; preserved for reference) |
| `01_OWNER_PACKAGE/AC11_VALIDATION_LINEAGE_AND_OWNER_DECISION_PACKAGE.md` | Validation lineage reconciliation |
| `01_OWNER_PACKAGE/AC11_TECHNICAL_CLOSURE_AUDIT.md` | Technical closure audit |
| `02_PREREGISTRATION_GOVERNANCE/AC11_PREREGISTRATION_V1_4_0_AC11.md` | FROZEN v1.4.0-AC11 preregistration (historical governance anchor) |
| `02_PREREGISTRATION_GOVERNANCE/AC11_PREREGISTRATION_V1_4_1_RC1_DRAFT.md` | v1.4.1-RC1 DRAFT (NOT FROZEN) |
| `02_PREREGISTRATION_GOVERNANCE/AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` | v1.4.1-RC3 DRAFT (NOT FROZEN) |
| `02_PREREGISTRATION_GOVERNANCE/AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` | v1.4.1-RC4 DRAFT (NOT FROZEN) |
| `02_PREREGISTRATION_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md` | Owner decisions log |
| `02_PREREGISTRATION_GOVERNANCE/AC11_OWNER_DECISION_MEMO.md` | Owner decision memo |
| `02_PREREGISTRATION_GOVERNANCE/AC11_MULTIPLE_TESTING_POLICY.md` | Multiple testing policy |
| `02_PREREGISTRATION_GOVERNANCE/AC11_REQUIREMENT_RECONCILIATION.md` | Requirement reconciliation |
| `03_VALIDATION_EVIDENCE/AC11_ALL_12_DGP_MATRIX.csv` | DGP coverage matrix (all 12 DGPs) |
| `03_VALIDATION_EVIDENCE/AC11_DEFECT_LEDGER.md` | Defect ledger |
| `03_VALIDATION_EVIDENCE/AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` | Independent release blocker audit |
| `04_C06_C06B_AC_N12/` | C06 / C06-B / AC-N12 evidence (Phases 15–21) |
| `05_REQUIREMENTS_AND_POLICIES/` | Governance status files (STOP controls, exploratory state) |

### Missing evidence

- **v1.4.1-RC2 draft** — not found in the workspace. RC1, RC3, and RC4 are included.
- Confirmatory A / B execution results — not executed (blocked by governance).
- Checkpoint files from confirmatory runs — do not exist.
- Critic signoff record — does not exist (PENDING).
- External trusted timestamp for v1.4.1-RC3 — not obtained (local timestamp only).

See `SOURCE_AUTHORITY_MATRIX.md` for full details on every artifact.

---

## 6. Validation A/B versus Reading A/B

- **Validation A and Validation B** are the original confirmatory validation runs (v1.1.0-FIXED code, seeds 2026112502 and 2026112503). They computed Type I error, power, and multiple testing across 42 per-DGP cells. CI coverage was computed **only** for `hac_fixed_lag`.
- **Reading A / Reading B** are two interpretations of the preregistration (§4):
  - **Reading B (authoritative, adopted by Owner Decision D3):** AC-N12 and AC-P10 are documented statistical blockers; AC-11 may complete with the blocker documented, not forced to PASS.
  - **Reading A (rejected):** strict requirement that every DGP including AC-N12 must pass size-valid coverage at n=300 — infeasible at n=300.
- The V2 plan corrects a label inversion present in V1: the owner-adopted interpretation (documented blocker + completion) corresponds to **Reading B** in the preregistration/D3 terminology, which the V1 plan had labeled "Reading A." V2 aligns the labels with the authoritative records.

---

## 7. Original §12 versus Diagnostic Variant A

### Original §12 CI coverage (§12 element 12)
Requires empirical CI coverage within MC CI of nominal (90/95/99) on size-valid DGPs, computed for **HAC AND bootstrap/wild-bootstrap/subsampling**, in both Validation_A and Validation_B. In the original validation, CI coverage exists **only for `hac_fixed_lag`**; bootstrap/wild-bootstrap/subsampling CI coverage = 0/42 cells.

### Diagnostic Variant A
- 825 rows / 275 cells, `subsample_b=6`, `execution_mode=diagnostic`, code v1.4.1-rc4, `base_seed=5449285038804078282`.
- AC-N12 / AC-P9 / AC-P10 **excluded**.
- Explicitly diagnostic screening, not validation, not claim-bearing, not part of §12.
- Different seed, different code version, different DGP set, different execution mode from Validation A/B.
- **Must not be used as confirmatory evidence for §12.**

---

## 8. C06 versus C06-B

| | Original C06 (Phase 15) | C06-B (Phases 17–21) |
|---|---|---|
| Status | Not an approved remedy | CANDIDATE_FOR_FURTHER_INVESTIGATION — NOT_APPROVED_REMEDY |
| Oracle dependence | Uses oracle σ_t; without it Type I ≈ 0.097 | Development-qualified only |
| Deployability | Not deployable without oracle | Not yet validated |
| Fresh seeds | No | No |
| N_REP=10,000 | No | No |
| Multi-DGP | No | No |
| Part of §12 | No — separate | No — separate protocol (AC-N12 + AC-P10) |

- **Original C06** was rejected as an oracle-assisted deployable remedy (Phase 16 red-team evidence).
- **C06-B** is the proposed feasible-scale replacement, but it remains **development-qualified only**. Confirmatory validation has **not** been established.
- C06-B is **not** an approved AC-N12 remedy.

---

## 9. Current Governance Blockers

1. **Research Status = PAUSED** — must be lifted by the owner.
2. **`can_run_confirmatory` = NOT ALLOW / BLOCKED** — Experiment Gate blocks confirmatory execution.
3. **Critic signoff = NOT APPROVED / PENDING** — independent critic approval required before confirmatory can be allowed.
4. **`autonomous_stop.txt` = STOP** and **`data_acquisition_stop.txt` = STOP** — must not be modified by this task.
5. **Preregistration not frozen for a new run** — v1.4.0-AC11 is FROZEN but is a historical artifact; v1.4.1-RC1/RC3/RC4 are DRAFT, NOT FROZEN. A new versioned preregistration is required.
6. **No fresh confirmatory seeds generated** — seed generation is prohibited in this task.
7. **`READY_FOR_AF_OWNER_REVIEW` = NOT SET** — cannot be set until AC-11 is completed.

---

## 10. What the Critics Are Being Asked to Decide

Each critic must independently assess the 15 questions in `06_CRITIC_REVIEW_PROTOCOL/REVIEW_QUESTIONS.md` and provide:

- Independent verdict (per question and overall)
- Evidence citations with exact file and section/line references
- Contradictions found
- Missing evidence
- Statistical concerns
- Required corrections
- Explicit distinction between verified facts and recommendations

Critics must not assume that another critic has approved the package.

---

## 11. What Is Explicitly Outside the Scope of This Review

- Running Monte Carlo or validation experiments.
- Generating or allocating seeds.
- Changing preregistration.
- Changing governance or critic approval.
- Changing Research Status or Experiment Gate.
- Changing STOP controls.
- Accessing or modifying protected holdout data.
- Modifying strategy code or statistical methods.
- Changing production configuration.
- Running live or paper orders.
- Declaring AC-11 complete.
- Publishing to a public repository (this bundle is prepared for a private destination only).

---

## 12. Bundle Integrity

- Every file's SHA-256 is recorded in `MANIFEST_SHA256.csv`.
- No source files were modified during collection (copies only).
- No secrets, API keys, credentials, personal information, protected holdout data, or raw market datasets are included.
- No redundant intermediate logs are included unless necessary for provenance.
