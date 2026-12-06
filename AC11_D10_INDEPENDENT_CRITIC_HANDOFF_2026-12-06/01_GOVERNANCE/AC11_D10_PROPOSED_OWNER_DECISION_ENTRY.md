# AC-11 Owner Decision D10 — PROPOSED Entry (Append-Only Draft)

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Proposed entry date:** Sat Dec 05 2026  
**Status:** `PROPOSED — NOT AN OWNER DECISION — NOT RECORDED IN AUTHORITATIVE LOG`  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state at time of drafting:** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.

---

## Convention

This document is a **proposed append-only D10 entry** for the Owner Decisions Log. It is presented for owner review only.

**This document does NOT:**
- Create, amend, or append any D1–D9 decision.
- Create a D10 entry in the authoritative Owner Decisions Log.
- Overwrite or modify any historical D1–D9 entry.
- Constitute an owner decision merely by existing.
- Authorize any confirmatory, diagnostic, development, Monte Carlo, or statistical validation execution.

**Authoritative Owner Decisions Log status:** The log contains exactly D1–D9 (verified by exact text scan; no D10 entry exists). This proposed entry is a separate file and does not claim that the authoritative log has been updated. D1–D9 are preserved verbatim and are not rewritten here.

---

## D10 — Beta-level common random numbers (CRN) and seed design for AC-11 confirmatory validation

**Option selected:** **Option A — Retain canonical RC2 common random numbers** for the original AC-11 per-cell CI coverage objective.

### 1. Option A selection

The owner selects **Option A** for the original AC-11 per-cell CI coverage objective. Under Option A:

- Canonical RC2 `comp_seed(series_seed, dgp_id, method_name)` remains unchanged.
- `derive_dgp_seed(base_seed, tag)` remains unchanged.
- No change to `comp_seed`, `derive_dgp_seed`, RC2 runners, or frozen preregistration v1.4.0-AC11 is authorized by this entry.
- Option B is **not selected**. No seed derivation changes are authorized unless later evidence establishes that they are necessary.

### 2. CRN remains in the current RC2 design

Common random numbers (CRN) remain in the current RC2 design. `comp_seed(series_seed, dgp_id, method_name)` does not accept `beta1` as an input. Consequently:

- For each of the 65 positive `(dgp_id, method_name)` pairs, all three effect levels (beta1 = 0.10, 0.20, 0.40) receive the **same** bootstrap seed value.
- `derive_dgp_seed(base_seed, dgp_tag)` also has no beta input, so the DGP data seed is shared across effect levels.
- Positive DGP wrappers forward the seed unchanged to the corresponding negative-DGP generator (e.g., AC-P6 delegates to `dgp_AC_N8_heavy_tails`), so the three effect levels use the same underlying random draws; the outcome differs only by the beta1 effect term.

### 3. Beta-level seed sharing is intentional and must be disclosed

Under the selected Option A design, beta-level seed sharing across the three positive effect levels is **intentional** (accepted CRN), not an undocumented defect or silent change. This intentional acceptance must be disclosed in all reporting and analysis-plan documentation.

### 4. The three positive beta levels are dependent

The three positive beta levels (0.10, 0.20, 0.40) within each `(dgp_id, method_name)` pair are **strongly dependent** (common random numbers + shared data noise). They **must not** be presented as independent confirmatory evidence. They must not be counted as independent units in multiplicity or inferential claims.

### 5. Number of seed identities is not the number of independent statistical units

The number of distinct seed identities (148 per series: 83 negative + 65 positive) is a **deterministic seed-allocation property**, not the number of independent statistical units. Cells within one DGP share one data set; positive-control effect levels share both bootstrap seed and data noise across beta levels. Distinct numeric seed values do not imply statistical independence when structural components (n=300, n_rep=10,000, same estimator, same nominal levels) are shared.

### 6. Neither 65 nor 195 is approved as a multiplicity denominator

Neither 65 (unique positive `(dgp_id, method_name)` pairs) nor 195 (positive task identities at three beta levels) is approved as a multiplicity denominator for AC-11 CI-coverage acceptance.

### 7. Frozen §10 does not establish a multiplicity denominator

Frozen v1.4.0-AC11 §10 states that the applicability of the multiplicity policy to the AC-11 CI-coverage acceptance family "is not established and is not silently imported." Frozen §10 does **not** establish a multiplicity denominator. No denominator of 65, 195, 148, 278, or any other number is being retroactively adopted or invented. Any multiplicity-control strategy requires a separate governed amendment.

### 8. Option B not selected; no seed derivation changes authorized

Option B (per-task seed identities including beta/effect) is **not selected**. No changes to `comp_seed`, `derive_dgp_seed`, or any RC2 runner are authorized by this entry. Any future change would require a separate owner decision and governed preregistration amendment.

### 9. Formal amendment/addendum required

A formal preregistration amendment/addendum to v1.4.0-AC11 is required before treating the selected CRN interpretation as a governed confirmatory design. The amendment must, at minimum:

(a) Record CRN acceptance as intentional;
(b) State that the three positive effect levels are dependent (not independent evidence);
(c) Specify that no multiplicity rule (~65 or 195) is preregistered for AC-11 CI-coverage acceptance;
(d) Confirm COMPLETED criteria are evaluated per-cell with Series A and Series B as independent series.

### 10. Amendment not yet adopted

The amendment has **not** been adopted merely by preparing this draft or the companion formal amendment draft (`AC11_D10_FORMAL_AMENDMENT_DRAFT.md`). Approval remains pending owner review and formal adoption.

### 11. Series A and Series B independence

- Series A (seed 555774268) and Series B (seed 2026112704) are distinct seeds; cross-series seed disjointness is structurally guaranteed and verified: `|A ∩ B| = 0`. Series-level independence is supported by the actual source (distinct base seeds, `comp_seed` parameterized by series_seed).
- Independence between the three positive beta levels **within** a series is **not** supported (they share seeds via CRN).
- Any claim that Series A and Series B are independent "merely because they use different base seeds" is supported at the series level only; it does not extend to beta-level independence within a series.

### 12. Governance restrictions preserved

All governance restrictions remain unchanged and in force:
- Research Status: `PAUSED`
- STOP: `PRESENT`
- `can_run_confirmatory`: `NOT ALLOW`
- D9 critic signoff: `PENDING`
- Layer 3: `NOT AUTHORIZED`
- AC-11 PASS: `NOT ESTABLISHED`

No confirmatory execution is authorized by this entry.

---

## D10-M-04 — AC-P6 × subsampling applicability: Option 1 selected, METHOD_INAPPLICABLE

**Owner decision:** Option 1 from `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` (Interpretation 1) is now **owner-selected**.

### Classification

All three AC-P6 × `subsampling_studentized` task entries are classified as:

> `METHOD_INAPPLICABLE`

### Affected task identities

| # | Task identity | beta1 | Source line |
|---|---------------|-------|-------------|
| 1 | `AC-P6|positive|beta1=0.1|subsampling_studentized` | 0.10 | `run_ac11_confirmatory.py` line 469 |
| 2 | `AC-P6|positive|beta1=0.2|subsampling_studentized` | 0.20 | `run_ac11_confirmatory.py` line 478 |
| 3 | `AC-P6|positive|beta1=0.4|subsampling_studentized` | 0.40 | `run_ac11_confirmatory.py` line 487 |

### Technical basis

AC-P6 delegates to `dgp_AC_N8_heavy_tails` per canonical RC2 `dgp_ac.py` (AC-P6 → `dgp_AC_N8_heavy_tails`, inheriting AC-N8's heavy-tail structure, df=5). Frozen preregistration §3.7 excludes subsampling for AC-N6, AC-N8, AC-N12 at n=300 ("Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300"). The extension of this exclusion to AC-P6 by structural inheritance is the technical basis for the owner's interpretation.

### Normative qualification

This is an **owner-approved applicability interpretation**, not a verbatim frozen-preregistration clause. Frozen §3.7 explicitly names AC-N6, AC-N8, AC-N12 but does not explicitly name AC-P6. The extension to AC-P6 is reasoned (AC-P6 inherits AC-N8's heavy-tail structure) but is not written in the protocol. The denominator 275 (278 − 3) depends on this owner interpretation and is not undisputed protocol-defined.

### Consequence

The three entries are excluded from confirmatory computation and PASS evaluation. They remain present in the raw source inventory (278); none is deleted, hidden, or erased. Working applicable task-set count under M-04: 275 (not yet an approved manifest denominator).

### Task manifest

Not yet approved. Final manifest approval remains pending (M-05 / L1-5). No final manifest hash is generated or approved at this stage.

### Execution

Not authorized. No execution prompt is created. No Layer 3 authorization is created or implied. Governance restrictions remain unchanged (Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`).

Full record: `AC11_D10_M04_OWNER_DECISION_RECORD.md`.

---

### Approval status of this M-04 direction

This section records an owner-approved decision direction prepared for append-only recording. It does **not** claim that M-04 has been inserted into the authoritative Owner Decisions Log. The log contains exactly D1–D9; no D10 entry exists. D1–D9 are preserved verbatim and are not rewritten here.

---

## D1–D9 preservation statement

Decisions D1 through D9 in the Owner Decisions Log are preserved verbatim. This proposed D10 entry does not edit, overwrite, or supersede any D1–D9 entry. It supplements them as a new proposed decision pending owner recording.

---

**End of proposed D10 entry.** This document is `PROPOSED — NOT AN OWNER DECISION — NOT RECORDED IN AUTHORITATIVE LOG`. No execution prompt, no Layer 3 authorization, and no governance mutation is created or implied.
