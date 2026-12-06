# AC-11 Owner Decision M-04 Record — AC-P6 × Subsampling

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Record date:** Sat Dec 05 2026  
**Decision ID:** M-04 (L1-4)  
**Status:** `OWNER-SELECTED DECISION DIRECTION — PREPARED FOR APPEND-ONLY RECORDING`  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state:** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.

---

## 1. Exact owner decision

The project owner has explicitly selected **Option 1** from `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` (section 7, Interpretation 1).

**Decision:** All three AC-P6 × `subsampling_studentized` task entries are classified as:

> `METHOD_INAPPLICABLE`

This is an explicit owner interpretation extending the frozen §3.7 subsampling restriction to AC-P6 because the canonical RC2 implementation delegates AC-P6 directly to `dgp_AC_N8_heavy_tails`, inheriting the AC-N8 heavy-tail DGP structure.

---

## 2. Primary-source evidence

| # | Source | Location | Key fact |
|---|--------|----------|----------|
| S1 | Frozen preregistration v1.4.0-AC11 §3.7 | Line 125 (prereg §2 L112–125) | Subsampling row: "Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300." Explicitly names AC-N6, AC-N8, AC-N12. Does **not** mention AC-P6. |
| S2 | Frozen preregistration v1.4.0-AC11 §5.2 | Lines 154–158 | Subsampling at n=300 cannot achieve consistent coverage; on AC-N6, AC-N8, AC-N12 no b works at any level (tested b=4–30). Subsampling family requirement CANNOT BE MET at n=300 — documented blocker, not forced to PASS. |
| S3 | Canonical RC2 `dgp_ac.py` | `dgp_AC_P6_heavy_tails` definition (source line 314–316) | `def dgp_AC_P6_heavy_tails(n, R, beta1=0.20, beta0=0.0, df=5.0, seed=None): return dgp_AC_N8_heavy_tails(n, R, beta1=beta1, beta0=beta0, df=df, seed=seed)` — AC-P6 delegates to `dgp_AC_N8_heavy_tails` (heavy-tail, df=5), inheriting AC-N8's heavy-tail structure. |
| S4 | Canonical RC2 `run_ac11_confirmatory.py` | `DGP_SIZE_VALID_CI`, lines 491, 500, 509 | Three AC-P6 × subsampling entries present in source map at beta1=0.10, 0.20, 0.40. |
| S5 | Owner Decisions Log D1–D9 | Authoritative log (git blob `337bae45…`) | No D1–D9 entry mentions AC-P6. I4 (AC-P6 × subsampling applicability) unresolved by any D1–D9 wording. |
| S6 | Task inventory CSV (`AC11_D10_TASK_INVENTORY.csv`) | Lines 214, 223, 232 | Three AC-P6 × subsampling entries flagged `inapplicable=True` with reason referencing §3.7 and AC-N8 delegation. |
| S7 | Task sets JSON (`AC11_D10_TASK_SETS.json`) | `3_acp6_subsampling_inapplicable` set | Exactly the three identities: AC-P6|positive|beta1=0.1|subsampling_studentized; AC-P6|positive|beta1=0.2|subsampling_studentized; AC-P6|positive|beta1=0.4|subsampling_studentized. |

**Preregistration identity (S1):** LF-normalized SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`.

**RC2 source identity (S3, S4):** Pinned commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`; `run_ac11_confirmatory.py` SHA-256 `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` (canonical RC2, verified).

---

## 3. Why this is an owner interpretation rather than literal §3.7 wording

Frozen §3.7 explicitly names **AC-N6, AC-N8, and AC-N12** as DGPs for which subsampling is not valid at n=300 ("Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300"). It does **not** mention AC-P6. Therefore:

- The exclusion of AC-P6 × subsampling is **not** a verbatim frozen-preregistration clause. §3.7's literal scope covers AC-N6/N8/N12 only.
- AC-P6 delegates to `dgp_AC_N8_heavy_tails` (S3), so AC-P6 inherits AC-N8's heavy-tail DGP structure. Applying the same subsampling inapplicability to AC-P6 requires extending §3.7's logic from AC-N8 to AC-P6 by structural inheritance.
- This extension is **owner inference**, not an explicit preregistration clause. Adjudication F5 confirmed: "§3.7 explicitly names AC-N6/N8/N12, not AC-P6. The extension of §3.7's exclusion to AC-P6 (which delegates to `dgp_AC_N8_heavy_tails`) is owner inference, not an explicit preregistration clause."
- The denominator 275 (278 − 3) depends on this owner interpretation and is **not** undisputed protocol-defined.

---

## 4. The three affected task identities

All three identities remain present in the raw source inventory (278). They are excluded from confirmatory computation and PASS evaluation under this decision.

| # | Task identity | beta1 | Source line | Report-only? | Classification |
|---|---------------|-------|-------------|--------------|----------------|
| 1 | `AC-P6|positive|beta1=0.1|subsampling_studentized` | 0.10 | `run_ac11_confirmatory.py` line 491 | YES (but inapplicable → not counted in 64) | `METHOD_INAPPLICABLE` |
| 2 | `AC-P6|positive|beta1=0.2|subsampling_studentized` | 0.20 | `run_ac11_confirmatory.py` line 500 | NO | `METHOD_INAPPLICABLE` |
| 3 | `AC-P6|positive|beta1=0.4|subsampling_studentized` | 0.40 | `run_ac11_confirmatory.py` line 509 | NO | `METHOD_INAPPLICABLE` |

No additional exclusions are inferred. Only these three entries are affected by M-04.

---

## 5. Updated task-set arithmetic

Counts recomputed from actual task identities in `AC11_D10_TASK_INVENTORY.csv` and `AC11_D10_TASK_SETS.json`, not by blindly editing numeric literals.

| Category | Count | Verification basis |
|----------|-------|-------------------|
| Raw RC2 source enumeration | 278 | All 278 entries in `DGP_SIZE_VALID_CI` (beta1=0.0 → 83; 0.10 → 65; 0.20 → 65; 0.40 → 65) |
| AC-P6 × subsampling classified `METHOD_INAPPLICABLE` | 3 | Three entries flagged `inapplicable=True` in task inventory CSV; set `3_acp6_subsampling_inapplicable` in task sets JSON |
| Working applicable set (under M-04) | 275 | 278 − 3 = 275 |
| Report-only beta1=0.10 | 64 | 65 beta1=0.10 tasks − 1 (AC-P6 subsampling at 0.10, inapplicable) = 64 |
| Non-report-only applicable | 211 | 275 − 64 = 211 |
| Applicable subsampling | 23 | Subsampling tasks within the 211 set (beta1=0.2/0.4 only; AC-P6 subsampling excluded) |
| Core acceptance-evaluable | 188 | 211 − 23 = 188 |

Arithmetic cross-check: 64 + 23 + 188 = 275 ✓

**Hash status:** All seven task-set hashes (278/275/64/211/23/188/3) in `AC11_D10_TASK_SET_HASHes.json` are marked `NEWLY RECONSTRUCTED — NOT APPROVED`. None is an approved manifest denominator.

---

## 6. Raw inventory versus applicable set versus final manifest

| Layer | Count | Meaning | Approved? |
|-------|-------|---------|-----------|
| L0 — Raw source-map inventory | 278 | All entries in `DGP_SIZE_VALID_CI`, including the 3 AC-P6 × subsampling entries. All three identities **retained**; none deleted, hidden, or erased. | Verified forensic reconstruction, not approved |
| L1 — Owner-interpreted applicable task set | 275 | L0 minus the 3 AC-P6 × subsampling entries classified `METHOD_INAPPLICABLE` under owner interpretation M-04. | **Pending final manifest approval** — not an approved manifest denominator |
| Report-only (beta1=0.10) | 64 | L1 tasks with beta1=0.10 (65 − 1 inapplicable AC-P6 subsampling). | Pending manifest approval |
| Non-report-only applicable | 211 | L1 minus report-only. | Pending manifest approval |
| Core acceptance-evaluable | 188 | 211 minus 23 applicable subsampling. | Pending manifest approval |
| Final owner-approved manifest | TBD | Not yet determined. | **NOT APPROVED** |

**Critical distinction:** The owner-approved M-04 interpretation (Option 1, `METHOD_INAPPLICABLE`) establishes the applicable task-set count of 275 **under that interpretation**, but:
- 275 is **not** an already-approved manifest denominator.
- The final task manifest remains pending owner approval (M-05 / L1-5).
- No final manifest hash is generated or approved at this stage.
- The three AC-P6 × subsampling identities remain in the raw inventory (278) and are transparently documented as excluded, not silently removed.

---

## 7. Exact files created and modified

### Created
| # | File | Purpose |
|---|------|---------|
| 1 | `AC11_D10_M04_OWNER_DECISION_RECORD.md` | This record — documents owner decision M-04 (Option 1, `METHOD_INAPPLICABLE`) |

### Modified
| # | File | Nature of change |
|---|------|------------------|
| 2 | `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` | Added M-04 section: Option 1 selected, `METHOD_INAPPLICABLE`, three identities, technical basis, normative qualification, consequence, raw inventory retained, manifest not approved, execution not authorized |
| 3 | `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` | Added narrowly scoped provision documenting the AC-P6 applicability interpretation (frozen §3.7 scope, AC-P6 delegation to AC-N8, owner interpretation, three identities, exclusion from computation/PASS, continued raw-inventory presence) |
| 4 | `AC11_D10_OWNER_DECISION_DRAFT.md` | Updated M-04 from "owner decision still required" to Option 1 owner-selected; updated Draft D10-M-04; updated executive conclusion; added changelog entry |
| 5 | `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` | Updated M-04 row and detailed entry: owner-selected Option 1, `METHOD_INAPPLICABLE`, §3.7 extension flagged as inference |
| 6 | `AC11_D10_MINIMUM_COMPLETION_PATH.md` | Updated L1-4 (AC-P6 applicability): reflects owner-selected Option 1 / `METHOD_INAPPLICABLE` |
| 7 | `AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md` | Updated sections 5 (AC-P6 evidence/recommendation) and 6 (task-count implications) to reflect owner-selected Option 1; updated cross-document consistency |
| 8 | `AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` | Added clearly separated append-only update note (section 15) recording M-04 owner-selected; historical findings F1–F5 and sections 1–14 unchanged |

### Not modified (preserved as historical records)
- `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` — independent auditor's external position; read-only
- `AC11_D10_FINAL_CLOSURE_AUDIT.md` — final closure audit; historical record
- `AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` historical findings F1–F5 — not modified (only an append-only update note added)
- Frozen preregistration v1.4.0-AC11 — not modified
- Canonical RC2 source code at commit `fb1ff3a4` — not modified
- Owner Decisions Log D1–D9 — not modified; no D10 entry created
- `AC11_D10_TASK_INVENTORY.csv` — reflects Interpretation 1 (inapplicable flags correct); CSV formatting defect corrected during this verification (split beta1 decimal values `0,X` → `0.X` for 195 AC-P rows, restoring correct column alignment); substantive content unchanged; now parses correctly with standard CSV readers — all three AC-P6 × subsampling entries confirmed `inapplicable=True`, `protocol_applicable=False`
- `AC11_D10_TASK_SETS.json` — already reflects Interpretation 1 (sets correct); no change needed
- `AC11_D10_TASK_SET_HASHes.json` — already reflects Interpretation 1 (hashes marked NOT APPROVED); no change needed
- `AC11_D10_SEED_DECISION_MATRIX.md` — addresses CRN/Option A seed design, not AC-P6 applicability; not affected by M-04

---

## 8. Confirmation: amendment and manifest remain unapproved

- The formal amendment draft (`AC11_D10_FORMAL_AMENDMENT_DRAFT.md`) remains `DRAFT — NOT APPROVED — NOT EFFECTIVE`. The owner's selection of Option 1 for M-04 does **not** adopt the amendment.
- The AC-P6 applicability provision added to the amendment draft is also `DRAFT — NOT APPROVED — NOT EFFECTIVE`.
- No final task manifest is approved. The working applicable set count of 275 is labeled as the applicable task-set count under the owner-approved M-04 interpretation, pending final manifest approval.
- No final manifest hash is generated or approved at this stage.
- The Owner Decisions Log contains exactly D1–D9; no D10 entry exists. This record is prepared for append-only recording but does **not** claim insertion into the authoritative log.

---

## 9. Confirmation: governance remains unchanged

| Setting | Value | Changed? |
|---------|-------|----------|
| Research Status | `PAUSED` | NO |
| STOP | `PRESENT` | NO |
| `can_run_confirmatory` | `NOT ALLOW` | NO |
| D9 critic signoff | `PENDING` | NO |
| Layer 3 | `NOT AUTHORIZED` | NO |
| AC-11 PASS | `NOT ESTABLISHED` | NO |
| Frozen preregistration v1.4.0-AC11 | SHA-256 `F79AFAF…5EA2E` | NO |
| Canonical RC2 source | Commit `fb1ff3a4` | NO |
| Owner Decisions Log D1–D9 | D1–D9 only; no D10 | NO |

No STOP file, governance state, authorization flag, registry, preregistration file, source code, or project configuration was modified by this record.

---

## 10. Confirmation: no prohibited computation or execution occurred

- No source code modified. `comp_seed`, `derive_dgp_seed`, RC2 runners, and all canonical RC2 files unchanged.
- No frozen v1.4.0-AC11 preregistration modified.
- No preregistration changes made.
- No Runner changes made.
- No ExperimentGate invoked. No `can_run_confirmatory` change.
- No Registry mutations.
- No STOP file changed (`user_data/autonomous_stop.txt` untouched).
- No governance changes made.
- No task manifest created or approved.
- No confirmatory, diagnostic, development, Monte Carlo, or statistical simulation run.
- No RNG-consuming code executed. All analysis was static inspection, deterministic arithmetic, and document comparison against primary sources.
- `test_manifest_gate.py` was NOT executed.
- Clean-room reproduction was NOT performed.
- No commits or pushes to GitHub performed.
- No execution prompt created. No Layer 3 authorization created or implied.

---

**End of M-04 owner decision record.** This document records owner decision M-04 (Option 1, `METHOD_INAPPLICABLE`) for the three AC-P6 × subsampling entries. It is prepared for append-only recording as a proposed D10 entry direction; it does not claim insertion into the authoritative Owner Decisions Log, does not approve the formal amendment, does not approve the final task manifest, and does not authorize execution.
