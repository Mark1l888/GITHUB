# AC-11 D10 Owner Decision Implementation Package

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Package date:** Sat Dec 05 2026  
**Status:** `DOCUMENTATION ONLY — NO EXECUTION AUTHORIZED`  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state (unchanged):** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.

---

## 0. Executive summary

The project owner has approved **Option A: retain Common Random Numbers (CRN)** for the original AC-11 per-cell CI coverage objective. This package implements that direction in documentation only:

1. **Proposed D10 owner decision entry** (`AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md`) — append-only draft recording Option A selection and all required explicit statements.
2. **Formal amendment/addendum draft** (`AC11_D10_FORMAL_AMENDMENT_DRAFT.md`) — narrow draft based on frozen v1.4.0-AC11, documenting CRN as intentional, beta-level dependence, multiplicity non-establishment, and supported/unsupported claims.
3. **AC-P6 × subsampling decision note** (`AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md`) — focused static analysis; no automatic exclusion; owner decision still required.

No code was modified. No frozen preregistration was changed. No RC2 runner was changed. No governance state was changed. No execution is authorized. The final task manifest remains pending.

---

## 1. Files created

| # | File | Purpose | Approval status |
|---|------|---------|-----------------|
| 1 | `AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md` | This package report | Documentation only |
| 2 | `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` | Proposed append-only D10 owner decision entry (Option A + M-04) | `PROPOSED — NOT AN OWNER DECISION — NOT RECORDED IN AUTHORITATIVE LOG` |
| 3 | `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` | Formal amendment/addendum draft to frozen v1.4.0-AC11 (incl. AC-P6 applicability provision) | `DRAFT — NOT APPROVED — NOT EFFECTIVE` |
| 4 | `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` | AC-P6 × subsampling decision note | `DECISION NOTE — NOT AN OWNER DECISION — OWNER DECISION STILL REQUIRED` (historical; M-04 resolved by owner) |
| 5 | `AC11_D10_M04_OWNER_DECISION_RECORD.md` | Owner decision M-04 record: Option 1 selected, `METHOD_INAPPLICABLE`, three AC-P6 × subsampling identities | `OWNER-SELECTED DECISION DIRECTION — PREPARED FOR APPEND-ONLY RECORDING` |

---

## 2. Files modified (narrow D10 document corrections)

| # | File | Sections changed | Nature of change |
|---|------|-----------------|------------------|
| 5 | `AC11_D10_OWNER_DECISION_DRAFT.md` | §7 (AC-P6 applicability), Proposed D10-I4, Blocker B4, §12 Blocker B4 | Reflect owner-selected Option 1 for M-04 (`METHOD_INAPPLICABLE`); AC-P6 × subsampling excluded from computation/reporting/PASS; §3.7 extension flagged as owner inference; raw inventory preserved at 278; working applicable set 275 pending manifest approval |
| 6 | `AC11_D10_SEED_DECISION_MATRIX.md` | §3 (Option A), §9 compliance confirmation | Reflect owner Option A selection; amendment requirement explicit |
| 7 | `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` | M-09 row (§4), M-01/M-04 detailed entries (§5), §6 seed design resolution | Reflect Option A selected; AC-P6 extension to §3.7 flagged as inference; multiplicity ~65 clarified as not preregistered; M-04 owner-selected Option 1 |
| 8 | `AC11_D10_MINIMUM_COMPLETION_PATH.md` | L1-7 (§3), dependency graph (§7.1, §9), minimalness (§7.3), L1-4 (§3) | Reflect Option A selected as owner decision; L1-7 no longer open; L1-4 reflects owner-selected M-04 |
| 9 | `AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` | §9 (unresolved items table), §10 (files modified), §14 (implementation package record) | Record D10 implementation package; Option A selected; amendment pending; M-04 owner-selected (append-only update note) |
| 10 | `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` | New section 6 (AC-P6 × subsampling applicability interpretation) | Narrowly scoped provision: frozen §3.7 literal scope, AC-P6 delegation to AC-N8, owner interpretation, three task identities, exclusion from computation/PASS, continued raw-inventory presence; `DRAFT — NOT APPROVED — NOT EFFECTIVE` |
| 11 | `AC11_D10_TASK_INVENTORY.csv` | All AC-P rows with non-zero beta1 | CSV formatting defect corrected: split beta1 decimal values `0,1`/`0,2`/`0,4` → `0.1`/`0.2`/`0.4` (195 AC-P rows), restoring correct column alignment so standard CSV readers parse `inapplicable`, `protocol_applicable`, `source_file`, `source_line` correctly; substantive content unchanged |

**Documents NOT modified (preserved as historical records):**
- `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` — independent auditor's external position; read-only
- `AC11_D10_FINAL_CLOSURE_AUDIT.md` — final closure audit; historical record of review stage

**Frozen/prohibited-from-modification documents:**
- Frozen preregistration v1.4.0-AC11 (LF SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`)
- Canonical RC2 source code — identity established by content hash (repository `AC11_SOURCE_MANIFEST_SHA256.json`, `_manifest_hash = e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b`; `AC11_REVIEW_HANDOFF_INDEX.md` FILE 013–018): `run_ac11_confirmatory.py` = `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f`; `dgp_ac.py` = `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82`; `ac11_runner_common.py` = `444338fd6741f55c0ac32a1e70df0683fed795e2a51f1de775acaf094b2b1e03`. Commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` cited in D10 documents was not found in any locally available git repository; canonical identity is by hash, not by a locally verifiable commit SHA.
- Owner Decisions Log D1–D9 (git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`)
- No source filters, no frozen §3.7, no governance files modified

---

## 3. Owner-approved decisions versus unresolved decisions

### 3.1 Owner-approved decisions (from the owner's D10 direction)

| # | Decision | Source | Status |
|---|----------|--------|--------|
| O1 | Option A: retain CRN for original AC-11 per-cell CI coverage objective | Owner direction | APPROVED by owner |
| O2 | Canonical RC2 seed architecture retained; `comp_seed` already derives distinct bootstrap seeds per beta via `btag` (no bootstrap-level CRN); no `comp_seed`/`derive_dgp_seed`/runner changes under Option A | Owner direction | APPROVED by owner |
| O3 | Data-level seed sharing (shared DGP data seed via `derive_dgp_seed`, no beta input) is intentional and must be disclosed; bootstrap streams are distinct per beta | Owner direction | APPROVED by owner |
| O4 | Three positive beta levels are dependent; not independent confirmatory evidence | Owner direction | APPROVED by owner |
| O5 | Number of seed identities ≠ number of independent statistical units | Owner direction | APPROVED by owner |
| O6 | Neither 65 nor 195 approved as multiplicity denominator | Owner direction | APPROVED by owner |
| O7 | Frozen §10 does not establish multiplicity denominator; none retroactively adopted | Owner direction | APPROVED by owner |
| O8 | Option B not selected; no seed derivation changes authorized | Owner direction | APPROVED by owner |
| O9 | Formal amendment/addendum required before data-sharing/dependence interpretation is governed confirmatory design (amendment draft records distinct bootstrap seeds via `btag`, shared DGP data seed, dependence via shared data noise) | Owner direction | APPROVED by owner |
| O10 | Amendment not adopted merely by preparing draft | Owner direction | APPROVED by owner |
| O11 | Do not implement Option B or change seed derivation unless later evidence establishes necessity | Owner direction | APPROVED by owner |
| O12 | Do not automatically exclude AC-P6 × subsampling; preserve in raw inventory; resolve applicability explicitly | Owner direction | APPROVED by owner |
| O13 | Do not approve final task manifest yet | Owner direction | APPROVED by owner |
| O14 | Preserve all governance restrictions; no AC-11 execution authorized | Owner direction | APPROVED by owner |
| O15 | AC-P6 × subsampling classified `METHOD_INAPPLICABLE` (Option 1); three identities retained in raw inventory; excluded from computation/PASS; working applicable set 275 pending manifest approval | Owner direction (M-04) | APPROVED by owner (decision direction prepared for append-only recording) |

### 3.2 Unresolved decisions (owner decision still required)

| # | Decision | Nature | Stage | Required by |
|---|----------|--------|-------|-------------|
| U1 | AC-P6 × subsampling classification — **RESOLVED by owner decision M-04 (Option 1, METHOD_INAPPLICABLE)** | Was genuine owner choice; §3.7 extension is inference, not explicit clause; now owner-selected | L1-4 (complete) | Owner (M-04 — decision made) |
| U2 | Exact task manifest scope, serialization, and hash approval | Owner approval required; candidate `task_hash=a94edd78…` not verified | L1-5 | Owner (M-05) |
| U3 | Formal amendment adoption for Option A | Governance semantics; amendment procedures not present locally | L1-7 (procedural) | Owner + governance |
| U4 | D10 decisions recorded in Owner Decisions Log (append-only) | Log contains D1–D9 only; no D10 entry exists | L1-8 | Owner |
| U5 | STOP file resolution | Governance act outside D10 | L3-1 | Governance owner |
| U6 | Research Status PAUSED → lifted | Governance act outside D10 | L3-2 | Governance owner |
| U7 | `can_run_confirmatory` = ALLOW | Governance act outside D10 | L3-3 | Governance owner |
| U8 | D9 critic signoff = APPROVED | Independent critic (external to D10) | L3-4 | Independent critic |
| U9 | 153 vs 148: production of 153-cell enumeration or documented explanation | Missing 2026-11-29 D6 seed-verification artifact | L2-4 (seed provenance) | Owner |

---

## 4. Formal amendment content and approval status

### 4.1 Amendment draft file

`AC11_D10_FORMAL_AMENDMENT_DRAFT.md` — `DRAFT — NOT APPROVED — NOT EFFECTIVE`

### 4.2 Amendment content (narrow, six required elements)

| Element | Content | Location in draft |
|---------|---------|-------------------|
| A-1 | Intentional acceptance of CRN and beta-level seed reuse | §3.1 |
| A-2 | Explicit dependence of the three positive beta-level task groups | §3.2 |
| A-3 | Interpretation of COMPLETED criteria per cell | §3.3 |
| A-4 | Exact status of Series A and Series B; supported/unsupported independence claims | §3.4 |
| A-5 | Multiplicity: frozen protocol does not establish denominator; no 65 or 195 retroactively adopted | §3.5 |
| A-6 | Claims supported and not supported by the amended design | §3.6 |

### 4.3 Series A / Series B independence verification

The draft does **not** state that Series A and B are independent merely because they use different base seeds. It verifies:

- Distinct base seeds: Series A = 555774268 (NEW, fresh, via `secrets`); Series B = 2026112704 (RESERVED, UNUSED)
- Cross-series seed disjointness: `|A ∩ B| = 0`, structurally guaranteed (cyclic distance margin 551,379,946 vs maximum offset span 19,021)
- Series-level independence: SUPPORTED at series level only
- Beta-level within-series independence: NOT SUPPORTED (CRN + shared data noise)
- Number of independent cross-beta units per series: `INSUFFICIENT EVIDENCE` — actual randomization paths and protocol requirements must be verified before any multiplicity use

### 4.4 Approval status

`DRAFT — NOT APPROVED — NOT EFFECTIVE`. The amendment does not self-approve. It is suitable for owner review and later formal approval. The companion proposed D10 entry selects Option A but does not adopt this amendment.

---

## 5. AC-P6 × subsampling: evidence and recommendation

### 5.1 Evidence summary

| Evidence item | Finding |
|---------------|---------|
| Frozen §3.7 (line 125) | Excludes subsampling for AC-N6, AC-N8, AC-N12 at n=300; does NOT mention AC-P6 |
| `dgp_ac.py` line 316 | `dgp_AC_P6_heavy_tails` delegates to `dgp_AC_N8_heavy_tails` (df=5 heavy-tail) |
| Source map `DGP_SIZE_VALID_CI` | 3 AC-P6 × subsampling entries at lines 469/478/487 (beta1=0.10/0.20/0.40) |
| §5.2 subsampling blocker | Subsampling family CANNOT BE MET at n=300; documented blocker |
| D1–D9 Owner Decisions Log | No mention of AC-P6; I4 unresolved by any D1–D9 wording |
| Adjudication F5 | §3.7 extension to AC-P6 is inference, not explicit clause |

### 5.2 Owner-selected interpretation (Option 1)

| Interpretation | Classification | Basis | Consequence |
|----------------|---------------|-------|-------------|
| 1. Inapplicable (exclude) — **OWNER-SELECTED** | `METHOD_INAPPLICABLE` | §3.7 excludes AC-N8; AC-P6 inherits AC-N8 structure via `dgp_AC_P6_heavy_tails` → `dgp_AC_N8_heavy_tails` delegation (owner inference, not explicit clause) | 275 applicable; 64 report-only; 211 non-report-only; 23 subsampling; 188 core; 3 inapplicable |
| 2. Intentional diagnostic | Protocol-applicable | Not selected | 278 applicable; 65 report-only; 213 non-report-only; 24 subsampling; 189 core; 0 inapplicable |
| 3. Defer | Disputed | Not selected | Raw inventory 278 preserved; manifest pending |

### 5.3 Owner decision (M-04 — Option 1 selected)

The project owner has selected **Option 1** from `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` (Interpretation 1). All three AC-P6 × `subsampling_studentized` entries are classified as `METHOD_INAPPLICABLE` under an owner-approved applicability interpretation extending frozen §3.7 to AC-P6 via AC-N8 delegation.

- **Technical basis:** AC-P6 delegates to `dgp_AC_N8_heavy_tails`, inheriting AC-N8's heavy-tail structure.
- **Normative qualification:** Owner interpretation extending §3.7, not a verbatim frozen-preregistration clause (§3.7 names AC-N6/N8/N12, not AC-P6).
- **Consequence:** The three entries are excluded from confirmatory computation and PASS evaluation.
- **Raw inventory preserved:** All three identities remain in the raw source inventory (278); none is deleted, hidden, or erased. Working applicable task-set count under M-04: 275, pending final manifest approval.
- **Manifest:** Not yet approved. Manifest approval remains pending (M-05 / L1-5). No final manifest hash is generated or approved at this stage.
- **Execution:** Not authorized.

Full record: `AC11_D10_M04_OWNER_DECISION_RECORD.md`.

---

## 6. Task-count implications (without approving a denominator)

| Set | Count | Status | Notes |
|-----|-------|--------|-------|
| Raw source-map inventory (L0) | 278 | Verified, not approved | All entries in `DGP_SIZE_VALID_CI`; includes all 3 AC-P6 × subsampling identities |
| AC-P6 × subsampling classified `METHOD_INAPPLICABLE` | 3 | Owner-selected (M-04, Option 1) | AC-P6 × subsampling at beta1=0.10/0.20/0.40 |
| Protocol-applicable working set (L1) | 275 | Applicable under owner-approved M-04 interpretation | 278 − 3 AC-P6 × subsampling; **not** an approved manifest denominator |
| Report-only (beta1=0.10) | 64 | Under M-04 interpretation | 65 − 1 AC-P6 subsampling at 0.10 (inapplicable) |
| Non-report-only applicable (L3) | 211 | Under M-04 interpretation | 275 − 64 |
| Applicable subsampling | 23 | Under M-04 interpretation | Within 211 set; AC-P6 subsampling excluded |
| Core acceptance-evaluable | 188 | Under M-04 interpretation | 211 − 23 |

Arithmetic cross-check: 64 + 23 + 188 = 275 ✓

**No denominator is approved by this package.** The numbers above are forensic reconstructions under the owner-approved M-04 interpretation. The working applicable set count of 275 is **not** an already-approved manifest denominator. The final task manifest remains pending owner approval. No final manifest hash is generated or approved at this stage.

---

## 7. Manifest status

`PENDING — NOT APPROVED`

- No owner-approved task manifest exists.
- Forensic hashes computed (278/275/211/188/64/23/3) are NOT approved.
- Candidate Task Manifest `task_hash=a94edd78…` serialization undetermined; not verified binding.
- Owner must approve one exact manifest + serialization/order/hash (M-05 / L1-5) after AC-P6 decision (M-04 / L1-4) is resolved.
- Do not generate a final approved task-set hash or label any reconstructed set as approved.

---

## 8. Unchanged governance state (absolute restrictions)

| Setting | Value | Changed? |
|---------|-------|----------|
| Research Status | `PAUSED` | NO |
| STOP | `PRESENT` | NO |
| `can_run_confirmatory` | `NOT ALLOW` | NO |
| D9 critic signoff | `PENDING` | NO |
| Layer 3 | `NOT AUTHORIZED` | NO |
| AC-11 PASS | `NOT ESTABLISHED` | NO |
| Frozen preregistration v1.4.0-AC11 | SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | NO |
| Canonical RC2 source | Commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` | NO |
| Owner Decisions Log D1–D9 | D1–D9 only; no D10 | NO |
| No commits or pushes to GitHub | — | NO |

---

## 9. Confirmation: no prohibited computation, test, RNG execution, or governance mutation

The following confirmations apply to all work performed in preparing this package:

1. **No source code modified.** `comp_seed`, `derive_dgp_seed`, RC2 runners, and all canonical RC2 files unchanged.
2. **No frozen v1.4.0-AC11 preregistration modified.** Base document remains byte-identical (LF SHA-256 verified).
3. **No preregistration changes made.** Amendment is a separate draft file, not applied to frozen document.
4. **No Runner changes made.** `run_ac11_confirmatory.py` and `run_ac11_confirmatory_parallel.py` unchanged.
5. **No ExperimentGate invoked.** No Gate execution, no `can_run_confirmatory` change.
6. **No Registry mutations.** No Registry state changed.
7. **No STOP file changed.** `user_data/autonomous_stop.txt` untouched.
8. **No governance changes made.** Research Status, `can_run_confirmatory`, critic signoff, Layer 3 all unchanged.
9. **No task manifest created or approved.** Forensic hashes only; marked NOT APPROVED.
10. **No confirmatory, diagnostic, development, Monte Carlo, or statistical simulation run.**
11. **No RNG-consuming code executed.** All analysis was static inspection, deterministic arithmetic, and document comparison.
12. **No commits or pushes to GitHub performed.**
13. **No previous D10 document modified except the narrow corrections listed in Section 2.**
14. **`test_manifest_gate.py` was NOT executed.**
15. **Clean-room reproduction was NOT performed.**
16. **Checkpoint/resume verification was NOT performed.**
17. **Independent audit (`AC11_D10_INDEPENDENT_MATRIX_AUDIT.md`) was NOT modified.**
18. **Final closure audit (`AC11_D10_FINAL_CLOSURE_AUDIT.md`) was NOT modified.**
19. **Owner Decisions Log D1–D9 was NOT modified.** D1–D9 preserved verbatim.
20. **No execution prompt created.** No Layer 3 authorization created or implied.

---

## 10. Changelog for modified D10 decision documents

Each modified document receives a concise changelog appended at its end. The changelogs record:

- Which sections were changed
- What the owner-approved Option A direction requires
- That the draft amendment is NOT approved/adopted
- That AC-P6 applicability is resolved by owner decision M-04 (Option 1, METHOD_INAPPLICABLE)
- That final manifest approval remains pending
- That execution authorization remains absent

See the end of each modified document (`AC11_D10_OWNER_DECISION_DRAFT.md`, `AC11_D10_SEED_DECISION_MATRIX.md`, `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md`, `AC11_D10_MINIMUM_COMPLETION_PATH.md`, `AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md`) for the per-document changelog entries.

---

## 11. Cross-document consistency verification

All outputs in this package were re-read and cross-checked:

- The Option A selection in the proposed D10 entry matches the amendment draft (A-1: CRN intentional; A-2: beta-level dependence).
- Neither document claims 65 or 195 as a multiplicity denominator; both state frozen §10 does not establish one.
- Neither document states Series A and B are independent merely because of different base seeds; both verify series-level independence and mark beta-level within-series dependence as NOT SUPPORTED / INSUFFICIENT EVIDENCE for cross-beta units.
- The AC-P6 decision note and M-04 record document owner-selected Option 1 (`METHOD_INAPPLICABLE`); the §3.7 extension to AC-P6 is flagged as owner inference, not explicit clause; the 3 entries remain in raw inventory and are transparently documented as excluded.
- No document describes the reconstructed task set as owner-approved; all hashes are marked NOT APPROVED.
- All documents agree: Option A remains owner-selected; formal amendment remains pending approval; Option 1 for M-04 is owner-selected; AC-P6 × subsampling is `METHOD_INAPPLICABLE` under the owner's interpretation; the three identities remain in raw inventory; working applicable task-set count is 275, not yet an approved manifest; manifest approval remains pending; no execution authorization exists.
- All documents confirm governance state unchanged: STOP PRESENT, PAUSED, `can_run_confirmatory` NOT ALLOW, critic PENDING, Layer 3 NOT AUTHORIZED, AC-11 PASS NOT ESTABLISHED.
- No document authorizes execution, approves the amendment, approves the manifest, or creates a D10 entry in the authoritative log.

---

**End of implementation package.** `DOCUMENTATION ONLY — NO EXECUTION AUTHORIZED`. No execution prompt, no Layer 3 authorization, and no governance mutation is created or implied.
