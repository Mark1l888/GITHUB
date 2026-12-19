# AC-P6 × Subsampling Decision Note

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Decision note date:** Sat Dec 05 2026  
**Status:** `DECISION NOTE — NOT AN OWNER DECISION — OWNER DECISION STILL REQUIRED`  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state:** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.

---

## 1. Purpose

This decision note performs a focused static analysis of the three AC-P6 × subsampling task entries present in the canonical RC2 source map. The owner has directed that these tasks must **not** be automatically excluded; they must be preserved in the raw inventory and their protocol applicability resolved explicitly before finalizing the task manifest. This note does **not** infer that preservation in inventory is equivalent to approval of inclusion in the final confirmatory manifest.

No frozen source (§3.7) or source filter is modified.

---

## 2. Evidence

### 2.1 Frozen §3.7 (preregistration v1.4.0-AC11, line 125)

| Row | Method | CI procedure | Levels | Applicable DGP structures |
|-----|--------|-------------|--------|--------------------------|
| subsampling_studentized | Studentized subsampling (b=6) | 90/95/99 | Simple structures only; **NOT AC-N6, AC-N8, AC-N12 at n=300** |

**Key fact:** §3.7 explicitly names **AC-N6, AC-N8, AC-N12**. It does **not** mention AC-P6.

### 2.2 AC-P6 delegation (canonical RC2 `dgp_ac.py`, line 314–316)

```python
def dgp_AC_P6_heavy_tails(n, R, beta1=0.20, beta0=0.0, df=5.0, seed=None):
    """AC-P6: Heavy-tailed errors alternative."""
    return dgp_AC_N8_heavy_tails(n, R, beta1=beta1, beta0=beta0, df=df, seed=seed)
```

**Key fact:** AC-P6 delegates to `dgp_AC_N8_heavy_tails` (heavy-tail, df=5). AC-P6 inherits AC-N8's heavy-tail structure.

### 2.3 Canonical RC2 task enumeration (`DGP_SIZE_VALID_CI`, `run_ac11_confirmatory.py`, lines 237–550)

The source map contains three AC-P6 × subsampling entries:

| # | Task identity | Source line | beta1 | Report-only? |
|---|---------------|-------------|-------|--------------|
| 1 | `AC-P6\|positive\|beta1=0.1\|subsampling_studentized` | line 469 | 0.10 | YES |
| 2 | `AC-P6\|positive\|beta1=0.2\|subsampling_studentized` | line 478 | 0.20 | NO |
| 3 | `AC-P6\|positive\|beta1=0.4\|subsampling_studentized` | line 487 | 0.40 | NO |

Each entry's method list (lines 469–495) includes `subsampling_studentized` among 9 methods for each beta level.

### 2.4 §5.2 subsampling blocker (preregistration v1.4.0-AC11, lines 154–158)

> Subsampling at n=300 cannot achieve consistent coverage across all DGPs. No single b achieves coverage within MC CI at all three levels across all DGPs; on **AC-N6, AC-N8, AC-N12** no b works at any level (tested b=4–30). b=6 (= floor(300^(1/3))) is the theoretically justified default, but subsampling works only on simple DGPs (IID, AR, hetero-only) with DGP-appropriate b (8–15).
>
> **Action:** b=6 fixed as default. Subsampling results reported honestly per DGP×level. The subsampling method-family requirement (≥1 passing method×DGP at all 3 levels) **CANNOT BE MET** at n=300 — documented blocker, not forced to PASS.

### 2.5 Explicit owner decisions (D1–D9, Owner Decisions Log)

D1–D9 were scanned for any mention of AC-P6, subsampling applicability to positive DGPs, or the three AC-P6 × subsampling entries. **No D1–D9 entry mentions AC-P6.** The log is silent on AC-P6 × subsampling applicability.

- D4: 12-method set authoritative; subsampling_studentized b=6 in; b=7 rejected. Does not address AC-P6 specifically.
- D5: Subsampling family cannot be met at n=300; honest FAIL not forced PASS. Does not address AC-P6 specifically.
- D6: Seed allocation; 153 compute cells. Does not address AC-P6 subsampling.
- No D1–D9 entry resolves I4 (AC-P6 × subsampling applicability); "AC-P6" never appears in the log.

### 2.6 Prior forensic/adjudication findings (F5)

The independent audit adjudication (F5) confirmed:
- §3.7 names AC-N6, AC-N8, AC-N12 (not AC-P6).
- AC-P6 delegates to `dgp_AC_N8_heavy_tails`.
- Extending §3.7 to AC-P6 is **inference, not an explicit clause**.
- M-04 (AC-P6 × subsampling applicability) remains M (mandatory — owner must classify), but the basis must be explicitly stated as owner interpretation.

---

## 3. Competing interpretations

### Interpretation 1: AC-P6 × subsampling is inapplicable (exclude from PASS/computation)

**Basis:** AC-P6 delegates to `dgp_AC_N8_heavy_tails`; §3.7 excludes subsampling for AC-N8 at n=300 ("simple structures only; NOT AC-N6, AC-N8, AC-N12"). The exclusion extends by structural inheritance to AC-P6.

**Status:** Reasonable inference but **not an explicit preregistration clause**. §3.7 names AC-N8, not AC-P6.

**Consequence:** 3 entries excluded from 278 → 275 protocol-applicable. Report-only count: 65 beta1=0.10 − 1 (AC-P6 subsampling at 0.10) = 64. Non-report-only applicable: 275 − 64 = 211. Applicable subsampling: 23 (within 211). Core: 188.

### Interpretation 2: AC-P6 × subsampling is an intentional diagnostic (include, report as blocker)

**Basis:** The source map deliberately includes subsampling for AC-P6 at all 3 beta levels. No documentation explains the inclusion as an error. Could be an intentional diagnostic to document subsampling failure on heavy-tail positive controls.

**Status:** No source comment, no preregistration carve-out, no stage report justifies inclusion. Not supported by explicit evidence.

**Consequence:** All 3 entries retained as protocol-applicable; beta1=0.10 one is report-only; the 0.20/0.40 ones are claim-bearing subsampling tasks reported as blockers. Task counts differ from Interpretation 1.

### Interpretation 3: AC-P6 × subsampling is an invalid entry (remove from source map)

**Basis:** If §3.7 exclusion applies, the entries should not exist in the source map; their presence is a coding error.

**Status:** Not confirmed as coding error. No documentation labels them invalid. Removal would modify canonical source (prohibited).

**Consequence:** Would require source-map modification — not permitted under current restrictions.

---

## 4. Classification distinction

| Category | Meaning | Count | Evidence basis |
|----------|---------|-------|----------------|
| Raw source enumeration | All tasks in `DGP_SIZE_VALID_CI` | 278 | Deterministic AST parsing of canonical RC2 source |
| Explicitly protocol-applicable | Tasks not excluded by explicit preregistration clause | 275 (under Interpretation 1) | §3.7 names AC-N6/N8/N12; AC-P6 extension is inferred |
| Disputed applicability | AC-P6 × subsampling entries (3 tasks) | 3 | §3.7 silent on AC-P6; inference required |
| Owner-approved final task set | Not yet determined | TBD | Owner decision M-04 required |

**The owner's instruction to preserve these tasks in inventory is NOT equivalent to approval of their inclusion in the final confirmatory manifest.** Preservation in the raw inventory (278) is distinct from protocol applicability (275 or alternative) and from final manifest approval.

---

## 5. Consequences for task counts and manifest identity

| Decision | Total applicable | Report-only (beta1=0.10) | Non-report-only applicable | Applicable subsampling | Core acceptance-evaluable | Inapplicable AC-P6 × subsampling |
|----------|-----------------|-------------------------|---------------------------|----------------------|--------------------------|----------------------------------|
| Interpretation 1 (inapplicable) | 275 | 64 | 211 | 23 | 188 | 3 |
| Interpretation 2 (intentional diagnostic) | 278 | 65 | 213 | 24 | 189 | 0 |
| No decision (status quo) | 278 raw | unresolved | unresolved | unresolved | unresolved | 3 present in source |

**Manifest identity impact:** The exact manifest hash depends on which interpretation prevails. No denominator (275, 278, 213, 211, 188, etc.) is approved by this note. The manifest remains pending owner decision.

---

## 6. Recommendation

**Recommend Interpretation 1 as the working classification**, with the following caveats:

1. Classify all three AC-P6 × subsampling entries as `METHOD_INAPPLICABLE` pending owner clarification, based on the reasoned inference that AC-P6 inherits AC-N8's heavy-tail structure and §3.7 excludes subsampling for AC-N8 at n=300.
2. **Explicitly label this as owner inference, not an explicit preregistration clause.** §3.7 names AC-N6/N8/N12 only; the extension to AC-P6 is not written in the protocol.
3. Do **not** modify frozen §3.7 or source filters.
4. Do **not** remove the 3 entries from the raw inventory (278). Preserve them as disputed.
5. Record that the denominator 275 (278 − 3) depends on the owner's M-04 decision and is **not** undisputed protocol-defined.

**This recommendation is not an owner decision.** The owner must make the explicit classification decision.

---

## 7. Exact owner decision still required

The owner must explicitly decide (M-04 / L1-4):

> **How are the three AC-P6 × subsampling entries classified?**
>
> - **Option 1:** `METHOD_INAPPLICABLE` — excluded from computation, reporting, and PASS evaluation (based on §3.7 extension via AC-N8 delegation; inference, not explicit clause). Denominator 275.
> - **Option 2:** Intentional diagnostic — retained as protocol-applicable; beta1=0.10 report-only; beta1=0.20/0.40 reported as blockers. Denominator 278.
> - **Option 3:** Defer — preserve in raw inventory; do not classify as applicable or inapplicable until normative evidence is produced. Manifest pending.

**No decision is made by this note.** The owner must select one option before the task manifest can be finalized.

---

## 8. Cross-references

- Proposed D10 owner decision entry: `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md`
- Formal amendment draft: `AC11_D10_FORMAL_AMENDMENT_DRAFT.md`
- Owner decision implementation package: `AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md`
- Frozen preregistration v1.4.0-AC11 §3.7 (line 125): `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\preregistration_identity\AC11_PREREGISTRATION_V1_4_0_AC11.md`
- Canonical RC2 `dgp_ac.py` (AC-P6 delegation, line 316): `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\dgp_ac.py`
- Canonical RC2 `run_ac11_confirmatory.py` (AC-P6 subsampling entries, lines 469/478/487): `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\run_ac11_confirmatory.py`
- Owner Decisions Log D1–D9: D1–D9 preserved verbatim; no D10 entry exists

---

**End of decision note.** `DECISION NOTE — NOT AN OWNER DECISION — OWNER DECISION STILL REQUIRED`. No execution prompt, no Layer 3 authorization, and no governance mutation is created or implied.
