# AC-11 D10 — Minimum Completion Path (Layers 1–3)

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Path date:** Sat Dec 05 2026  
**Status:** DRAFT — NOT AN OWNER DECISION  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state (current, unchanged):** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.  
**Method:** Read-only inspection, deterministic arithmetic, static source analysis. No code executed, no Gate invoked, no simulations/RNG/confirmatory workloads, no modifications to any artifact. No previous D10 document modified.

---

## 1. Purpose

This document constructs the shortest valid dependency sequence from the current state to a potential authorized AC-11 run. It separates the three governance layers and explicitly states, for every step: the prerequisite, the exact deliverable, the evidence required for PASS, who must approve, whether it requires code changes, whether it requires a preregistration amendment, and whether it requires statistical computation.

**Layer 1 approval does NOT authorize execution.** The three layers are independent; collapsing them into one approval is prohibited. No step bypasses STOP, PAUSED, `can_run_confirmatory`, or critic signoff.

**Compute minimization:** No statistical computation is required at any D10 decision stage. All minimum compute requirements are `NONE` unless explicitly noted as conditional on a post-AC-11 robustness decision (Option C).

---

## 2. Current state (baseline)

| Item | Value | Source |
|------|-------|--------|
| Research Status | `PAUSED` | prereg §20 L369–376 |
| STOP | `PRESENT` | `user_data/autonomous_stop.txt` |
| `can_run_confirmatory` | `NOT ALLOW` | prereg §20 |
| D9 critic signoff | `PENDING` | D9; prereg §20 |
| Layer 3 | `NOT AUTHORIZED` | governance |
| Owner Decisions Log | D1–D10; Entry D10 / M-04 recorded in authoritative log (SHA-256 `FADACE267240C57445A67BB48BFA2D67644696CEF7B278462F544553106179BB`); historical pre-M-04 copy D1–D9 (SHA-256 `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595`) preserved unchanged | `04_GOVERNANCE\` (authoritative); `01_PREREGISTRATION\` (historical) |
| Canonical RC2 commit | `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` | D1 |
| Frozen preregistration v1.4.0-AC11 | LF SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | P3/P4/P5 verified |
| Task sets (verified, not approved) | 278 / 275 / 211 / 188 / 64 / 23 / 3 | `AC11_D10_TASK_SETS.json`, `AC11_D10_TASK_SET_HASHes.json` |
| Seed identities (verified) | 148 per series; `|A ∩ B| = 0` | `AC11_D10_SEED_DECISION_MATRIX.md` §2.5 |
| Beta-level seed behavior | `comp_seed` accepts `beta1_true` via `btag` (distinct bootstrap seeds per beta; no bootstrap-level CRN); `derive_dgp_seed` has no beta input (shared DGP data seed; data-level sharing) | Canonical RC2 `comp_seed`/`derive_dgp_seed` source |
| 153 vs 148 | 153 unsupported; 148 verified; origin unresolved | `AC11_D10_153_VS_148_RECONCILIATION.md` |

---

## 3. Layer 1 — Protocol and task approval

**Gate:** Owner approves the normative task structure, exact manifest, serialization/hash, seed-design decision (Option A vs B), and 153/148 erratum. Evidence is fully available; the owner can decide now. Layer 1 approval does NOT authorize execution.

### Step L1-1 — Approve normative task denominator / workload structure

| Field | Specification |
|-------|---------------|
| Prerequisite | Task sets reconstructed and verified (278/275/211/188/64/23/3); D1–D9 do not define a denominator (I1 unresolved). |
| Exact deliverable | Owner-approved layered task structure: 275 protocol-applicable / 211 claim-bearing / 188 core acceptance-evaluable per series; 64 report-only (beta1=0.10) executed+reported, excluded from claim-bearing PASS; 23 applicable subsampling as blocker-reporting; 3 AC-P6 × subsampling as `METHOD_INAPPLICABLE`. |
| Evidence required for PASS | `AC11_D10_TASK_INVENTORY.csv` (278 rows, classification flags); `AC11_D10_TASK_SETS.json` (set identities); `AC11_D10_TASK_SET_HASHes.json` (forensic hashes, NOT approved); prereg §2 L59, §3.7, §5.2, §6, §16. |
| Who must approve | Project owner (D10-M-01, D10-M-02, D10-M-03, D10-M-04). |
| Code changes required | No. |
| Preregistration amendment required | No (selection among verified sets is interpretation; prereg does not define a count). |
| New source manifest/hash required | Yes (manifest hash is a separate deliverable, L1-5). |
| Statistical computation required | No — deterministic counting already complete. `NONE`. |

### Step L1-2 — Confirm beta1=0.10 report-only treatment

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-1 (task structure approved). **Parallelizable with L1-3 and L1-4** (all depend only on L1-1). |
| Exact deliverable | Owner confirms 64 applicable beta1=0.10 tasks are report-only per prereg §2 L59; excluded from claim-bearing PASS denominator. |
| Evidence required for PASS | prereg §2 L59 (verbatim: "β₁=0.10 exploratory (report only)"); `AC11_D10_TASK_INVENTORY.csv` (is_beta010=64 applicable). |
| Who must approve | Project owner (D10-M-02). |
| Code changes required | No (decision only; filter implementation is Layer 2, L2-3). |
| Preregistration amendment required | No. |
| New source manifest/hash required | Yes (manifest records report-only classification; part of L1-5). |
| Statistical computation required | No. `NONE`. |

### Step L1-3 — Confirm subsampling blocker treatment

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-1 (task structure approved). **Parallelizable with L1-2 and L1-4** (all depend only on L1-1). |
| Exact deliverable | Owner confirms 23 applicable subsampling tasks (beta1=0.2/0.4) reported honestly per DGP×confidence level as documented blockers; subsampling family CANNOT BE MET at n=300, not forced to PASS (D4+D5). |
| Evidence required for PASS | prereg §5.2 L154–158, §6 L175; `AC11_D10_TASK_SETS.json` (`23_applicable_subsampling`). |
| Who must approve | Project owner (D10-M-03). |
| Code changes required | No (decision only; filter/reporting implementation is Layer 2, L2-3). |
| Preregistration amendment required | No. |
| New source manifest/hash required | Yes (manifest records subsampling classification; part of L1-5). |
| Statistical computation required | No — blocker documented from existing prereg evidence; recomputation not required. `NONE`. |

### Step L1-4 — Resolve AC-P6 × subsampling applicability

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-1 (task structure approved). **Parallelizable with L1-2 and L1-3** (all depend only on L1-1). |
| Exact deliverable | Owner-selected Option 1 (M-04): all 3 AC-P6 × subsampling entries classified `METHOD_INAPPLICABLE` under an owner-approved applicability interpretation extending frozen §3.7 to AC-P6 via AC-N8 delegation (`dgp_AC_P6_heavy_tails` → `dgp_AC_N8_heavy_tails`); excluded from computation/reporting/PASS. §3.7 extension to AC-P6 is owner inference, not explicit clause (§3.7 names AC-N6/N8/N12 only). Three identities retained in raw inventory (278); none deleted, hidden, or erased. Working applicable task-set count: 275, pending final manifest approval. |
| Evidence required for PASS | prereg §3.7 L112–125; `dgp_ac.py`; `run_ac11_confirmatory.py` lines 469/478/487; `AC11_D10_TASK_INVENTORY.csv` (inapplicable flag); `AC11_D10_M04_OWNER_DECISION_RECORD.md` (full M-04 record). |
| Who must approve | Project owner (D10-M-04). |
| Code changes required | No (decision only; source-map change would be Layer 2). |
| Preregistration amendment required | No (unless owner seeks normative clarification). |
| New source manifest/hash required | Yes (manifest records classification; part of L1-5). |
| Statistical computation required | No. `NONE`. |

### Step L1-5 — Approve exact manifest + serialization/hash

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-1 through L1-4 (all classifications approved). |
| Exact deliverable | Owner-approved exact task manifest bound to frozen prereg v1.4.0-AC11 (LF SHA-256 `F79AFAF…5EA2E`) with deterministic serialization: identity `f"{dgp_id}\|{kind}\|beta1={beta1_true}\|{method_name}"`; sorted lexicographically (Python `sorted()`); joined with `\n`; one trailing `\n`; UTF-8 no BOM; SHA-256 uppercase hex. Scope: 211-task claim-bearing set with 64/23/188/3 subsets recorded as classifications. |
| Evidence required for PASS | `AC11_D10_TASK_SET_HASHes.json` (serialization specification; forensic hashes NOT approved — owner must approve one); prereg §14/§16 (SHA-256 fixation before confirmatory calculations); D7 (manifest+prereg hash fixation). |
| Who must approve | Project owner (D10-M-05). |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | Yes — this IS the deliverable: approved manifest hash. |
| Statistical computation required | No — deterministic hashing already complete. `NONE`. |

### Step L1-6 — Resolve 153 vs 148 (documentary erratum)

| Field | Specification |
|-------|---------------|
| Prerequisite | None (independent of task-set counts). **Independent of L1-7** — L1-7 (Option A vs B) does not depend on L1-6; the seed design decision can be made without resolving the 153/148 documentary question. |
| Exact deliverable | Owner D10 erratum (append-only): preserves D6 verbatim; annotates D6's 153 as "unsupported, origin unverified, no artifact"; adopts 148 as the reproducible RC2 seed identity count per series (0 within-series collisions; `|A ∩ B| = 0`); explicitly leaves the historical origin of 153 unresolved; records that D6's disjointness conclusion survives for the 148 verified identities; permits subsequent decisions to use the verified canonical 148 mapping. |
| Evidence required for PASS | `AC11_D10_153_VS_148_RECONCILIATION.md`; `AC11_D10_153_VS_148_SETS.json`; `AC11_D10_153_VS_148_HASHES.json`; `AC11_D10_BASH_AUDIT_INTEGRATION.md` §6 (Stage 18 line numbers contradicted; Stage 18 post-dates D6); D6 line 117. |
| Who must approve | Project owner (D10-M-10, H-01/H-02/H-03). |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | Yes (manifest records 148 identity scheme; part of L1-5/L2-5). |
| Statistical computation required | No — deterministic arithmetic already verified. `NONE`. |
| Note | Does NOT block L1-1 through L1-5 (task-set approval independent of 153/148). Blocks Layer 2 seed-provenance verification (L2-4) until documented. |

### Step L1-7 — Select seed design: Option A owner-selected

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-1 (task structure approved). **L1-6 (153/148 erratum) is NOT a prerequisite** — L1-7 depends only on L1-1 and the preregistration's silence on beta-level seed sharing (Element 20, line 74). The 148 count is already verified independently of the 153/148 documentary question. |
| Exact deliverable | **Option A selected by owner:** retain canonical RC2 seed architecture — `comp_seed` already derives distinct bootstrap seeds per beta via `btag` (no bootstrap-level CRN); `derive_dgp_seed` has no beta input → DGP data seeds shared → dependence via shared DGP data noise. Document data-level sharing dependence (not bootstrap-level CRN), no code change to `comp_seed` or `derive_dgp_seed`. Formal preregistration amendment/addendum to v1.4.0-AC11 required before data-sharing/dependence interpretation is governed confirmatory design (amendment at `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` — `DRAFT — NOT APPROVED — NOT EFFECTIVE`). Option B not selected. No seed derivation changes authorized unless later evidence establishes necessity. |
| Evidence required for PASS | `AC11_D10_SEED_DECISION_MATRIX.md` §2–4 (updated: canonical `comp_seed` accepts `beta1_true`, bootstrap seeds distinct per beta, DGP data seeds shared); `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` (owner Option A selection); `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` §3.1–3.2 (amendment draft — `DRAFT — NOT APPROVED — NOT EFFECTIVE`); prereg Element 20 (L74, no beta term; CRN/data-sharing unspecified). |
| Who must approve | Project owner (D10-M-09) — **already selected: Option A**. |
| Code changes required | Option A: No. Option B: Not selected. |
| Preregistration amendment required | Option A: Yes (required — amendment draft not yet adopted). Option B: Not selected. |
| New source manifest/hash required | Option A: No (canonical hash `ddb5e58c…` already recorded). Option B: Not selected. |
| Statistical computation required | No — deterministic seed arithmetic verified (distinct bootstrap seeds via `btag`; shared DGP data seeds). `NONE`. |
| Note | Option A is now the owner-selected seed design. Under canonical RC2, bootstrap seeds are distinct per beta level (e.g., Series A / AC-P1 / block_bootstrap_studentized: 725041264 / 725041364 / 725041464 / 725041664 for beta1 = 0.0 / 0.10 / 0.20 / 0.40); dependence arises through shared DGP data noise, not a shared bootstrap stream. Option B is not recommended merely because it generates more distinct numeric seeds. Independence is not assumed superior to data-level sharing. |

### Step L1-8 — Record D10 decisions in Owner Decisions Log

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-1 through L1-7 (all D10 decisions made). |
| Exact deliverable | Owner records D10 decisions (M-01 through M-10) in the Owner Decisions Log (append-only). Entry D10 / Decision M-04 already recorded in authoritative log (SHA-256 `FADACE2672…179BB`); remaining D10 decisions pending owner recording. |
| Evidence required for PASS | TRACK_G_DECISIONS.md §4 (keyword scan: D10=0; no OD-A…OD-F; no D-prime); D8 (all preconditions satisfied). |
| Who must approve | Project owner. |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | No. |
| Statistical computation required | No. `NONE`. |

**Layer 1 PASS criteria:** All steps L1-1 through L1-8 completed and recorded. Deliverable: owner-approved layered task structure + exact manifest hash + seed-design decision + 153/148 erratum + D10 log entry.

**Layer 1 does NOT authorize execution.** Layer 2 and Layer 3 remain independent.

---

## 4. Layer 2 — Implementation readiness

**Gate:** Runner genuinely implements the approved manifest under frozen v1.4.0; seed design implemented per owner decision; source manifest + release lock regenerated; SHA-256 hash verification of preregistration/source/manifest; `test_manifest_gate.py` execution; independent self-audit; checkpoint/resume validation; clean-room reproduction. Statistical computation: `NONE` at this stage (deterministic hashing and programmatic verification only; no statistical simulations).

### Step L2-1 — Repoint runner preregistration reference to v1.4.0

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-7 (seed design decision); L1-5 (approved manifest). |
| Exact deliverable | Runner (`run_ac11_confirmatory.py` L1154; `run_ac11_confirmatory_parallel.py` L1902) references `AC11_PREREGISTRATION_V1_4_0_AC11.md` (frozen, LF SHA-256 `F79AFAF…5EA2E`), not `AC11_PREREGISTRATION_V1_3_0_AC11.md`. `code_version`/`schema_version` updated to v1.4.0. |
| Evidence required for PASS | `AC11_D10_FORENSIC_REPORT.md` §2 (current V1_3_0 reference; V1_3_0 file absent locally); prereg v1.4.0 present and hash-verified (P3/P4/P5). |
| Who must approve | Project owner (D10-M-06); implementation by authorized engineer (not this D10 task — read-only restriction). |
| Code changes required | Yes (runner prereg reference string; version strings). |
| Preregistration amendment required | No. |
| New source manifest/hash required | Yes (part of L2-5 release lock). |
| Statistical computation required | No. `NONE`. |

### Step L2-2 — Implement task-builder filters (report-only + subsampling)

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-1 through L1-4 (classifications approved); L2-1 (runner repointed). |
| Exact deliverable | Runner task builders apply beta1=0.10 filter (mark report-only, exclude from claim-bearing PASS) and subsampling filter per approved manifest; do not compute the 3 inapplicable AC-P6 × subsampling entries; skip only AC-P9 as before. |
| Evidence required for PASS | Approved manifest (L1-5); prereg §2 L59, §3.7, §5.2; `AC11_D10_TASK_INVENTORY.csv` (classification flags). |
| Who must approve | Project owner (classification decisions); implementation by authorized engineer. |
| Code changes required | Yes (filter logic in task builders). |
| Preregistration amendment required | No. |
| New source manifest/hash required | Yes (part of L2-5). |
| Statistical computation required | No. `NONE`. |

### Step L2-3 — Implement seed design per owner decision

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-7 (Option A or B selected). |
| Exact deliverable | Option A: no code change to `comp_seed`/`derive_dgp_seed` (canonical `comp_seed` already derives distinct bootstrap seeds per beta via `btag`); documentation and analysis-plan changes record data-level sharing dependence (3 effect levels dependent via shared DGP data noise, not independent evidence). Option B: change `derive_dgp_seed` to include beta/effect if per-effect-level data independence is desired (canonical `comp_seed` already includes `beta1_true`/`btag`, so no `comp_seed` change needed); changing only `derive_dgp_seed` without addressing the data-sharing interpretation is insufficient. Regenerate all identities/hashes after any authorized change. |
| Evidence required for PASS | `AC11_D10_SEED_DECISION_MATRIX.md` §2–4 (canonical `comp_seed` accepts `beta1_true`; bootstrap seeds distinct per beta; DGP data seeds shared); `AC11_D10_OPTION_B_IDENTITY_CONSISTENCY_CHECK.md` §7 (both-paths requirement); `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §12.7 (partial-fix risk). |
| Who must approve | Project owner (D10-M-09); implementation by authorized engineer. |
| Code changes required | Option A: No. Option B: Yes (`derive_dgp_seed` only; `comp_seed` already has `btag`). |
| Preregistration amendment required | Option A: Yes (required — amendment draft not yet adopted). Option B: Yes (must be completed before code change takes effect — governed amendment, not undocumented change). |
| New source manifest/hash required | Option A: No (canonical hash `ddb5e58c…` already recorded). Option B: Yes (regenerate after code change). |
| Statistical computation required | No. `NONE`. |
| Note | Under Option A, bootstrap seeds are distinct per beta level (e.g., Series A / AC-P1 / block_bootstrap_studentized: 725041364 / 725041464 / 725041664 for beta1 = 0.10 / 0.20 / 0.40; the beta1 = 0.0 value 725041264 is shown for formula illustration only — AC-P1 has no beta=0 task, so that value is hypothetical); dependence arises through shared DGP data noise (`derive_dgp_seed` has no beta input), not a shared bootstrap stream. Distinct numeric bootstrap seeds do not prove statistical independence. |

### Step L2-4 — Seed-provenance verification (148 mapping vs approved manifest)

| Field | Specification |
|-------|---------------|
| Prerequisite | L1-6 (148 adopted; 153 annotated unsupported); L1-7 (seed design selected). |
| Exact deliverable | Verify comp_seed mapping against approved manifest: 148 unique `(dgp_id, method_name)` identities per series, 0 within-series collisions, `|A ∩ B| = 0` for Series A/B; 117 RNG-consuming identities; 31 HAC non-consuming; 19 DGP data seeds. Document that 153 is unsupported and not reconstructed. |
| Evidence required for PASS | `AC11_D10_SEED_DECISION_MATRIX.md` §2.4–2.5; `AC11_D10_153_VS_148_HASHES.json` (148 hash; 153 NOT COMPUTABLE); `AC11_D10_OPTION_B_IDENTITY_CONSISTENCY_CHECK.md` §5. |
| Who must approve | Project owner (D10-M-10); independent verification by auditor (not this D10 task — read-only). |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | Yes (manifest records 148 identity scheme). |
| Statistical computation required | No — deterministic arithmetic verified. `NONE`. |

### Step L2-5 — SHA-256 hash verification (preregistration, source code, task manifest)

| Field | Specification |
|-------|---------------|
| Prerequisite | L2-1 through L2-4 (runner, filters, seed design, provenance all consistent with v1.4.0). |
| Exact deliverable | SHA-256 verification of: (a) preregistration v1.4.0-AC11 — hash matches `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`; (b) all 8 RC2 source files — hashes match `code\SHA256_MANIFEST.json`; (c) approved task manifest — hash matches the L1-5 approved manifest hash. Per prereg §14 and §16 item 5. |
| Evidence required for PASS | Prereg §14/§16 (SHA-256 fixation before confirmatory calculations); `AC11_D10_FORENSIC_REPORT.md` §6 (RL1/RL2/RL3 table); D1/D7 (code manifest hash fixation); `AC11_D10_TASK_SET_HASHes.json` (serialization specification). |
| Who must approve | Project owner (D10-M-05, D10-M-07). |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | Yes — verified hash bindings are the deliverable. |
| Statistical computation required | No — deterministic hashing only (not statistical inference). `NONE` statistical compute. |
| Type | Deterministic integrity/hash check |

### Step L2-6 — `test_manifest_gate.py` execution

| Field | Specification |
|-------|---------------|
| Prerequisite | L2-5 (SHA-256 hash verification passed). |
| Exact deliverable | `test_manifest_gate.py` (referenced in prereg §14) executes successfully: code SHA-256 manifest matches actual RC2 source files. |
| Evidence required for PASS | Prereg §14 ("The code SHA-256 manifest matches the actual RC2 source files (verified by `test_manifest_gate.py`)"); `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §2.1 (file list). |
| Who must approve | Project owner (implementation gate); authorized engineer executes (not this D10 task — read-only restriction). |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | No (uses L2-5 verified hashes). |
| Statistical computation required | No — programmatic test only (no statistical simulation). `NONE` statistical compute. |
| Type | Programmatic test |

### Step L2-7 — Independent self-audit / implementation correctness verification

| Field | Specification |
|-------|---------------|
| Prerequisite | L2-5 (SHA-256 hash verification passed). |
| Exact deliverable | Independent self-audit confirms implementation correctness per prereg §16 item 6: code, formulas, seed derivation (`comp_seed`, `derive_dgp_seed`), task builders, and checkpoint logic verified correct. |
| Evidence required for PASS | Prereg §16 item 6 ("Independent self-audit confirms implementation correctness"); `ac11_runner_common.py` L49–164 (task identity, checkpoint provenance); `run_ac11_confirmatory.py` L187–231 (seed derivation). |
| Who must approve | Project owner (implementation readiness); independent reviewer (not this D10 task — read-only restriction). |
| Code changes required | No (verification only; any fix is part of L2-1/L2-3). |
| Preregistration amendment required | No. |
| New source manifest/hash required | No (uses L2-5 verified hashes). |
| Statistical computation required | No — code inspection/verification only (no statistical simulation). `NONE` statistical compute. |
| Type | Independent verification |

### Step L2-8 — Verify checkpoint provenance / resume behavior

| Field | Specification |
|-------|---------------|
| Prerequisite | L2-5 (manifest + lock bound to v1.4.0). |
| Exact deliverable | Checkpoint provenance fields (`base_seed`, `series`, `source_content_hash`, `prereg_hash`, `code_version`, `config`, `execution_mode`, `series_seed`, `task_manifest_hash`) match corrected v1.4.0 values; fail-closed resume validation passes (no REJECT on prereg hash mismatch). |
| Evidence required for PASS | `ac11_runner_common.py` lines 139–164 (fail-closed validation); `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §6.5 (checkpoint fields). |
| Who must approve | Project owner (D10-M-08); independent verification by auditor. |
| Code changes required | No (verification only; any fix is part of L2-1/L2-3). |
| Preregistration amendment required | No. |
| New source manifest/hash required | No (uses L2-5 manifest hash). |
| Statistical computation required | No. `NONE`. |
| Type | Programmatic verification |

### Step L2-9 — Clean-room reproduction (separate reviewer)

| Field | Specification |
|-------|---------------|
| Prerequisite | L2-8 (checkpoint/resume verification passed). |
| Exact deliverable | Clean-room independent reproduction by a separate reviewer/auditor (different model provider) per prereg §15: independent re-verification of implementation correctness. Serial vs parallel equivalence verified (exact float match, rtol=1e-12, atol=1e-15). |
| Evidence required for PASS | Prereg §15 ("Clean-room independent reproduction by a separate reviewer/auditor"); `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §11.1 (serial vs parallel equivalence). |
| Who must approve | Separate reviewer/auditor (external to D10); not this D10 task — read-only restriction. |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | No. |
| Statistical computation required | No — independent recomputation by separate reviewer (not D10 execution). `NONE` statistical compute by D10. |
| Type | Independent reproduction |

**Layer 2 PASS criteria:** All steps L2-1 through L2-9 completed. Deliverable: v1.4.0-compatible runner + filters + seed design + source manifest + release lock + passing provenance validation + hash verification + test_manifest_gate + self-audit + clean-room reproduction.

**Layer 2 does NOT authorize execution.** Layer 3 remains independently blocked.

---

## 5. Layer 3 — Governance authorization

**Gate:** All formal execution preconditions satisfied per prereg §20 and D8. None of these can be advanced by D10 alone; they require the governance owner and the independent critic. Statistical computation: `NONE`.

### Step L3-1 — Address STOP file

| Field | Specification |
|-------|---------------|
| Prerequisite | Layer 1 and Layer 2 complete (recommended sequencing, not a hard dependency of STOP itself). |
| Exact deliverable | `user_data/autonomous_stop.txt` addressed per governance (STOP resolved or formally lifted). Not bypassed or removed without explicit authority. |
| Evidence required for PASS | prereg §20 (stop files condition); D8 (ALL preconditions satisfied). |
| Who must approve | Governance owner (authority outside D10). |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | No. |
| Statistical computation required | No. `NONE`. |

### Step L3-2 — Lift Research Status from PAUSED

| Field | Specification |
|-------|---------------|
| Prerequisite | L3-1 (STOP addressed). |
| Exact deliverable | Research Status transitioned from `PAUSED` to an execution-permitting state. |
| Evidence required for PASS | prereg §20 ("Research Status lifted from PAUSED = NOT DONE" → must be resolved). |
| Who must approve | Governance owner. |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | No. |
| Statistical computation required | No. `NONE`. |

### Step L3-3 — Set `can_run_confirmatory` = `ALLOW`

| Field | Specification |
|-------|---------------|
| Prerequisite | L3-2. |
| Exact deliverable | `can_run_confirmatory` set to `ALLOW`. |
| Evidence required for PASS | prereg §20 ("`can_run_confirmatory = ALLOW` = NOT DONE" → must be resolved). |
| Who must approve | Governance owner. |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | No. |
| Statistical computation required | No. `NONE`. |

### Step L3-4 — Independent critic signoff = APPROVED

| Field | Specification |
|-------|---------------|
| Prerequisite | L3-3. |
| Exact deliverable | Independent critic reviews primary data, code, formulas, and evidence independently; signoff = `APPROVED`. Self-assignment, mimicking an auditor, or treating own tests as independent verification prohibited. |
| Evidence required for PASS | D9; prereg §20 ("Independent critic signoff = APPROVED = PENDING" → must be APPROVED). |
| Who must approve | Independent critic (external to D10); owner initiates. |
| Code changes required | No. |
| Preregistration amendment required | No. |
| New source manifest/hash required | No. |
| Statistical computation required | No. `NONE`. |

**Layer 3 PASS criteria:** All steps L3-1 through L3-4 completed. Deliverable: execution authorized (STOP cleared, PAUSED lifted, `can_run_confirmatory` = ALLOW, critic APPROVED).

**Only after Layer 3 PASS may execution begin.** Layer 1 + Layer 2 + Layer 3 all required.

---

## 6. Gate summary (do not collapse layers)

| Layer | What it authorizes | What it does NOT authorize |
|-------|-------------------|---------------------------|
| Layer 1 — Protocol/task approval | Approved task structure, manifest hash, seed-design decision, 153/148 erratum | Execution; implementation changes; governance preconditions |
| Layer 2 — Implementation readiness | v1.4.0-compatible runner, filters, seed implementation, manifest + lock, provenance validation | Execution; governance authorization |
| Layer 3 — Governance authorization | Execution permission (STOP cleared, PAUSED lifted, `can_run_confirmatory` = ALLOW, critic APPROVED) | Validity of task structure or implementation (those are Layers 1–2) |

**No single overall PASS is issued by this document.** Layer 1 approval ≠ execution-ready. AC-11 is not declared PASS or execution-ready at the end of this path unless Layer 3 is also independently satisfied by the authorized governance owner and critic.

---

## 7. Compute requirements by stage

| Stage | Activity type | Minimum compute | Statistical purpose |
|-------|--------------|-----------------|---------------------|
| L1-1 … L1-8 | Manifest / decision / hashing | `NONE` statistical compute (deterministic counting/hashing already complete) | None — no statistical inference |
| L2-1 … L2-4 | Code changes (by authorized engineer, not D10) + static verification | `NONE` statistical compute at D10 stage | None — no simulation; code correctness by inspection |
| L2-5 | SHA-256 hash verification (preregistration, source, manifest) | Deterministic hashing (not statistical inference) | Integrity verification per prereg §14/§16 |
| L2-6 | `test_manifest_gate.py` execution | Programmatic test (not statistical simulation) | Manifest verification per prereg §14 |
| L2-7 | Independent self-audit | Code inspection/verification (not statistical simulation) | Implementation correctness per prereg §16 item 6 |
| L2-8 | Checkpoint/resume provenance verification | Programmatic verification (not statistical simulation) | Fail-closed validation per prereg §13 |
| L2-9 | Clean-room reproduction | Independent recomputation by separate reviewer (not D10 execution) | Independent reproduction per prereg §15 |
| L3-1 … L3-4 | Governance acts | `NONE` | None |
| Option C (post-AC-11, deferred) | Robustness simulations | Not required for AC-11; ~2× 278 task identities per series if both modes run | Only if owner later decides Option C is needed |

**Type separation:** L2-5 through L2-9 are deterministic/programmatic verification steps, NOT statistical simulation. No RNG-consuming code, no Monte Carlo, no confirmatory statistical computation is required at any D10 stage.

**No confirmatory Monte Carlo runs are required or recommended to settle any D10 question.** The CRN dependence question is resolved by documentation (Option A) or governed code change (Option B), not by simulation. Repeating Type I/power validations is not recommended unless a concrete defect invalidates them — no such defect has been identified. Rerunning full CI coverage merely to settle a documentation or seed-provenance question is explicitly not recommended.

No wall-clock or runtime estimates are provided (no benchmark data; runner not executed), per the restriction against estimating runtime without measured benchmark evidence.

---

## 8. Four decision lists

### List 1 — Must resolve before original AC-11 protocol approval (Layer 1)

1. **M-01** Normative task denominator / workload structure (275/211/188/64/23/3).
2. **M-02** beta1=0.10 report-only treatment.
3. **M-03** Subsampling blocker treatment.
4. **M-04** AC-P6 × subsampling applicability.
5. **M-05** Exact manifest + serialization/hash.
6. **M-09** Seed design: Option A vs Option B.
7. **G-05** Record D10 decisions in Owner Decisions Log.

*Note: M-06 (runner prereg reference), M-07/M-08 (task-builder filters/provenance) are Layer 2, not Layer 1 prerequisites. The 153/148 documentary erratum (H-01/H-02/H-03) is reclassified H and does not block Layer 1 task-set approval; it blocks Layer 2 seed provenance only.*

### List 2 — Must resolve before implementation readiness (Layer 2)

1. **M-06** Runner preregistration reference mismatch (V1_3_0 → v1.4.0).
2. **M-07** Task-builder filters (report-only + subsampling).
3. **M-08** Source manifest + release lock regeneration bound to v1.4.0.
4. **M-09** Seed design implementation (per L1-7 decision) — code changes if Option B; documentation if Option A.
5. **H-01/H-02/H-03** (153/148 seed-provenance verification, was M-10) — adopt 148, annotate 153 unsupported, verify comp_seed mapping against approved manifest.
6. **L2-5** SHA-256 hash verification (preregistration, source, manifest).
7. **L2-6** `test_manifest_gate.py` execution.
8. **L2-7** Independent self-audit / implementation correctness verification.
9. **L2-8** Checkpoint/resume provenance verification.
10. **L2-9** Clean-room reproduction (separate reviewer).

*Layer 2 requires Layer 1 decisions (manifest, seed design) as prerequisites but is a separate approval.*

### List 3 — Must resolve before execution authorization (Layer 3)

1. **G-01** Address STOP file (`user_data/autonomous_stop.txt`).
2. **G-02** Lift Research Status from `PAUSED`.
3. **G-03** Set `can_run_confirmatory` = `ALLOW`.
4. **G-04** Independent critic signoff = `APPROVED`.

*Layer 3 is independent of Layers 1–2 and blocks execution even if both are complete.*

### List 4 — Can be deferred without invalidating original AC-11

1. **R-01** Option C two-mode design (CRN + independent replications) — robustness only, post-AC-11.
2. **R-02** Per-effect-level independence via `derive_dgp_seed` change — conditional on Option B + independence goal; not needed under Option A.
3. **R-03** Replication ID / multiple replications per cell — post-AC-11 only.
4. **R-04** Multiplicity control strategy for cross-beta contrasts — post-AC-11 only if contrasts needed.
5. **R-05** Wall-clock / compute benchmarking — not required for AC-11.
6. **H-01** Historical origin of D6's 153 count — closable by erratum; does not block Layer 1. (Formerly M-10, reclassified H per adjudication F2.)
7. **H-02** Provenance of missing 2026-11-29 verification process — document as missing evidence.
8. **H-03** Formal authority to supersede D6 — exercised via the L1-6 erratum (not a separate blocking item).

---

## 9. Shortest valid completion path (summary sequence)

```
L1-1 (task denominator)
  ├─→ L1-2 (report-only)           [parallel, depends only on L1-1]
  ├─→ L1-3 (subsampling blocker)   [parallel, depends only on L1-1]
  └─→ L1-4 (AC-P6 applicability)   [parallel, depends only on L1-1]
       ↓ L1-1…L1-4 complete
L1-5 (manifest hash) ← L1-1…L1-4
L1-6 (153/148 erratum, H-01/H-02/H-03)  [INDEPENDENT — no prerequisite, NOT a prerequisite for L1-7]
L1-7 (Option A vs B) ← L1-1  [NOT dependent on L1-6]
L1-8 (record D10 in log) ← L1-1…L1-7
        ↓ Layer 1 PASS (protocol approved — NOT execution)
L2-1 (runner repoint v1.4.0) ← L1-5, L1-7
L2-2 (filters) ← L1-1…L1-4, L2-1
L2-3 (seed design impl.) ← L1-7
L2-4 (seed-provenance verification) ← L1-6, L1-7  [parallel with L2-3 under Option A]
L2-5 (SHA-256 hash verification) ← L2-1…L2-4  [NEW — prereg §14/§16]
L2-6 (test_manifest_gate.py) ← L2-5  [NEW — prereg §14]
L2-7 (independent self-audit) ← L2-5  [NEW — prereg §16 item 6]
L2-8 (checkpoint/resume verification) ← L2-5  [was L2-6]
L2-9 (clean-room reproduction) ← L2-8  [NEW — prereg §15]
        ↓ Layer 2 PASS (implementation ready — NOT execution)
L3-1 (STOP) → L3-2 (PAUSED lifted) → L3-3 (can_run_confirmatory=ALLOW)
    → L3-4 (critic APPROVED)
        ↓ Layer 3 PASS (execution authorized)
```

**Total D10 statistical computation: NONE.** No RNG-consuming code, no Monte Carlo, no confirmatory statistical computation is required at any D10 stage. L2-5 through L2-9 are deterministic/programmatic verification steps (hashing, programmatic tests, code inspection, independent reproduction), not statistical simulation.

**No step bypasses STOP, PAUSED, `can_run_confirmatory`, critic signoff, or the Experiment Gate.**

**No confirmatory or robustness simulation is proposed.**

**Minimalness:** `MINIMAL UNDER DOCUMENTED DEPENDENCIES` — not `STRICTLY MINIMAL`. All dependencies shown are evidence-backed (prerequisites from step specifications). Parallelization opportunities exist (L1-2/3/4; L2-4 with L2-3 under Option A) but cannot be removed without violating documented prerequisites. The four new mandatory verification steps (L2-5 through L2-9) are required by prereg §14, §15, §16 items 5–6 and cannot be omitted.

---

## 10. Compliance confirmation

I confirm that during the preparation of this minimum completion path:
1. No source code was modified.
2. No frozen v1.4.0-AC11 preregistration was modified.
3. No preregistration changes were made.
4. No Runner changes were made.
5. No ExperimentGate was invoked.
6. No Registry mutations occurred.
7. No STOP file was changed (`user_data/autonomous_stop.txt` untouched).
8. No governance changes were made.
9. No task manifest was created or approved (forensic hashes only, marked NOT APPROVED).
10. No confirmatory, diagnostic, development, Monte Carlo, or statistical simulation was run.
11. No RNG-consuming code was executed.
12. No commits or pushes to GitHub were performed.
13. This D10 document (`AC11_D10_MINIMUM_COMPLETION_PATH.md`) was MODIFIED per adjudication F3/F4: added L2-5 through L2-9 mandatory verification steps; parallelized L1-2/3/4; removed L1-6 as prerequisite for L1-7; updated minimalness claim to `MINIMAL UNDER DOCUMENTED DEPENDENCIES`.
14. **Additional modification per D10 implementation package (Sat Dec 05 2026):** L1-7 updated to reflect owner-selected Option A; amendment requirement made explicit; Option B not selected; no seed derivation changes authorized.
15. The two D10 deliverables are `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` and `AC11_D10_MINIMUM_COMPLETION_PATH.md` (this file, modified).

Current governance state remains unchanged:
- Research Status: `PAUSED`
- STOP: `PRESENT`
- `can_run_confirmatory`: `NOT ALLOW`
- D9 critic signoff: `PENDING`
- Layer 3: `NOT AUTHORIZED`

AC-11 is not declared PASS or execution-ready. Layer 1 approval does not authorize execution.

---

## Changelog — D10 implementation package (Sat Dec 05 2026)

| Section | Change | Reason |
|---------|--------|--------|
| L1-7 (§3) | Updated: Option A owner-selected; amendment required but `DRAFT — NOT APPROVED — NOT EFFECTIVE`; Option B not selected; no seed derivation changes authorized | Reflects owner-approved Option A direction |
| §10 compliance confirmation | Added item 14 recording the additional modification | Document change traceability |
| L1-4 (§3) | Updated: M-04 owner-selected Option 1 (`METHOD_INAPPLICABLE`); AC-P6 × subsampling excluded from computation/reporting/PASS; §3.7 extension flagged as owner inference, not explicit clause; raw inventory preserved at 278; working applicable set 275 pending manifest approval | Reflects owner-selected M-04 direction |

---

*End of minimum completion path.*