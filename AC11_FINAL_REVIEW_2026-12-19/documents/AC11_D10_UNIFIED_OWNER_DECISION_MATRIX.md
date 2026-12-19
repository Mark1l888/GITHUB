# AC-11 D10 — Unified Owner Decision Matrix

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Matrix date:** Sat Dec 05 2026  
**Status:** DRAFT — NOT AN OWNER DECISION  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state (current, unchanged):** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.  
**Method:** Read-only inspection, deterministic arithmetic, static source analysis, hash verification. No code executed, no Gate invoked, no simulations/RNG/confirmatory workloads, no modifications to any artifact. No previous D10 document modified.

---

## 1. Purpose and scope

This document consolidates every unresolved decision, blocker, ambiguity and optional improvement found across the D10 forensic source documents into one classified matrix. Each item is assigned exactly one primary category (M / R / H / G) with optional secondary tags. For each item the matrix states: the exact issue; evidence and source references; why it matters; which Layer(s) it blocks; whether it blocks the original AC-11 acceptance objective; the minimum resolution; whether code changes, preregistration amendment, new source manifest/hash, statistical computation, or owner approval are required.

**No item is labeled a blocker merely because it is unresolved.** Each claimed blocker carries an explicit dependency chain.

**No decision is made on the owner's behalf.** Where a genuine owner choice remains, alternatives are presented.

**AC-11 is not declared PASS or execution-ready.** Layer 1 approval does not authorize execution.

---

## 2. Evidence base (sources read)

| Source | Role | Identity / commit |
|--------|------|-------------------|
| Canonical RC2 source tree | `comp_seed`, `derive_dgp_seed`, `DGP_SIZE_VALID_CI`, task builders | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/` at `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` |
| `run_ac11_confirmatory.py` | Serial runner | SHA-256 `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` |
| `run_ac11_confirmatory_parallel.py` | Parallel runner | SHA-256 `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` |
| `ac11_runner_common.py` | Task identity, checkpoint provenance | part of RC2 tree at `fb1ff3a4` |
| `dgp_ac.py` | DGP generators | part of RC2 tree at `fb1ff3a4` |
| Independent Bash audit | Corroboration of 148/278/117/CRN/Stage-18 line numbers | commit `a3f27cf671238564cf5551968520d963de3d8cb7` |
| Frozen preregistration v1.4.0-AC11 | Normative protocol (estimand, acceptance, seeds, governance) | LF-normalized SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| Owner Decisions Log | D1–D9 (authoritative) | git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`, LF SHA-256 `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` |
| D10 forensic reports | Task sets, hashes, 153/148 reconciliation, seed matrix, Option C | `AC11_D10_*.md/json/csv` in this directory |

**Fixed task-set arithmetic (re-verified):**
- Raw RC2 task identities: 278 (beta1=0.0 → 83; 0.10 → 65; 0.20 → 65; 0.40 → 65)
- Protocol-applicable: 275 = 278 − 3 (AC-P6 × subsampling, inapplicable per prereg §3.7)
- Report-only (beta1=0.10): 64 = 65 − 1 (AC-P6 subsampling at 0.10)
- Non-report-only applicable: 211 = 275 − 64
- Applicable subsampling: 23 (within 211)
- Core HAC/bootstrap/wild: 188 = 211 − 23
- Check: 64 + 23 + 188 = 275 ✓
- Unique `(dgp_id, method_name)` seed identities: 148 per series (83 negative + 65 positive)
- Positive task identities: 195 = 65 pairs × 3 beta levels; distinct bootstrap/computation seeds: 195 for positive (one per task identity via `btag = round(beta1_true × 1000)`, distinct across beta levels); 83 for negative at beta1=0.0; total distinct computation seeds per series: 278; bootstrap seeds are NOT shared across effect levels in canonical RC2
- RNG-consuming identities: 117 = 148 − 31 HAC
- Resampling task invocations: 221 = 278 − 57 HAC
- Distinct DGP data seeds per series: 19
- Series A / Series B seed disjointness verified: `|A ∩ B| = 0`

---

## 3. Classification framework

| Category | Meaning | Primary question |
|----------|---------|------------------|
| **M** — Mandatory for original AC-11 | Must be resolved before the original AC-11 protocol can be validly approved, implemented, or executed. | Is this a precondition of the original AC-11 acceptance objective? |
| **R** — Robustness / optional extension | Improvement or additional research question not necessary to complete the original AC-11 acceptance objective. | Can AC-11 complete without this? |
| **H** — Historical / documentary reconciliation | Unresolved historical fact or discrepancy closable by erratum / evidence limitation / superseding owner decision without reconstructing missing artifacts. | Is this about reconstructing the past vs. documenting the present? |
| **G** — Governance authorization | Formal governance requirement that independently blocks execution even if technical/statistical issues are resolved. | Does execution require this governance act? |

An item may carry secondary tags but has exactly one primary category. "Blocks the original AC-11 acceptance objective" means the item must be resolved for AC-11 to reach a valid COMPLETED/PASS determination per preregistration §16.

---

## 4. Consolidated issue matrix

| ID | Issue / decision | Primary category | Original AC-11 required? | Layer blocked | Minimum resolution | Code change? | Prereg amendment? | New manifest/hash? | Statistical compute? | Owner approval? |
|----|------------------|------------------|--------------------------|---------------|--------------------|--------------|-------------------|--------------------|----------------------|-----------------|
| M-01 | Normative task denominator / workload definition (which task set is the approval target: 278 / 275 / 211 / 188) | M | Yes | Layer 1 (and 2) | Owner approves one layered task structure: 275 protocol-applicable / 211 claim-bearing / 188 core acceptance-evaluable; 64 report-only excluded from PASS; 3 AC-P6 × subsampling classified inapplicable | No | No | Yes (approved manifest hash) | No | Yes |
| M-02 | beta1=0.10 report-only treatment: execute+report but exclude from claim-bearing PASS (I2) | M | Yes | Layer 1, Layer 2 | Owner confirms 64 applicable beta1=0.10 tasks are report-only per prereg §2 L59, excluded from claim-bearing PASS; runner applies beta1=0.10 filter | Yes (runner filter) | No | Yes (manifest binding) | No | Yes |
| M-03 | Subsampling execution/reporting/blocker treatment: honest blocker, not forced to PASS (I3, resolved by D4+D5 but execution decision open) | M | Yes | Layer 1, Layer 2 | Owner confirms 23 applicable subsampling tasks reported honestly per DGP×level as documented blockers; subsampling family CANNOT BE MET at n=300 | Yes (runner filter + reporting) | No | Yes (manifest binding) | No | Yes |
| M-04 | AC-P6 × subsampling applicability: 3 entries present in source map but prereg §3.7 excludes subsampling for heavy-tail AC-N8 (which AC-P6 delegates to); owner-selected Option 1 — §3.7 extension to AC-P6 is owner inference, not explicit clause (I4 resolved) | M | Yes | Layer 1, Layer 2 | Owner classifies all 3 AC-P6 × subsampling entries as `METHOD_INAPPLICABLE`, excluded from computation/reporting/PASS; three identities retained in raw inventory (278); working applicable set 275 pending final manifest approval | Possibly (if removed from map) | Possibly (if clarification needed) | Yes (if map changes) | No | Yes |
| M-05 | Exact approved manifest + serialization/order/hash (I6): no 213/278 manifest in prereg; candidate manifest is CANDIDATE/NOT APPROVED with undetermined task_hash | M | Yes | Layer 1, Layer 2 | Owner approves one exact manifest with defined serialization (sorted `f"{dgp_id}\|{kind}\|beta1={beta1}\|{method}"`, join `\n`, trailing `\n`, UTF-8 no BOM, SHA-256 uppercase) bound to prereg LF hash `F79AFAF…5EA2E` | No | No | Yes (approved manifest + hash) | No | Yes |
| M-06 | Runner preregistration reference (corrected): canonical runner references `AC11_PREREGISTRATION_V1_4_0_AC11.md` (`CONFIG["preregistration_filename"]` L158, used L1393); V1_3_0 reference exists only in stale copy `f9601335…`; D10 M-06 claim describes stale copy, not canonical | M | No | Layer 2 | Annotate M-06 as stale-copy artifact; record canonical V1_4_0 reference as source fact; no runner repointing required | No | No | No | No | Yes |
| M-07 | Source identity / manifest + release lock regeneration bound to v1.4.0: Release Locks are v1.4.1-rc3/RC3-DRAFT, not canonical v1.4.0; must bind to frozen prereg hash | M | Yes | Layer 2 | Regenerate source manifest and release lock bound to v1.4.0 LF hash `F79AFAF…5EA2E`; verify all 8 RC2 file hashes | No (manifest only) | No | Yes (source manifest + release lock) | No | Yes |
| M-08 | Deterministic provenance / resume behavior: checkpoint fail-closed validation would REJECT on prereg hash mismatch (V1_3_0 vs V1_4_0) until M-06 resolved | M | Yes | Layer 2 | Resolve via M-06 (repoint to v1.4.0); verify checkpoint provenance fields match corrected prereg hash | Yes (part of M-06) | No | Yes (manifest binding) | No | Yes |
| M-09 | Beta-level seed behavior (corrected): canonical `comp_seed` accepts `beta1_true` via `btag` → bootstrap seeds distinct per beta; `derive_dgp_seed` no beta → DGP data seeds shared; dependence via shared DGP data noise (not shared bootstrap seed); Option A selected | M | Yes | Layer 2 | Option A: retain canonical seed architecture, document data-level sharing dependence, no code change; formal amendment required before interpretation is governed confirmatory design | Option A: No; Option B: Yes | Option A: Yes; Option B: Yes | Option A: No; Option B: Yes | No | Yes |
| M-10 | Seed provenance verification: comp_seed yields 148 unique values per series, not 153; D6's 153 count unsupported; 153/148 discrepancy must be reflected in implementation before Layer 2 readiness | H | No | Layer 2 (seed provenance only) | Via D10 erratum: adopt 148 as RC2 seed identity count, annotate 153 as unsupported/origin unresolved (see H-01/H-02); verify comp_seed mapping against approved manifest | No | No | Yes (manifest binding) | No | Yes |
| R-01 | Option C two-mode design (Mode C1 CRN + Mode C2 independent replications): not required for original AC-11; changes estimand if used confirmatory; useful only as robustness; should be deferred until after original AC-11 | R | No | None (deferred) | Defer; owner decides post-AC-11 whether to adopt; if adopted, specify confirmatory vs robustness role, multiplicity, replication ID | Yes (if implemented) | Yes (if implemented) | Yes (if implemented) | Yes (if implemented) | Yes |
| R-02 | Per-effect-level statistical independence via `derive_dgp_seed` change: changing only `comp_seed` is insufficient (shared data noise persists); conditional on Option B with independence goal | R | No | Layer 2 (conditional) | Owner decides whether to change both `comp_seed` and `derive_dgp_seed` or accept shared data noise under Option A semantics | Yes (if Option B + independence) | Yes (if Option B + independence) | Yes (if implemented) | No | Yes |
| R-03 | Replication ID / multiple replications per cell: not in v1.4.0; needed only if multiple independent replications of the same cell are desired | R | No | None (deferred) | Defer; owner decision post-AC-11 | Yes (if implemented) | Yes (if implemented) | Yes (if implemented) | Yes (if implemented) | Yes |
| R-04 | Multiplicity control strategy for cross-beta contrasts / per-cell coverage: not specified in v1.4.0; Holm-Bonferroni valid under arbitrary dependence but not preregistered | R | No | None (not required for original AC-11 per-cell coverage) | Defer; owner decision if cross-beta contrasts or per-cell FWER needed post-AC-11 | No | Yes (if implemented) | No | No | Yes |
| R-05 | Wall-clock / compute benchmarking for robustness simulations: no benchmark data; runner not executed; not required for AC-11 | R | No | None | No action required for original AC-11 | No | No | No | No | No |
| H-01 | Historical origin of D6's 153 count: D6 line 117 states "153 compute cells each" but no itemized 153-cell enumeration exists; missing 2026-11-29 D6 seed-verification script/console output; Stage 18 `serial:126/parallel:153` contradicted as compute counts (source line numbers) | H | No | Layer 2 (via M-10 seed provenance only; documentable without resolving origin) | Append-only owner erratum preserves D6 verbatim, annotates 153 as "unsupported, origin unverified, no artifact", adopts 148 as RC2 seed identity count, leaves historical origin unresolved | No | No | No | No | Yes |
| H-02 | Provenance of the missing 2026-11-29 verification process: referenced by Bash audit; not present in any local artifact or repository version | H | No | None (document as missing evidence) | Document precisely as missing evidence in the erratum; do not reconstruct | No | No | No | No | Yes |
| H-03 | Formal authority to supersede or qualify D6's 153 count: Owner Decisions Log is append-only (D6 remains verbatim); a new D10 erratum can supersede for the RC2 seed identity scheme without editing D6 | H | No | Layer 2 (via M-10) | Owner records D10 erratum in Owner Decisions Log (append-only) clarifying that 148 governs RC2 seed identity and 153 is historical documentation only | No | No | No | No | Yes |
| G-01 | STOP file present: `user_data/autonomous_stop.txt` contains "STOP"; D8 requires it addressed before execution | G | Yes | Layer 3 | Address STOP per governance (owner decision); do not bypass or remove without authority | No | No | No | No | Yes |
| G-02 | Research Status `PAUSED`: prereg §20 requires it lifted from PAUSED before confirmatory execution | G | Yes | Layer 3 | Owner lifts Research Status from PAUSED | No | No | No | No | Yes |
| G-03 | `can_run_confirmatory` = `NOT ALLOW`: must be `ALLOW` before execution; prereg §20 | G | Yes | Layer 3 | Set `can_run_confirmatory` = `ALLOW` | No | No | No | No | Yes |
| G-04 | D9 critic signoff `PENDING`: independent critic signoff = `APPROVED` mandatory before execution; self-assignment prohibited | G | Yes | Layer 3 | Independent critic reviews primary data, code, formulas, evidence; signoff = `APPROVED` | No | No | No | No | Yes (critic + owner) |
| G-05 | No D10 entry in Owner Decisions Log: log contains exactly D1–D9; D10 decisions must be recorded to be authoritative | G | Yes | Layer 1 (recording), Layer 3 (recognition) | Owner records D10 decisions in Owner Decisions Log (append-only) after decisions are made | No | No | No | No | Yes |

**Category totals:** M = 9, R = 5, H = 4, G = 5. Total = 23 issues. (M-10 reclassified from M to H per adjudication F2.)

---

## 5. Detailed issue entries

### M-01 — Normative task denominator / workload definition

- **Exact issue:** No D1–D9 entry and no preregistration line defines a normative task denominator or approved workload count. D6 states "153 compute cells each" but defines no denominator. The preregistration defines 42 DGP×effect cells × 12 methods but no task count. Candidate sets reconstructed: 278 raw / 275 protocol-applicable / 211 claim-bearing / 188 core acceptance-evaluable / 64 report-only / 23 subsampling / 3 inapplicable.
- **Evidence:** `AC11_D10_OWNER_DECISION_DRAFT.md` §3 (D1–D9 issue flags: I1=NO for all); TRACK_G_DECISIONS.md §2 (I1 unresolved); TRACK_P_PREREG_MANIFESTS.md §2.1 (strings "213" and "278" occur zero times in prereg); `AC11_D10_TASK_INVENTORY.csv` (278 rows); `AC11_D10_TASK_SETS.json`; `AC11_D10_TASK_SET_HASHes.json`.
- **Why it matters:** Without an owner-approved denominator, there is no definition of what constitutes "the workload" for PASS/FAIL/BLOCKED evaluation per prereg §16. Layer 2 cannot implement filters, and Layer 3 cannot authorize execution against an undefined target.
- **Blocks Layer 1:** Yes (manifest approval target undefined).
- **Blocks Layer 2:** Yes (runner filters require an approved set).
- **Blocks Layer 3:** No (independent governance gate).
- **Blocks original AC-11 acceptance objective:** Yes (§16 COMPLETED requires a defined evaluable set).
- **Minimum resolution:** Owner approves the layered structure: 275 protocol-applicable per series as total eligible inventory; 64 report-only (beta1=0.10) executed+reported but excluded from claim-bearing PASS; 211 non-report-only applicable as claim-bearing workload; 23 applicable subsampling as blocker-reporting; 188 core HAC/bootstrap/wild as core acceptance-evaluable; 3 AC-P6 × subsampling as `METHOD_INAPPLICABLE`.
- **Code change:** No (manifest definition only).
- **Preregistration amendment:** No (prereg does not define a count; selecting among verified sets is interpretation, not amendment). Note: the AC-P6 × subsampling "inapplicable" classification (3 entries excluded from 278 to get 275) relies on extending §3.7 (which names AC-N6/N8/N12) to AC-P6 — this extension is owner inference (F5), not an explicit preregistration clause.
- **New source manifest/hash:** Yes (approved manifest + serialization hash required as part of M-05).
- **Statistical computation:** No (deterministic counting already complete).
- **Owner approval:** Yes.

### M-02 — beta1=0.10 report-only treatment

- **Exact issue:** 65 beta1=0.10 tasks exist in the source map; prereg §2 L59 designates beta1=0.10 as "exploratory (report only)". No D1–D9 entry addresses beta1=0.10 treatment (I2=NO for all D1–D9). One beta1=0.10 task (AC-P6 × subsampling) is inapplicable per §3.7, leaving 64 applicable report-only tasks.
- **Evidence:** TRACK_P_PREREG_MANIFESTS.md §2 (L59 verbatim: "β₁=0.10 exploratory (report only)"); `AC11_D10_OWNER_DECISION_DRAFT.md` §5 (I2 unresolved; 64 report-only); `AC11_D10_TASK_INVENTORY.csv` (is_beta010 flag).
- **Why it matters:** Defines the PASS denominator. Including report-only tasks in PASS would contradict prereg §2 L59 and dilute the confirmatory claim. Excluding them from execution entirely would waste verified work and reduce transparency.
- **Blocks Layer 1:** Yes (PASS denominator definition).
- **Blocks Layer 2:** Yes (runner must apply beta1=0.10 filter to mark report-only).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** Yes (acceptance is evaluated on claim-bearing work; report-only status determines denominator).
- **Minimum resolution:** Owner confirms the 64 applicable beta1=0.10 tasks remain report-only (exploratory), are executed and reported for transparency, and are excluded from claim-bearing PASS evaluation, consistent with prereg §2 L59.
- **Code change:** Yes (runner beta1=0.10 filter; report-only flag in output).
- **Preregistration amendment:** No (prereg already designates report-only).
- **New source manifest/hash:** Yes (manifest must record report-only classification).
- **Statistical computation:** No.
- **Owner approval:** Yes.

### M-03 — Subsampling execution/reporting/blocker treatment

- **Exact issue:** 23 applicable subsampling tasks exist (within the 211 set; none at beta1=0.10 since subsampling at 0.10 is report-only/inapplicable). Prereg §5.2/§6 states the subsampling family CANNOT BE MET at n=300 — documented blocker, honest reporting, not forced to PASS. D4+D5 resolve I3 for scope and reporting, but the execution decision (recompute vs. document from existing evidence) remains open.
- **Evidence:** TRACK_P_PREREG_MANIFESTS.md §2 (L154–158, L175 verbatim); `AC11_D10_OWNER_DECISION_DRAFT.md` §7 (3 AC-P6 entries; subsampling analysis); `AC11_D10_TASK_SETS.json` (`23_applicable_subsampling`).
- **Why it matters:** The subsampling family requirement is a prereg §6 method-family requirement (HAC AND bootstrap AND wild-bootstrap each ≥1 passing; subsampling cannot be met). Honest blocker documentation is required for COMPLETED per §16 item 8.
- **Blocks Layer 1:** Yes (reporting approach must be approved).
- **Blocks Layer 2:** Yes (runner subsampling filter + blocker reporting logic).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** Yes (genuine failures must be documented as blockers, not forced to PASS).
- **Minimum resolution:** Owner confirms the 23 applicable subsampling tasks (beta1=0.2/0.4) are executed and reported honestly per DGP×confidence level as documented blockers per §5.2; the subsampling family blocker is recorded, not forced to PASS. Beta1=0.10 subsampling (1 task, AC-P6) is report-only/inapplicable.
- **Code change:** Yes (runner subsampling filter; honest FAIL reporting).
- **Preregistration amendment:** No.
- **New source manifest/hash:** Yes (manifest records subsampling classification).
- **Statistical computation:** No (document blocker from existing prereg evidence; execution of subsampling tasks would be compute but is not required to close D10 — the blocker is already documented in prereg §5.2).
- **Owner approval:** Yes.

### M-04 — AC-P6 × subsampling applicability (OWNER-SELECTED: Option 1, METHOD_INAPPLICABLE)

- **Exact issue:** 3 AC-P6 × subsampling entries appear in `DGP_SIZE_VALID_CI` (lines 469/478/487) at beta1=0.10/0.20/0.40. AC-P6 delegates to `dgp_AC_N8_heavy_tails` (heavy-tail, df=5). Prereg §3.7 excludes subsampling for AC-N6/N8/N12 at n=300 ("simple structures only") but does not explicitly name AC-P6. AC-P6 inherits AC-N8's heavy-tail structure yet includes subsampling at all 3 beta levels. I4 resolved by owner decision M-04: §3.7 extension to AC-P6 is owner inference, not an explicit preregistration clause.
- **Owner decision:** Option 1 selected — all 3 AC-P6 × subsampling entries classified `METHOD_INAPPLICABLE`, excluded from computation/reporting/PASS. Three identities retained in raw inventory (278); none deleted, hidden, or erased. Working applicable task-set count: 275 (278 − 3), pending final manifest approval.
- **Evidence:** `AC11_D10_OWNER_DECISION_DRAFT.md` §7 (3 entries table; applicability analysis); `AC11_D10_M04_OWNER_DECISION_RECORD.md` (full M-04 record); TRACK_P_PREREG_MANIFESTS.md §2 (L112–125 §3.7 verbatim); `AC11_D10_FORENSIC_REPORT.md` §4; `AC11_D10_TASK_INVENTORY.csv` (inapplicable flag).
- **Why it matters:** 3 task identities now have resolved acceptance status (`METHOD_INAPPLICABLE`). Excluding them from PASS protects task-map integrity under the owner's interpretation.
- **Blocks Layer 1:** Yes (task-map integrity / denominator).
- **Blocks Layer 2:** Yes (runner must know whether to compute/exclude these 3 tasks).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** Yes (acceptance-evaluable set depends on correct applicability classification).
- **Minimum resolution:** Owner classifies all 3 AC-P6 × subsampling entries as `METHOD_INAPPLICABLE` per owner-approved applicability interpretation extending §3.7 to AC-P6 via AC-N8 delegation; excludes them from computation/reporting/PASS; acknowledges the extension is owner inference (not explicit clause), not undisputed protocol-defined. Preserves the three identities in raw inventory for transparent reporting.
- **Code change:** Possibly (if entries removed from source map — not done; identities preserved in inventory).
- **Preregistration amendment:** Possibly (if normative clarification required). Note: the exclusion of AC-P6 × subsampling per §3.7 is an owner inference — §3.7 explicitly names AC-N6/N8/N12, not AC-P6. The extension to AC-P6 (which delegates to `dgp_AC_N8_heavy_tails`) is reasoned but not an explicit preregistration clause (F5 adjudication).
- **New source manifest/hash:** Yes (if map/classification changes — manifest approval pending, M-05).
- **Statistical computation:** No.
- **Owner approval:** Yes — Option 1 owner-selected.

### M-05 — Exact approved manifest + serialization/order/hash

- **Exact issue:** No 213/278 manifest exists in the preregistration (strings occur zero times). Release Locks (task_count=278) are v1.4.1-rc3/RC3-DRAFT, not canonical v1.4.0. Candidate Task Manifest (task_count=213) is `CANDIDATE - NOT APPROVED, NOT CANONICAL` with `task_hash=a94edd78…` whose serialization is undetermined (not reproduced by any tested serialization). New forensic hashes computed (278/275/211/188/64/23/3) are NOT approved.
- **Evidence:** TRACK_P_PREREG_MANIFESTS.md §3–4 (Release Locks, Candidate Manifest details, task_hash UNKNOWN); `AC11_D10_OWNER_DECISION_DRAFT.md` §6 (hashes table; limitation note); `AC11_D10_TASK_SET_HASHes.json` (new forensic hashes, status NOT APPROVED).
- **Why it matters:** Layer 2 implementation must bind to an approved manifest; checkpoint provenance and resume validation depend on manifest/hash matching. An undetermined task_hash cannot be verified as an integrity anchor.
- **Blocks Layer 1:** Yes (manifest approval is the Layer 1 deliverable).
- **Blocks Layer 2:** Yes (implementation target undefined).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** Yes (§16 COMPLETED item 5 requires SHA-256 fixation before confirmatory calculations).
- **Minimum resolution:** Owner approves one exact task manifest (recommended: 213-task claim-bearing manifest with defined serialization) with serialization rule: identity strings `f"{dgp_id}\|{kind}\|beta1={beta1_true}\|{method_name}"`, sorted lexicographically (Python `sorted()`), joined with `\n`, one trailing `\n`, UTF-8 without BOM, SHA-256 uppercase hex. Manifest bound to prereg LF hash `F79AFAF…5EA2E`. Candidate `task_hash=a94edd78…` recorded as cross-reference only, not verified binding.
- **Code change:** No.
- **Preregistration amendment:** No.
- **New source manifest/hash:** Yes (approved manifest hash is the deliverable).
- **Statistical computation:** No (deterministic hashing already complete).
- **Owner approval:** Yes.

### M-06 — Runner preregistration reference (corrected: canonical references V1_4_0, not V1_3_0)

- **Exact issue (corrected per canonical source `ddb5e58c…`):** The canonical runner `run_ac11_confirmatory.py` (`D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py`, SHA-256 `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f`) references frozen v1.4.0-AC11: `CONFIG["preregistration_filename"] = "AC11_PREREGISTRATION_V1_4_0_AC11.md"` (line 158), used at runtime via `protocol=CONFIG["preregistration_filename"]` (line 1393). `code_version`/`schema_version` are `v1.4.1-rc1`. The V1_3_0 reference (`protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` at line 1154) exists **only** in the stale copy `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` (SHA-256 `f9601335…`, `code_version = "v1.3.0-AC11-rc1"`, seed `confirm_A = 2026112703`). The D10 M-06 claim describes that stale copy, not the canonical source. The V1_4_0 preregistration file exists and is hash-verified (`F79AFAF…5EA2E`).
- **Evidence:** Canonical runner source lines 158, 1393; repository `AC11_SOURCE_MANIFEST_SHA256.json`; `AC11_REVIEW_HANDOFF_INDEX.md` FILE 018; `AC11_PREREGISTRATION_SHA256.txt`; external audit package `00_README_AND_SOURCE_INDEX.md` (critical discrepancies section).
- **Why it matters:** The canonical runner already implements the frozen v1.4.0 preregistration reference. The D10 M-06 "mismatch" is a stale-copy artifact and does not apply to canonical source. No repointing of the canonical runner is required for the preregistration reference (M-06 resolved as "no action on canonical source").
- **Blocks Layer 1:** No.
- **Blocks Layer 2:** No (canonical source already references V1_4_0).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** No (canonical source already V1_4_0-referencing).
- **Minimum resolution:** Annotate D10 M-06 as describing a stale copy (`f9601335…`), not canonical; record canonical V1_4_0 reference as the source fact. No runner code change required for the prereg reference.
- **Code change:** No (canonical already correct).
- **Preregistration amendment:** No.
- **New source manifest/hash:** No (canonical hash `ddb5e58c…` already recorded).
- **Statistical computation:** No.
- **Owner approval:** Yes (to annotate M-06 as stale-copy artifact).

### M-07 — Source manifest + release lock regeneration bound to v1.4.0

- **Exact issue:** All 3 Release Locks bind to `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` (task_count=278), not frozen v1.4.0-AC11. The frozen prereg hash `F79AFAF…5EA2E` is recorded only externally in SHA-256 fixation sidecars. Code manifest hash `28913cf6…` (D1/D7) covers RC2 code but the release lock is not v1.4.0-bound.
- **Evidence:** TRACK_P_PREREG_MANIFESTS.md §3 (Release Lock provenance table); `AC11_D10_FORENSIC_REPORT.md` §6 (RL1/RL2/RL3 table; BLK-09: "lock must be regenerated after remediation"); TRACK_G_DECISIONS.md (D7 I6=YES via code manifest hash).
- **Why it matters:** D7 requires preregistration SHA-256 and code manifest hash fixed before any confirmatory calculation. A release lock bound to RC3 draft, not v1.4.0, cannot serve as the v1.4.0 execution anchor.
- **Blocks Layer 1:** No.
- **Blocks Layer 2:** Yes (release lock is the execution anchor).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** Yes (pre-execution hash fixation per §16 item 5).
- **Minimum resolution:** Regenerate source manifest (all 8 RC2 file hashes verified against `fb1ff3a4`) and release lock bound to v1.4.0 LF hash `F79AFAF…5EA2E`, with task_count matching the approved manifest (M-05).
- **Code change:** No (manifest/lock regeneration, not source modification).
- **Preregistration amendment:** No.
- **New source manifest/hash:** Yes (source manifest + release lock).
- **Statistical computation:** No.
- **Owner approval:** Yes.

### M-08 — Deterministic provenance / resume behavior

- **Exact issue:** Checkpoint fail-closed validation is implemented (`ac11_runner_common.py` lines 139–164) but a prereg hash mismatch (V1_3_0 vs V1_4_0) would cause resume REJECT. Until M-06/M-07 are resolved, provenance validation cannot pass against the frozen prereg.
- **Evidence:** `AC11_D10_OWNER_DECISION_DRAFT.md` §10 (Layer 2 table: "prereg hash mismatch (V1_3_0 vs V1_4_0) would cause resume REJECT"); `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §6.5 (checkpoint fields).
- **Why it matters:** Resume/checkpoint integrity is part of D1/D7 manifest provenance requirements. A REJECT on resume halts execution.
- **Blocks Layer 1:** No.
- **Blocks Layer 2:** Yes (readiness requires passing provenance validation).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** Yes (checkpoint/resume provenance is part of valid execution).
- **Minimum resolution:** Resolved transitively by M-06 (repoint to v1.4.0) and M-07 (regenerate lock bound to v1.4.0). Verify checkpoint provenance fields (`base_seed`, `series`, `source_content_hash`, `prereg_hash`, `code_version`, `config`, `execution_mode`, `series_seed`, `task_manifest_hash`) match corrected values.
- **Code change:** Yes (part of M-06 runner changes).
- **Preregistration amendment:** No.
- **New source manifest/hash:** Yes (manifest binding).
- **Statistical computation:** No.
- **Owner approval:** Yes (via M-06 decision).

### M-09 — Beta-level seed behavior (Option A owner-selected; corrected per canonical source `ddb5e58c…`)

- **Exact issue (corrected per canonical source):** Canonical `run_ac11_confirmatory.py` (`D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py`, SHA-256 `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f`, lines 239–253) defines `comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0)` — **4 parameters WITH `beta1_true`**, via `btag = int(round(beta1_true × 1000))`. Every call site passes `cfg["beta1_true"]`. Bootstrap seeds are **distinct** across the three effect levels (e.g., Series A / AC-P1 / block_bootstrap_studentized: beta1=0.10 → 725041364; 0.20 → 725041464; 0.40 → 725041664; beta1=0.0 → 725041264 shown for formula illustration only — AC-P1 has no beta=0 task, so that value is hypothetical). `derive_dgp_seed(base_seed, tag)` (lines 203–205) has **no beta input**, so the DGP data seed is **shared** across effect levels — shared noise stream, different `beta1_true` signal. The three positive effect levels are **dependent through shared DGP data noise** (not through a shared bootstrap seed; there is no bootstrap-level CRN in canonical RC2). Frozen v1.4.0 Element 20 (L74) defines comp_seed without beta; line 262 task identity includes beta1; the preregistration never states whether effect levels share or must not share a seed. Seed sharing across beta is UNSPECIFIED at the data level; bootstrap-level distinctness is an implementation fact of canonical RC2.
- **Owner decision:** **Option A selected.** The owner retains canonical RC2 seed architecture. Data-level sharing acceptance is intentional (shared DGP data seed → shared noise stream → dependent effect levels). The three positive effect levels are dependent (not independent evidence) and must not be counted as independent evidence in multiplicity or inferential claims. Neither 65 nor 195 is adopted as a multiplicity denominator. No code changes to `comp_seed`, `derive_dgp_seed`, or RC2 runners are authorized (canonical RC2 already derives distinct bootstrap seeds per beta).
- **Evidence:** Canonical runner source lines 203–253, 725–816; repository `AC11_SOURCE_MANIFEST_SHA256.json`; `AC11_REVIEW_HANDOFF_INDEX.md` FILE 018; `AC11_D10_SEED_DECISION_MATRIX.md` §2–4 (updated); `AC11_D10_OPTION_B_IDENTITY_CONSISTENCY_CHECK.md` §4–5; `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §2.8, §3–5; TRACK_P_PREREG_MANIFESTS.md §2 (L74 Element 20, L262 task identity); `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` (owner Option A selection); `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` §3.1–3.2 (amendment draft — `DRAFT — NOT APPROVED — NOT EFFECTIVE`).
- **Why it matters:** This is the central seed-design question. It determines whether the three positive effect levels can be counted as independent evidence (they cannot — dependence via shared DGP data noise), how multiplicity is applied (no ~65 or 195 denominator — neither preregistered), and whether implementation requires code changes. Under Option A, no code change is needed; documentation and a formal amendment are required. The earlier D10 claim that bootstrap seeds are shared (CRN) is factually incorrect for canonical source; the dependence conclusion remains valid via the corrected mechanism (shared DGP data noise).
- **Blocks Layer 1:** No (task sets independent of seed scheme).
- **Blocks Layer 2:** Yes (seed identity scheme now determined as Option A; formal amendment required before CRN/data-sharing interpretation is governed confirmatory design).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** Yes (Layer 2 implementation readiness is a precondition to execution; the dependence must be documented for valid multiplicity/inference; amendment required).
- **Minimum resolution:** Option A selected by owner. Required: (a) formal preregistration amendment/addendum to v1.4.0-AC11 recording data-level sharing acceptance as intentional, stating beta-level dependence via shared DGP data noise, specifying no preregistered multiplicity rule (neither 65 nor 195), and confirming COMPLETED criteria evaluated per-cell with Series A and Series B as independent series; (b) documentation and analysis-plan changes preserving the corrected data-sharing interpretation. Option B is not selected; no seed derivation changes authorized unless later evidence establishes necessity.
- **Code change:** Option A: No. Option B: Not selected.
- **Preregistration amendment:** Option A: Yes (required — amendment draft at `AC11_D10_FORMAL_AMENDMENT_DRAFT.md`, `DRAFT — NOT APPROVED — NOT EFFECTIVE`). Option B: Not selected.
- **New source manifest/hash:** Option A: No (canonical hash `ddb5e58c…` already recorded). Option B: Not selected.
- **Statistical computation:** No (deterministic seed arithmetic verified; no simulation needed).
- **Owner approval:** Yes — Option A selected by owner; amendment approval still pending.

### M-10 — Seed provenance verification (153 vs 148 technical) — RECLASSIFIED M → H

- **Exact issue:** Canonical `comp_seed` (with `btag = round(beta1_true × 1000)`) yields 278 unique computation seeds per series (one per task identity, distinct across beta levels). 148 is the count of unique `(dgp_id, method_name)` pairs, not seed values; neither 148 nor 153 is the canonical comp_seed value count. D6's "153 compute cells each" is unsupported (no enumeration). The 153/148 discrepancy must be reflected in implementation before Layer 2 can declare the comp_seed mapping verified. The two counts are NOT directly comparable (different units of analysis; possibly different source versions).

- **SHA-256 discrepancy (source identity):** The D10-recorded `run_ac11_confirmatory.py` hash `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` matches only a **stale, non-canonical copy** (`AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py`, V1_3_0-based, `comp_seed` WITHOUT `beta1_true`, seed `confirm_A = 2026112703`). The canonical source hash, verified against the repository's own `AC11_SOURCE_MANIFEST_SHA256.json` (`_manifest_hash = e86c052e…`) and `AC11_REVIEW_HANDOFF_INDEX.md` FILE 018, is `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` (`D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py`, V1_4_0-referencing, `comp_seed` WITH `beta1_true`/`btag`, seed `confirm_A = 555774268`). A third distinct copy exists at `AC11_STAGE23_WORK\code\run_ac11_confirmatory.py` (SHA-256 `d98c0bde…`). The discrepancy is caused by a different file copy / different source revision, not line-ending differences (all files UTF-8). Historical hash `f9601335…` is preserved as superseded evidence; canonical identity is `ddb5e58c…`.
- **Evidence:** `AC11_D10_153_VS_148_RECONCILIATION.md` (148 reproducible; 153 not reconstructable); `AC11_D10_153_VS_148_SETS.json` / `AC11_D10_153_VS_148_HASHES.json`; `AC11_D10_BASH_AUDIT_INTEGRATION.md` §6 (Stage 18 line numbers contradicted); TRACK_G_DECISIONS.md §3 (148 not found as standalone count anywhere; 153 reproducible from D6).
- **Why it matters:** D6's seed-independence statement ("cross-series value spaces fully disjoint") references 153 cells, but canonical `comp_seed` produces 278 distinct computation seeds per series (via `btag`), while 148 is the count of unique `(dgp_id, method_name)` pairs. The statement cannot be verified as written for 153. Implementation must reflect the verified canonical mapping (278 task identities / 278 computation seeds / 148 pairs). This is a Layer 2 blocker only (seed provenance verification) — Layer 1 task-set approval (278/275/211/188/64/23/3) does not depend on reconciling 153 vs 148.
- **Blocks Layer 1:** No (task sets independently verified).
- **Blocks Layer 2:** Yes (seed-provenance and comp_seed mapping cannot be verified until 153 is explained/documented).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** No — the discrepancy is documentary, not a precondition of the original AC-11 acceptance objective. It blocks Layer 2 implementation readiness only, closable by append-only erratum without reconstructing the missing 153 artifact.
- **Classification rationale:** Reclassified from M to H per adjudication F2. The M category means "Must be resolved before the original AC-11 protocol can be validly approved, implemented, or executed." M-10 does not block the original acceptance objective; it blocks Layer 2 seed provenance only. H (historical/documentary) is the correct primary class, with Layer 2 secondary impact.
- **Minimum resolution:** Via owner D10 erratum (H-01/H-03): adopt 148 as the reproducible RC2 seed identity count; annotate D6's 153 as "unsupported, origin unverified, no artifact"; verify comp_seed mapping against the approved manifest (148 identities, 0 within-series collisions, cross-series disjointness `|A ∩ B| = 0`). Do not invent a 153→148 transformation.
- **Code change:** No.
- **Preregistration amendment:** No.
- **New source manifest/hash:** Yes (manifest records 148 identity scheme).
- **Statistical computation:** No (deterministic arithmetic already verified).
- **Owner approval:** Yes.

---

### R-01 — Option C two-mode design (robustness)

- **Exact issue:** Option C (Mode C1 CRN paired design + Mode C2 independent replications) is technically feasible but statistically coherent only if the two modes are strictly separated in purpose, estimand, and inference. It is NOT required for original AC-11. It changes the estimand if used confirmatorily (C1 → paired coverage contrast `Δ_cov(b_a, b_b)`, not absolute coverage). It is useful only as robustness. It should be deferred until after original AC-11. Its two modes can share the same task grid without being treated as independent evidence. Its compute cost (~2× 278 task identities per series if both run) is not justified by a clearly defined additional question for original AC-11.
- **Evidence:** `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §1 (executive verdict), §7 (alternatives), §10 (compute formula), §11 (frozen v1.4.0 compatibility), §14 (recommendation).
- **CRN variance claim (verification):** CRN reduces `Var(p̂_b1 − p̂_b2) = Var(p̂_b1) + Var(p̂_b2) − 2·Cov(p̂_b1, p̂_b2)` only when `Cov > 0` (positive coupling). It does NOT reduce `Var(p̂_b)` for absolute levels. It can increase variance of differences under adverse coupling. Do not state unconditional variance reduction.
- **Estimand vs sampling design (verification):** C1 and C2 can both estimate the same absolute coverage parameter under different randomization structures; C1 additionally enables paired cross-beta contrasts. C1's estimand for cross-beta comparison is a contrast (difference), C2's is an absolute level. They are different estimands when C1 is used for contrasts. The distinction must be maintained: estimand (what is estimated) ≠ sampling design (how randomness is assigned).
- **Blocks Layer 1:** No.
- **Blocks Layer 2:** No (deferred).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** No.
- **Minimum resolution:** Defer. Owner decides post-AC-11 whether to adopt Option C as exploratory/robustness only; never as confirmatory under frozen v1.4.0 without amendment.
- **Code change:** Yes (if implemented).
- **Preregistration amendment:** Yes (if implemented).
- **New source manifest/hash:** Yes (if implemented).
- **Statistical computation:** Yes (if implemented; ~2× compute).
- **Owner approval:** Yes (deferral is a decision).

### R-02 — Per-effect-level independence via `derive_dgp_seed` (conditional on Option B)

- **Exact issue:** If Option B is chosen with a per-effect-level independence goal, changing only `comp_seed` (bootstrap seed) is insufficient because `derive_dgp_seed(base_seed, tag)` also lacks beta and the DGP data seed is shared across effect levels. Both paths must be addressed, or shared data noise must be explicitly accepted under Option A semantics. Changing only `comp_seed` creates a misleading appearance of independence.
- **Evidence:** `AC11_D10_SEED_DECISION_MATRIX.md` §4 (Option B "Review derive_dgp_seed"); `AC11_D10_OPTION_B_IDENTITY_CONSISTENCY_CHECK.md` §7 ("即使 with modified comp_seed, derive_dgp_seed continues not accepting beta"); `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §5.2, §12.7.
- **Why it matters:** A partial fix (bootstrap-only) would falsely suggest independent effect levels while data noise remains shared, invalidating independence-based multiplicity claims.
- **Blocks Layer 1:** No.
- **Blocks Layer 2:** Conditional (only if Option B + independence goal selected).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** No (Option A avoids this entirely).
- **Minimum resolution:** Owner decides, if Option B is selected, whether to (a) change both `comp_seed` and `derive_dgp_seed` to include beta (and replication ID if applicable), or (b) accept shared data noise and document dependence (Option A semantics). No implementation recommended by this document.
- **Code change:** Yes (if Option B + both paths).
- **Preregistration amendment:** Yes (if Option B).
- **New source manifest/hash:** Yes (if implemented).
- **Statistical computation:** No.
- **Owner approval:** Yes (conditional).

### R-03 — Replication ID / multiple replications per cell

- **Exact issue:** No replication ID exists in v1.4.0 seed identity. Multiple independent replications of the same `(DGP, beta, method)` cell require a replication ID in the seed identity to avoid seed collision (identical results, not independent replications). Needed only if multiple replications per cell are desired for between-replication variance estimation.
- **Evidence:** `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §5.4–5.5, §6.3.
- **Why it matters:** Without replication ID, repeated runs of the same cell collide on the same seed → pseudoreplication risk. With replication ID, each replication gets a distinct seed, enabling aggregation (mean coverage, SE of mean).
- **Blocks Layer 1:** No.
- **Blocks Layer 2:** No (deferred).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** No.
- **Minimum resolution:** Defer; owner decision post-AC-11 if multiple replications per cell are desired.
- **Code change:** Yes (if implemented).
- **Preregistration amendment:** Yes (if implemented).
- **New source manifest/hash:** Yes (if implemented).
- **Statistical computation:** Yes (if implemented; scales with R_rep).
- **Owner approval:** Yes.

### R-04 — Multiplicity control strategy for cross-beta contrasts / per-cell coverage

- **Exact issue:** Frozen v1.4.0 specifies no multiplicity-control strategy for cross-beta contrasts or per-cell coverage across modes. Holm-Bonferroni (implemented in `stats_ac.py` L1060–1094) is valid under arbitrary dependence but not preregistered. Under CRN, the effective number of independent cross-beta tests is closer to 65 (one per pair), not 195.
- **Evidence:** `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §4.4, §9.3; TRACK_P_PREREG_MANIFESTS.md §2 (no multiplicity rule in prereg).
- **Why it matters:** Needed only if cross-beta contrasts or FWER control across many cells becomes part of the confirmatory claim. Not required for original AC-11's per-cell coverage validation.
- **Blocks Layer 1:** No.
- **Blocks Layer 2:** No.
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** No.
- **Minimum resolution:** Defer; owner decision post-AC-11 if contrasts/FWER needed.
- **Code change:** No (Holm-Bonferroni already implemented; preregistration of strategy only).
- **Preregistration amendment:** Yes (if implemented).
- **New source manifest/hash:** No.
- **Statistical computation:** No.
- **Owner approval:** Yes.

### R-05 — Wall-clock / compute benchmarking

- **Exact issue:** No wall-clock time estimate exists; the runner has not been executed; no benchmark data. Not required for AC-11 approval.
- **Evidence:** `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §10.4 (wall-clock not estimated); `AC11_D10_FORENSIC_REPORT.md` (read-only; no code executed).
- **Why it matters:** Useful for planning robustness runs, irrelevant to original AC-11 decision gates.
- **Blocks:** None.
- **Minimum resolution:** None required for original AC-11.
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: No.

---

### H-01 — Historical origin of D6's 153 count

- **Exact issue:** D6 line 117 states "153 compute cells each; cross-series value spaces fully disjoint." No itemized 153-cell enumeration, breakdown, or derivation table exists in any local artifact, repository version, or committed file. The missing artifact is the 2026-11-29 D6 seed-verification script/console output. Stage 18 `serial:126/parallel:153` are source line numbers (consumed seed literal `2026112703`), contradicted as compute counts; Stage 18 (2026-12-03) post-dates D6 (2026-11-29). No historical source version yields 153.
- **Evidence:** `AC11_D10_153_VS_148_RECONCILIATION.md` §4; `AC11_D10_BASH_AUDIT_INTEGRATION.md` §2.2, §6; TRACK_G_DECISIONS.md §3; `AC11_D10_153_VS_148_SETS.json` (`d6_153_set` reconstructable=false).
- **Why it matters:** The historical provenance of 153 is unresolved but does not invalidate the reproducible current source evidence (148 from v1.4.0 RC2 map). It can be closed documentarily via erratum without reconstructing the missing artifact, unless governance requires otherwise (it does not).
- **Blocks Layer 1:** No.
- **Blocks Layer 2:** Indirectly (via M-10 seed provenance; closable by documentation).
- **Blocks Layer 3:** No.
- **Blocks original AC-11 acceptance objective:** No.
- **Minimum resolution:** Append-only owner erratum preserving D6 verbatim, annotating 153 as "unsupported, origin unverified, no artifact", adopting 148 as RC2 seed identity count, explicitly leaving the historical origin of 153 unresolved.
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: Yes.

### H-02 — Provenance of missing 2026-11-29 verification process

- **Exact issue:** The 2026-11-29 D6 seed-verification process (script/console output that produced "153 cells") is referenced by the Bash audit but not present in any local artifact or repository version.
- **Evidence:** `AC11_D10_BASH_AUDIT_INTEGRATION.md` §4 (could not be verified locally); TRACK_G_DECISIONS.md §3.
- **Why it matters:** Documents the limit of evidence. Should be recorded as missing evidence, not used to cast doubt on reproducible current source evidence.
- **Blocks:** None directly (documentary).
- **Minimum resolution:** Document precisely as missing evidence in the erratum.
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: Yes.

### H-03 — Formal authority to supersede/qualify D6's 153 count

- **Exact issue:** Owner Decisions Log is append-only; D6 remains verbatim. A new D10 erratum can supersede D6's unsupported count for the RC2 seed identity scheme (148) without editing D6, and can record that D6's disjointness conclusion survives (independently verified for all 148 identities) even though its count does not.
- **Evidence:** `AC11_D10_BASH_AUDIT_INTEGRATION.md` §6 ("Correct treatment"); `AC11_D10_OWNER_DECISION_DRAFT.md` §8 (Proposed D10-I5); TRACK_G_DECISIONS.md §2 (append-only log; no D10).
- **Why it matters:** Provides the governance mechanism to close the 153/148 discrepancy documentarily without reconstructing missing artifacts.
- **Blocks Layer 2:** Yes (enables M-10 resolution).
- **Blocks original AC-11 acceptance objective:** No.
- **Minimum resolution:** Owner records D10 erratum in Owner Decisions Log (append-only).
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: Yes.

---

### G-01 — STOP file present

- **Exact issue:** `user_data/autonomous_stop.txt` contains "STOP". D8 requires it addressed before execution. Autonomous runner must not launch while STOP present.
- **Evidence:** `AC11_D10_FORENSIC_REPORT.md` §9 (governance state); prereg §20 L369–376; global AGENTS.md (stop-file rule).
- **Why it matters:** Independently blocks all execution regardless of D10 outcome.
- **Blocks Layer 3:** Yes.
- **Blocks original AC-11 acceptance objective:** Yes (execution authorization).
- **Minimum resolution:** Address STOP per governance (owner decision). Do not bypass or remove without explicit authority.
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: Yes.

### G-02 — Research Status `PAUSED`

- **Exact issue:** Research Status is `PAUSED`; prereg §20 requires it lifted from PAUSED before confirmatory execution.
- **Evidence:** `AC11_D10_FORENSIC_REPORT.md` §9; prereg §20.
- **Why it matters:** Independently blocks execution.
- **Blocks Layer 3:** Yes.
- **Blocks original AC-11 acceptance objective:** Yes.
- **Minimum resolution:** Owner lifts Research Status from PAUSED.
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: Yes.

### G-03 — `can_run_confirmatory` = `NOT ALLOW`

- **Exact issue:** `can_run_confirmatory` is `NOT ALLOW`; must be `ALLOW` before execution; prereg §20.
- **Evidence:** `AC11_D10_FORENSIC_REPORT.md` §9; prereg §20.
- **Why it matters:** Independently blocks execution.
- **Blocks Layer 3:** Yes.
- **Blocks original AC-11 acceptance objective:** Yes.
- **Minimum resolution:** Set `can_run_confirmatory` = `ALLOW`.
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: Yes.

### G-04 — D9 critic signoff `PENDING`

- **Exact issue:** Independent critic signoff is `PENDING`; must be `APPROVED` before confirmatory execution. Self-assignment, mimicking an independent auditor, or treating own tests as independent verification are prohibited.
- **Evidence:** `AC11_D10_FORENSIC_REPORT.md` §9; prereg §20 L369–376; D9 entry.
- **Why it matters:** Independently blocks execution; requires external independent review.
- **Blocks Layer 3:** Yes.
- **Blocks original AC-11 acceptance objective:** Yes.
- **Minimum resolution:** Independent critic reviews primary data, code, formulas, and evidence independently; signoff = `APPROVED`.
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: Yes (critic signoff is owner-initiated/external).

### G-05 — No D10 entry in Owner Decisions Log

- **Exact issue:** The Owner Decisions Log contains exactly D1–D9. No D10, OD-A…OD-F, or D-prime exists in the log (verified by exact text scan). D10 decisions must be recorded to be authoritative.
- **Evidence:** TRACK_G_DECISIONS.md §4 (keyword counts: D10=0, "OD-"-=0); `AC11_D10_OWNER_DECISION_DRAFT.md` §1 (this draft is not an entry; no D10 created).
- **Why it matters:** Decisions made here are not authoritative until recorded in the append-only log.
- **Blocks Layer 1:** Yes (recording of M-01…M-10 decisions).
- **Blocks Layer 3:** Yes (recognition of D10 as a governance precondition per D8).
- **Blocks original AC-11 acceptance objective:** Yes (D8 requires all preconditions satisfied).
- **Minimum resolution:** Owner records D10 decisions in Owner Decisions Log (append-only) after decisions are made.
- **Code change:** No. Prereg amendment: No. Manifest/hash: No. Statistical compute: No. Owner approval: Yes.

---

## 6. Seed design for the original AC-11 — resolution

This section answers the seven sub-questions in the mandate.

### 6.1 Does frozen v1.4.0 require beta-level independent seeds?

**No.** Element 20 (preregistration line 74) defines `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2^31 − 1)` with no beta term, described as "independent per (series, DGP, method)". Line 262 states task identity is the canonical 4-tuple including `beta1_true`, but the preregistration never states whether effect levels share or must not share a seed. Seed reuse across beta is **unspecified**, not required to be independent.

Source: TRACK_P_PREREG_MANIFESTS.md §2 (L74, L262 verbatim); `AC11_D10_SEED_DECISION_MATRIX.md` §2.3.

### 6.2 Does frozen v1.4.0 explicitly prohibit common random numbers?

**No.** Nothing in frozen v1.4.0 prohibits CRN. Canonical RC2 `comp_seed` accepts `beta1_true` via `btag = round(beta1_true × 1000)`, so bootstrap seeds are distinct per beta level (no bootstrap-level CRN); `derive_dgp_seed` has no beta input, so DGP data seeds are shared across beta levels — dependence arises via shared DGP data noise, not via a shared bootstrap stream. Whether this data-level sharing is intentional or an undocumented omission is not determined by the preregistration.

Source: same as 6.1; `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §2.8 (later drafts non-normative).

### 6.3 Is current canonical RC2 CRN compatible with the specified estimand and acceptance criteria?

**Yes, for the absolute CI-coverage estimand per DGP×beta×method×conf_level cell.** CRN does not affect per-cell coverage estimates (`p̂ = covered / n_rep`, MC error `sqrt(p(1−p)/10000)` unchanged). The acceptance criteria (coverage within MC CI of nominal at all 3 levels, on size-valid DGPs; HAC/bootstrap/wild-bootstrap each ≥1 passing) are evaluated per cell and are compatible with CRN.

CRN is incompatible only with treating the three positive effect levels as independent evidence or pooling coverage across beta levels — both of which are already invalid for other reasons (different estimands: null vs alternative coverage).

Source: `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §4.1–4.4, §8.2, §8.3; TRACK_P_PREREG_MANIFESTS.md §2 (§6 L175, §16).

### 6.4 Does beta-level dependence invalidate absolute CI coverage estimation?

**No.** Absolute coverage at each beta level is estimated from `n_rep = 10,000` internal replications with the same MC standard error regardless of CRN. CRN affects only the covariance between beta-level estimates, hence the variance of paired differences, not the variance of absolute levels.

Source: `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §4.5, §8.2 ("CRN does NOT reduce Var(level): Var(p̂_b) is unchanged by CRN").

### 6.5 Does it only affect comparisons between beta levels and interpretation of uncertainty?

**Yes.** Beta-level dependence affects:
- (a) Paired cross-beta contrasts `Δ_cov(b_a, b_b)`: `SE(diff) = sqrt(SE_b1² + SE_b2² − 2·Cov)`, smaller under positive covariance.
- (b) Multiplicity interpretation: the 65 positive pairs × 3 levels = 195 tasks are not independent; the effective number of independent cross-beta tests is DESCRIPTIVELY closer to 65 (one per pair), but this is NOT a preregistered multiplicity denominator. §10 states multiplicity policy applicability to AC-11 CI-coverage acceptance "is not established and is not silently imported." Using ~65 for multiplicity correction requires a separate amendment.

It does NOT affect absolute coverage estimation at each level.

Source: `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §4.5–4.6, §8.2, §9.1–9.2.

### 6.6 Can original AC-11 proceed with Option A after a documented owner decision, without adopting Option B?

**Only with a formal amendment/addendum.** Option A (retain canonical CRN) requires no code changes to `comp_seed`, but it DOES require a formal, governed preregistration amendment/addendum to v1.4.0-AC11 that: (a) records CRN acceptance as intentional, (b) states the three positive effect levels are dependent (not independent evidence), (c) does not assert any preregistered multiplicity rule (neither 65 nor 195 — §10 states multiplicity policy applicability to AC-11 CI-coverage acceptance "is not established and is not silently imported"), and (d) confirms COMPLETED criteria are evaluated per-cell with Series A and Series B as independent series.

Without this codification, Option A is an undocumented interpretation of a silent protocol. Frozen v1.4.0 §19 prohibits silent changes; §20 requires governance preconditions before confirmatory. "Unspecified" is not "permitted."

The amendment need not change `comp_seed`; it codifies the interpretation. No code change, no new manifest hash (unless other changes are made).

Source: `AC11_D10_SEED_DECISION_MATRIX.md` §3 (Option A); `AC11_D10_OWNER_DECISION_DRAFT.md` §8.6 (Option A); prereg §19, §20, §10.

### 6.7 Which exact evidence would make Option A unacceptable?

Option A would be unacceptable only if evidence emerges that:
1. The preregistration or acceptance criteria require per-effect-level independence as a claim basis (none exists in frozen v1.4.0), or
2. The confirmatory estimand is redefined to require cross-beta independence (e.g., treating 195 positive tasks as independent evidence), or
3. A multiplicity procedure is preregistered that assumes 195 independent tests.

Absent such evidence, Option A is acceptable WITH a formal amendment/codification. The burden of proof for rejecting Option A lies on the party asserting that independence is required.

Do not assume independence is inherently superior to CRN. Do not recommend Option B merely because it generates more distinct numeric seeds. "Effective ~65 independent tests" is descriptive, not preregistered — it cannot be used for multiplicity correction under frozen v1.4.0.

Source: analysis above; `AC11_D10_SEED_DECISION_MATRIX.md` §6 (consequences of not deciding); prereg §10.

**Owner decision recorded:** Option A is now the owner-selected seed design for the original AC-11 per-cell CI coverage objective. See `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` (proposed D10 entry) and `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` (amendment draft — `DRAFT — NOT APPROVED — NOT EFFECTIVE`). Option B is not selected. No seed derivation changes are authorized unless later evidence establishes necessity.

---

## 7. Option C reassessment

Using `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md`, critically verified:

| Question | Answer | Basis |
|----------|--------|-------|
| Is Option C required for original AC-11? | **No.** | §1, §14: justified only as exploratory/robustness extension; AC-11's confirmatory endpoint (CI coverage validation) is unchanged by Option C. |
| Does Option C change the original confirmatory estimand? | **If used confirmatorily, yes.** C1 changes estimand from absolute coverage to paired contrast `Δ_cov(b_a, b_b)`. C2 keeps absolute coverage but requires seed changes + prereg amendment. | §7 (Option 1 estimand change = Yes); §8.3 (pooling invalid). |
| Is Option C useful only as robustness? | **Yes, for original AC-11.** | §14: neither mode alone nor both together constitutes a confirmatory AC-11 design under frozen v1.4.0. |
| Should Option C be deferred until after original AC-11? | **Yes.** | §14: Option C does not make AC-11 ready for execution; Layer 3 remains blocked. |
| Can C1 and C2 share the same task grid without being treated as independent evidence? | **Yes.** | §6.1/§6.3: both modes use the same 278-task grid; results reported separately with separate estimands; never combined into a single coverage estimate (pseudoreplication risk, §12.2). |
| Is Option C's compute cost justified by a clearly defined additional question? | **Not for original AC-11.** | §10: both modes = ~2× 278 task identities per series; no efficiency gain; no clearly defined additional question for AC-11. |
| Can both C1 and C2 estimate the same absolute coverage parameter under different randomization structures? | **Yes.** | §5.2–5.5: C1 estimates absolute coverage with CRN dependence; C2 estimates absolute coverage with independent seeds; both estimate p̂ = covered/n_rep per cell, but C1's cross-beta contrast is a different estimand. C1 additionally enables paired cross-beta contrasts. |
| CRN variance claim verified? | **Conditional variance reduction only.** | §4.5: CRN reduces Var(difference) only under positive covariance (`Cov > 0`); does not reduce Var(level); can increase Var(difference) under adverse coupling. Unconditional variance reduction is NOT claimed. |

**Option C is not proposed for implementation.** No code change, prereg amendment, manifest, or statistical computation is recommended for Option C at this stage.

---

## 8. 153 vs 148 reconciliation

| Aspect | Determination | Basis |
|--------|---------------|-------|
| Correctness of current canonical RC2 seed mapping | **Verified correct: 148 unique `(dgp_id, method_name)` identities per series; 0 within-series collisions; `|A ∩ B| = 0`.** | `AC11_D10_BASH_AUDIT_INTEGRATION.md` §2.4; `AC11_D10_SEED_DECISION_MATRIX.md` §2.5. |
| Historical correctness of D6's 153 count | **Unsupported; origin unresolved.** D6 line 117 only; no enumeration exists. | `AC11_D10_153_VS_148_RECONCILIATION.md` §4; `AC11_D10_153_VS_148_SETS.json`. |
| Provenance of missing 2026-11-29 verification process | **Missing; not present in any local artifact or repository version.** | `AC11_D10_BASH_AUDIT_INTEGRATION.md` §4. |
| Formal authority to supersede/qualify D6 | **Append-only D10 erratum can supersede for RC2 seed identity scheme without editing D6.** | `AC11_D10_BASH_AUDIT_INTEGRATION.md` §6 (Correct treatment); TRACK_G_DECISIONS.md §2 (append-only). |
| Can erratum preserve D6 verbatim, annotate 153 unsupported, record 148 as reproducible, leave origin unresolved, allow subsequent decisions to use verified mapping? | **Yes.** | This is the recommended treatment (D10-I5 option c). |

**No 153→148 transformation is invented.** The two counts represent different units of analysis (148 = unique DGP×method pairs from v1.4.0 RC2 map; 153 = "compute cells per series" per D6, undefined unit) and may originate from different source versions. Missing historical provenance does NOT invalidate reproducible current source evidence; no governance rule requires reconstruction of the missing artifact.

The 153/148 discrepancy blocks Layer 2 (seed provenance verification, M-10) but NOT Layer 1 task-set approval (278/275/211/188/64/23/3 independently verified).

---

## 9. Exact owner-decision drafts

Each draft is narrow, unambiguous, evidence-based, identifies what is and is not approved, preserves historical records, and distinguishes protocol approval from implementation and governance authorization. None authorizes execution.

### Draft D10-M-01 — Normative task denominator (AC-P6 classification pending)

> **Owner decision still required on AC-P6 × subsampling (M-04 / L1-4).** The following layered task structure is derived from the canonical RC2 `DGP_SIZE_VALID_CI` source map (commit `fb1ff3a4`, SHA-256 `ddb5e58c…` / `88e1d4f4…`) under Interpretation 1 (AC-P6 × subsampling classified `METHOD_INAPPLICABLE` per §3.7 extension via AC-N8 delegation — inference, not explicit clause). This interpretation is **not yet owner-approved**; the owner must decide on AC-P6 applicability before finalizing the task manifest.
>
> **Layered task structure under Interpretation 1 (pending owner AC-P6 decision):**
> - **275 protocol-applicable tasks per series** (278 raw − 3 AC-P6 × subsampling) — pending AC-P6 decision
> - **64 report-only tasks** (beta1=0.10, excluding the 1 AC-P6 subsampling entry at 0.10) — pending AC-P6 decision
> - **211 non-report-only applicable tasks** (275 − 64) — pending AC-P6 decision
> - **23 applicable subsampling tasks** within the 211 set — pending AC-P6 decision
> - **188 core HAC/bootstrap/wild tasks** (211 − 23) — pending AC-P6 decision
> - **3 AC-P6 × subsampling entries** classified `METHOD_INAPPLICABLE` under Interpretation 1 — **owner decision still required**
>
> **Evidence basis:** `AC11_D10_TASK_INVENTORY.csv` (278 rows); `AC11_D10_TASK_SETS.json`; `AC11_D10_TASK_SET_HASHes.json`; preregistration §2 L59 (beta1=0.10 report only), §3.7 (subsampling NOT AC-N6/N8/N12; AC-P6 not named), §5.2 (subsampling blocker), §6 (method-family requirements), §16 (COMPLETED conditions).
> **Approved:** nothing yet — this is a proposed draft pending owner AC-P6 decision (M-04) and manifest approval (M-05).
> **Not approved:** any execution; any change to preregistration text; any claim that Layer 1 approval authorizes Layer 3 execution; any claim that 275 is undisputed protocol-defined (depends on AC-P6 decision).

### Draft D10-M-02 — beta1=0.10 report-only

> The owner confirms that the 64 applicable beta1=0.10 tasks remain report-only (exploratory) per preregistration §2 L59 and are excluded from claim-bearing PASS evaluation. The owner confirms their execution and reporting treatment as specified in D10-M-01.
>
> **Evidence basis:** preregistration §2 L59 (verbatim: "β₁=0.10 exploratory (report only)"); `AC11_D10_TASK_INVENTORY.csv` (is_beta010 flag).
> **Approved:** report-only status and exclusion from PASS denominator.
> **Not approved:** inclusion of beta1=0.10 tasks in claim-bearing PASS; any execution pending Layer 2/Layer 3.

### Draft D10-M-03 — Subsampling blocker treatment

> The owner confirms D5's accepted family-level blocker: the subsampling family cannot meet its requirement at n=300 and is documented, not forced to PASS. The owner confirms that 23 applicable subsampling tasks (beta1=0.2/0.4, within the 211 set) are reported honestly per DGP × confidence level per §5.2. The 3 inapplicable AC-P6 × subsampling tasks are excluded per D10-M-04.
>
> **Evidence basis:** preregistration §5.2 L154–158, §6 L175; D4 (subsampling_studentized b=6 in authoritative set), D5 (honest blocker reporting).
> **Approved:** honest blocker documentation; exclusion from PASS.
> **Not approved:** forced PASS of subsampling family; any recomputation as a condition of D10 (blocker already documented in prereg).

### Draft D10-M-04 — AC-P6 × subsampling (OWNER DECISION STILL REQUIRED)

**Owner decision still required.** The owner has directed that AC-P6 × subsampling tasks must NOT be automatically excluded; they must be preserved in the raw inventory and their protocol applicability resolved explicitly before finalizing the task manifest. This draft presents competing interpretations but makes no owner decision.

> **Evidence basis:** preregistration §3.7 L112–125 (subsampling NOT AC-N6/N8/N12 at n=300; AC-P6 not named); `dgp_ac.py` (AC-P6 → `dgp_AC_N8_heavy_tails`, inheriting AC-N8's heavy-tail structure); `run_ac11_confirmatory.py` lines 469/478/487 (3 AC-P6 × subsampling entries present in source map); D1–D9 Owner Decisions Log (no mention of AC-P6; I4 unresolved).
>
> **Competing interpretations:**
> - **Interpretation 1 (working recommendation):** Classify all 3 entries as `METHOD_INAPPLICABLE` per §3.7 extension via AC-N8 delegation (inference, not explicit clause). Excluded from computation, reporting, and PASS. Denominator 275.
> - **Interpretation 2:** Accept as intentional diagnostic; retained as protocol-applicable; beta1=0.10 report-only; beta1=0.20/0.40 reported as blockers. Denominator 278.
> - **Interpretation 3:** Defer — preserve in raw inventory; do not classify until normative evidence produced.
>
> **Owner decision required (M-04 / L1-4):** Select one interpretation before finalizing the task manifest. Preservation in raw inventory (278) is NOT equivalent to approval of inclusion in the final confirmatory manifest.
> **Not approved:** automatic exclusion; automatic inclusion; any claim that 275 is undisputed protocol-defined (it depends on the AC-P6 decision).

### Draft D10-M-05 — Exact manifest + serialization/hash

> The owner approves one exact task manifest for AC-11 confirmatory Series A and Series B, bound to the frozen preregistration v1.4.0-AC11 (LF-normalized SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`), with the following deterministic serialization:
> - Identity format: `f"{dgp_id}\|{kind}\|beta1={beta1_true}\|{method_name}"`
> - Sort order: lexicographic ascending (Unicode code-point order, Python `sorted()`)
> - Join separator: LF (`\n`) between identities
> - Trailing newline: one final `\n` after the last identity
> - Encoding: UTF-8 without BOM
> - Algorithm: SHA-256, uppercase hexadecimal (64 chars)
> - Manifest scope: the 211-task non-report-only applicable claim-bearing set (per D10-M-01), with report-only (64), subsampling (23), core (188), and inapplicable (3) subsets recorded as classifications.
>
> **Evidence basis:** `AC11_D10_TASK_SET_HASHes.json` (serialization specification and forensic hashes, NOT approved); `AC11_D10_OWNER_DECISION_DRAFT.md` §6 (hash serialization specification); preregistration §14/§16 (SHA-256 fixation before confirmatory calculations).
> **Approved:** the manifest, serialization rule, and binding to prereg LF hash `F79AFAF…5EA2E`.
> **Not approved:** the candidate manifest's `task_hash=a94edd78…` as a verified binding (serialization undetermined); any execution.

### Draft D10-M-06 — Runner preregistration reference (v1.4.0)

> The owner directs that the RC2 confirmatory runner (`run_ac11_confirmatory.py` line 1154; `run_ac11_confirmatory_parallel.py` line 1902) be repointed from `AC11_PREREGISTRATION_V1_3_0_AC11.md` to the frozen preregistration `AC11_PREREGISTRATION_V1_4_0_AC11.md` (LF-normalized SHA-256 `F79AFAF…5EA2E`), and that `code_version`/`schema_version` be updated accordingly. The runner shall apply report-only (beta1=0.10) and subsampling filters per the approved manifest (D10-M-01/M-05).
>
> **Evidence basis:** `AC11_D10_FORENSIC_REPORT.md` §2 (prereg reference in runner code; V1_3_0 file absent locally); preregistration §20 (governance preconditions).
> **Approved:** repointing to v1.4.0-AC11; filter logic per approved manifest.
> **Not approved:** retaining V1_3_0 reference (V1_3_0 file absent, unverifiable); any undocumented code change; any execution pending Layer 2/Layer 3.

### Draft D10-M-07 — Source manifest + release lock regeneration (v1.4.0)

> The owner directs regeneration of the RC2 source manifest (all 8 executable modules, verified byte-identical to commit `fb1ff3a4`) and the release lock, bound to the frozen preregistration v1.4.0-AC11 (LF-normalized SHA-256 `F79AFAF…5EA2E`), with task_count matching the approved manifest (D10-M-01/M-05).
>
> **Evidence basis:** D1/D7 (code manifest hash `28913cf6…`; prereg SHA-256 fixation); TRACK_P_PREREG_MANIFESTS.md §3 (Release Locks are v1.4.1-rc3/RC3-DRAFT, not v1.4.0; BLK-09: "lock must be regenerated after remediation").
> **Approved:** source manifest + release lock regeneration bound to v1.4.0.
> **Not approved:** binding to RC3-draft preregistration; any source-code modification (manifest regeneration only); any execution.

### Draft D10-M-08 — Deterministic provenance / resume

> The owner directs that checkpoint provenance fields (`base_seed`, `series`, `source_content_hash`, `prereg_hash`, `code_version`, `config`, `execution_mode`, `series_seed`, `task_manifest_hash`) be verified against the corrected v1.4.0 preregistration hash and approved manifest hash, so that resume validation passes (fail-closed behavior preserved).
>
> **Evidence basis:** `ac11_runner_common.py` lines 139–164 (checkpoint fail-closed validation); `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` §6.5 (checkpoint fields).
> **Approved:** provenance verification against corrected values.
> **Not approved:** bypassing fail-closed validation; any execution pending Layer 3.

### Draft D10-M-09 — Seed design: Option A owner-selected

**Owner decision:** Option A is selected. The owner retains canonical RC2 common random numbers. Option B is not selected. No seed derivation changes are authorized unless later evidence establishes necessity.

**Option A — Retain canonical RC2 common random numbers (SELECTED):**
> The owner retains `(series_seed, dgp_id, method_name)` as the seed identity (148 identities per series) in canonical RC2 `comp_seed` and `derive_dgp_seed`, with `comp_seed` accepting `beta1_true` via `btag = round(beta1_true × 1000)`. The owner explicitly accepts data-level sharing across positive beta levels: the three effect levels (0.10/0.20/0.40) of each positive `(dgp_id, method_name)` pair have **distinct bootstrap seeds per beta level** (via `btag`) and **share one DGP data seed** (via `derive_dgp_seed`, no beta input), are strongly dependent through shared DGP data noise, and must NOT be counted as independent evidence in multiplicity or inferential claims. Implementation and reporting shall preserve this interpretation. No code change to `comp_seed` or `derive_dgp_seed` is required; documentation and analysis-plan changes are required.
>
> **Evidence basis:** `comp_seed`/`derive_dgp_seed` source (`comp_seed` accepts `beta1_true` via `btag`; `derive_dgp_seed` has no beta input; verified); `AC11_D10_SEED_DECISION_MATRIX.md` §3; preregistration Element 20 (L74, no beta term; does not prohibit CRN).
> **Approved:** Option A seed design with documented dependence.
> **Not approved:** counting 195 positive tasks as independent evidence; pooling coverage across beta levels; Option B code changes; any execution pending Layer 2/Layer 3.

**Option B — Per-task seed identities including beta (NOT SELECTED):**
> Not selected. Would require per-task seed identity `(series, dgp_id, beta1, method_name)` (278 identities per series), an effect-level component (`btag = round(beta1 × 1000)`) added to `comp_seed` AND beta/replication handling added to `derive_dgp_seed` (changing only `comp_seed` is insufficient — shared data noise would persist), regeneration of source manifest and release lock, and reconciliation with frozen v1.4.0 through a governed preregistration amendment (not an undocumented code change). Not authorized by the owner.
>
> **Not approved:** Option B implementation; any `comp_seed`/`derive_dgp_seed` code changes; any execution.

**Decision recorded:** Option A selected by owner. Amendment required before CRN interpretation is governed confirmatory design (see `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` — `DRAFT — NOT APPROVED — NOT EFFECTIVE`).

### Draft D10-M-10 — Seed provenance: 153 vs 148

> The owner records that 148 is the reproducible RC2 seed identity count (unique `(dgp_id, method_name)` pairs per series, independently verified from the canonical RC2 source map; 0 within-series collisions; `|A ∩ B| = 0`), and that D6's figure of "153 compute cells each" is historical documentation only: unsupported by any itemized enumeration, origin unverified, no artifact. The historical origin of 153 remains unresolved. D6 remains verbatim in the append-only Owner Decisions Log. Subsequent decisions shall use the verified canonical 148 mapping. No 153→148 transformation is implied or performed.
>
> **Evidence basis:** `AC11_D10_153_VS_148_RECONCILIATION.md`; `AC11_D10_153_VS_148_SETS.json`; `AC11_D10_153_VS_148_HASHES.json`; `AC11_D10_BASH_AUDIT_INTEGRATION.md` §6 (Stage 18 line numbers contradicted; Stage 18 post-dates D6); TRACK_G_DECISIONS.md §3.
> **Approved:** 148 as RC2 seed identity count; 153 annotated as unsupported/origin unresolved; D6 preserved verbatim.
> **Not approved:** editing D6; inventing a 153→148 transformation; claiming 153 is reproducible from any source version; claiming missing provenance invalidates current source evidence.

### Draft D10-G-01 through D10-G-05 — Governance (for completeness; authority lies outside D10)

These are recorded for completeness; execution authority resides with the governance owner and the independent critic, not with D10.

- **G-01:** Address STOP (`user_data/autonomous_stop.txt` contains "STOP") per governance before any execution. Do not bypass or remove without explicit authority.
- **G-02:** Lift Research Status from `PAUSED` before any execution (prereg §20).
- **G-03:** Set `can_run_confirmatory` = `ALLOW` before any execution (prereg §20).
- **G-04:** Obtain independent critic signoff = `APPROVED` before any execution (D9; self-assignment prohibited).
- **G-05:** Record D10 decisions (M-01 through M-10) in the Owner Decisions Log (append-only) after they are made by the owner.

---

## 10. Self-audit checklist

| Check | Result |
|-------|--------|
| All classifications verified against actual source requirements | VERIFIED — M items map to I1/I2/I3/I4/I6 and Layer 2 prerequisites; R items map to Option C §13 decisions; H items map to 153/148 provenance; G items map to prereg §20 / D8 / D9. |
| Every claimed blocker has an explicit dependency | VERIFIED — M-06/M-07/M-08/M-09/M-10 block Layer 2 via implementation prerequisites; G-01…G-05 block Layer 3 via prereg §20/D8/D9; H-01/H-02/H-03 block nothing directly (documentary). |
| Task-set arithmetic checked | VERIFIED — 278−3=275; 275−64=211; 211−23=188; 64+23+188=275; 83+65=148; 195 positive task identities map to 195 distinct computation seeds via `btag` (0 shared-bootstrap assignments); 148−31=117; 278−57=221. |
| Seed identities distinguished from numeric seeds and statistical independence | VERIFIED — 148 identities ≠ 148 numeric seed values under current comp_seed; 278 identities injective but 278 numeric values require btag; disjointness of seed values ≠ statistical independence (caution noted). |
| Option C not made mandatory | VERIFIED — R-01 explicitly deferred; not required for original AC-11; no implementation proposed. |
| Historical 153 uncertainty not overstated as technical blocker | VERIFIED — 153/148 does NOT block Layer 1; blocks Layer 2 only via seed provenance (M-10), closable by erratum (H-01). |
| Minimum path does not bypass governance gates | VERIFIED — Layer 1 approval ≠ execution; Layer 3 (STOP/PAUSED/can_run_confirmatory/critic signoff) remains independent and NOT AUTHORIZED. |
| No compute proposed without defined statistical purpose | VERIFIED — all D10 decision stages require NONE statistical compute; Option C compute explicitly deferred and not recommended. |
| Both deliverables checked for contradictions | VERIFIED — matrix categories consistent with minimum completion path; no item assigned conflicting layers. |

---

## 11. Compliance confirmation

I confirm that during the preparation of this matrix:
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
11. No RNG-consuming code was executed (deterministic arithmetic only).
12. No commits or pushes to GitHub were performed.
13. This D10 document (`AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md`) was MODIFIED per adjudication F1/F2/F3/F4/F5: M-10 reclassified from M to H; M-01/M-04 basis clarified as inferred (§3.7 extension to AC-P6); Option A formal amendment requirement added; multiplicity ~65 clarified as descriptive not preregistered. No frozen source, governance file, or Owner Decisions Log was modified.
14. The two D10 deliverables are `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` (this file, modified) and `AC11_D10_MINIMUM_COMPLETION_PATH.md` (modified).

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
| M-09 row (§4) | Updated to reflect Option A owner-selected; formal amendment required but not adopted; Option B not selected | Reflects owner-approved Option A direction |
| M-09 detailed entry (§5) | Updated: Option A selected by owner; CRN intentional; dependence documented; no multiplicity denominator (65/195); amendment required but `DRAFT — NOT APPROVED — NOT EFFECTIVE` | Reflects owner-approved Option A direction |
| §6 (seed design resolution) | Added owner-decision-recorded note: Option A selected; Option B not selected; no seed derivation changes authorized | Reflects owner-approved Option A direction |
| D10-M-01 (§9) | Updated: AC-P6 classification pending; layered structure under Interpretation 1 presented as proposed, not approved; "Approved: nothing yet" | Owner has not decided on AC-P6 (M-04 still open) |
| D10-M-04 (§9) | Updated: OWNER DECISION STILL REQUIRED; competing interpretations presented; preservation in raw inventory not equivalent to manifest inclusion | Owner direction: do not automatically exclude AC-P6 × subsampling |
| D10-M-09 (§9) | Updated: Option A owner-selected; Option B not selected; decision recorded; amendment required but not adopted | Reflects owner-approved Option A direction |
| §11 compliance confirmation | Unchanged — no code, governance, or execution changes | Governance restrictions preserved |

**Documents NOT modified by this change:** `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` (independent auditor's external position), `AC11_D10_FINAL_CLOSURE_AUDIT.md` (final closure audit — preserved as historical record).

---

*End of matrix.*