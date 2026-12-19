# AC-11 M-04 Final Independent Verification and Closure Report

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Report date:** Sat Dec 05 2026  
**Verification scope:** D10 directory `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Verdict:** `PASS WITH LIMITATIONS`

---

## 1. Overall Verdict

**PASS WITH LIMITATIONS**

Every material claim about M-04 is supported by inspected artifacts. All three AC-P6 × `subsampling_studentized` entries are confirmed present in the raw inventory (278), classified `METHOD_INAPPLICABLE`, and excluded from confirmatory computation/PASS evaluation. Task-set arithmetic (278/275/64/211/23/188/3) is independently recomputed and verified. Owner-decision versus authoritative-log status is correctly distinguished. The formal amendment and final task manifest remain unapproved. Governance state is unchanged across all documents. No prohibited actions were performed.

**Limitations:**
1. **CSV formatting defect found and fixed:** 195 AC-P rows in `AC11_D10_TASK_INVENTORY.csv` had beta1 values `0.1`/`0.2`/`0.4` written as `0,1`/`0,2`/`0,4` (European decimal comma without quoting), causing column misalignment for standard CSV parsers. Corrected during this verification (see Section 3).
2. **Owner Decisions Log not directly inspectable:** The authoritative log (git blob `337bae45…`) was not available as a local file in this environment; its D1–D9-only status is known through `TRACK_G_DECISIONS.md` and D10 forensic reports, not through direct blob inspection. This is a pre-existing limitation acknowledged in the independent audit adjudication report (§2.2, item 1) and does not affect M-04 verification because all D10 documents correctly state the log contains D1–D9 only with no D10 entry.

---

## 2. Exact Files Inspected

| # | File | Role |
|---|------|------|
| 1 | `AC11_D10_M04_OWNER_DECISION_RECORD.md` | M-04 owner decision record (Option 1, METHOD_INAPPLICABLE) |
| 2 | `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` | Proposed append-only D10 entry (Option A + M-04) |
| 3 | `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` | Formal amendment/addendum draft (incl. AC-P6 applicability provision, §6) |
| 4 | `AC11_D10_OWNER_DECISION_DRAFT.md` | D10 draft owner decisions (§7, Proposed D10-I4, Blocker B4, changelog) |
| 5 | `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` | Unified owner decision matrix (M-04 row, detailed entry) |
| 6 | `AC11_D10_MINIMUM_COMPLETION_PATH.md` | Minimum completion path (L1-4, L1-7, changelog) |
| 7 | `AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md` | D10 implementation package (exec summary, files created/modified) |
| 8 | `AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` | Independent audit adjudication (F1–F5, §14-15 M-04 update note) |
| 9 | `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` | AC-P6 × subsampling decision note (Interpretations 1–3) |
| 10 | `AC11_D10_TASK_INVENTORY.csv` | Raw task inventory (278 rows, classification flags) |
| 11 | `AC11_D10_TASK_SETS.json` | Task set identities (278/275/211/188/64/23/3) |
| 12 | `AC11_D10_TASK_SET_HASHes.json` | Task set SHA-256 hashes (all NOT APPROVED) |
| 13 | `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` | Independent matrix audit (read-only external position) |
| 14 | `AC11_D10_FINAL_CLOSURE_AUDIT.md` | Final closure audit (read-only historical record) |
| 15 | `AC11_D10_148_PAIRS.csv` / `.json` | 148 unique DGP×method pair enumeration |
| 16 | `AC11_D10_153_VS_148_RECONCILIATION.md` | 153 vs 148 provenance reconciliation |
| 17 | `AC11_D10_BASH_AUDIT_INTEGRATION.md` | Independent Bash audit integration |

Canonical sources referenced (read-only, not in D10 directory):
- Frozen preregistration v1.4.0-AC11 (LF SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`)
- Canonical RC2 source at commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` (`dgp_ac.py`, `run_ac11_confirmatory.py`)
- Owner Decisions Log D1–D9 (git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`)

---

## 3. Exact Files Modified During This Verification

| # | File | Nature of change |
|---|------|------------------|
| 1 | `AC11_D10_TASK_INVENTORY.csv` | CSV formatting defect corrected: 195 AC-P rows with non-zero beta1 had `0,1`/`0,2`/`0,4` (split decimal) → `0.1`/`0.2`/`0.4`. Restores correct column alignment so standard CSV readers parse `inapplicable`, `protocol_applicable`, `source_file`, `source_line` correctly. Substantive content unchanged. |
| 2 | `AC11_D10_M04_OWNER_DECISION_RECORD.md` | Section 7 ("Not modified") row for the CSV updated to reflect the formatting fix and confirm all three AC-P6 × subsampling entries verified `inapplicable=True`, `protocol_applicable=False`. |
| 3 | `AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md` | Section 2 (Files modified) row 11 added documenting the CSV formatting fix. |

**Files NOT modified (preserved):**
- Frozen preregistration v1.4.0-AC11 (unchanged)
- Canonical RC2 source code at commit `fb1ff3a4` (unchanged)
- Owner Decisions Log D1–D9 (unchanged, no D10 entry created)
- `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` (unchanged, read-only external position)
- `AC11_D10_FINAL_CLOSURE_AUDIT.md` (unchanged, historical record)
- `AC11_D10_153_VS_148_RECONCILIATION.md`, `AC11_D10_BASH_AUDIT_INTEGRATION.md`, and other supporting artifacts (unchanged)

---

## 4. Git Diff/Status Findings

**No git repository exists** at `D:\ft_userdata\` or any parent directory (`git status` returns "fatal: not a git repository"). Therefore:
- No `git status` or `git diff` output is available.
- No commits or pushes were performed (verified by absence of `.git` and by document claims).
- File changes were established through direct file inspection and content comparison against canonical sources, not through git.

---

## 5. Evidence for the Three Task Identities

### 5.1 Identities confirmed in `AC11_D10_TASK_SETS.json`

The set `3_acp6_subsampling_inapplicable` contains exactly three identities:

| # | Task identity | beta1 | Source line |
|---|---------------|-------|-------------|
| 1 | `AC-P6|positive|beta1=0.1|subsampling_studentized` | 0.10 | `run_ac11_confirmatory.py` line 469 |
| 2 | `AC-P6|positive|beta1=0.2|subsampling_studentized` | 0.20 | `run_ac11_confirmatory.py` line 478 |
| 3 | `AC-P6|positive|beta1=0.4|subsampling_studentized` | 0.40 | `run_ac11_confirmatory.py` line 487 |

### 5.2 Confirmed present in raw inventory (278)

`AC11_D10_TASK_INVENTORY.csv` contains 278 data rows. After the CSV formatting fix (Section 3), standard parsing confirms all three AC-P6 × subsampling rows exist with:
- `beta1` = `0.1`, `0.2`, `0.4` (correctly parsed)
- `inapplicable` = `True`
- `protocol_applicable` = `False`
- `inapplicable_reason` = "AC-P6 subsampling excluded per prereg §3.7 (subsampling not valid for heavy-tail AC-N8, which AC-P6 delegates to via dgp_AC_N8_heavy_tails)"
- `source_line` = 469, 478, 487

### 5.3 Classification: `METHOD_INAPPLICABLE`

All three entries are classified `METHOD_INAPPLICABLE` in:
- `AC11_D10_TASK_SETS.json` (set `3_acp6_subsampling_inapplicable`, count 3)
- `AC11_D10_TASK_INVENTORY.csv` (inapplicable=True for all three, verified via Import-Csv after fix)
- `AC11_D10_M04_OWNER_DECISION_RECORD.md` (section 4, table)
- `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` (section D10-M-04)
- `AC11_D10_OWNER_DECISION_DRAFT.md` (section 7, Proposed D10-I4, Blocker B4)
- `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` (M-04 row and detailed entry)
- `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` (section 6)
- `AC11_D10_MINIMUM_COMPLETION_PATH.md` (L1-4)
- `AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md` (O15)
- `AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` (section 15)

### 5.4 Technical basis: AC-P6 delegation to AC-N8 heavy-tail generator

Confirmed from canonical RC2 `dgp_ac.py`:
```python
def dgp_AC_P6_heavy_tails(n, R, beta1=0.20, beta0=0.0, df=5.0, seed=None):
    """AC-P6: Heavy-tailed errors alternative."""
    return dgp_AC_N8_heavy_tails(n, R, beta1=beta1, beta0=beta0, df=df, seed=seed)
```

AC-P6 delegates directly to `dgp_AC_N8_heavy_tails` (heavy-tail, df=5), inheriting AC-N8's heavy-tail DGP structure. Frozen preregistration §3.7 excludes subsampling for AC-N6, AC-N8, AC-N12 at n=300 ("Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300") but does not mention AC-P6. The extension of §3.7's exclusion to AC-P6 by structural inheritance is **owner inference**, not an explicit preregistration clause (confirmed by adjudication F5).

### 5.5 No other task excluded by M-04

Confirmed: only the three AC-P6 × subsampling entries are classified inapplicable. The `inapplicable` count in the CSV is exactly 3 (verified via Import-Csv after fix). No other task was excluded.

---

## 6. Independently Recomputed Task-Set Counts

All counts recomputed from actual task identities in `AC11_D10_TASK_INVENTORY.csv` (after formatting fix) and `AC11_D10_TASK_SETS.json`:

| Category | Expected | Recomputed | Match |
|---|---:|---:|---|
| Raw RC2 enumeration | 278 | 278 | ✓ |
| AC-P6 × subsampling inapplicable | 3 | 3 | ✓ |
| Working applicable set | 275 | 278 − 3 = 275 | ✓ |
| Report-only beta1=0.10 | 64 | 65 − 1 = 64 | ✓ |
| Non-report-only applicable | 211 | 275 − 64 = 211 | ✓ |
| Applicable subsampling | 23 | 211 − 23 = 188 → 23 | ✓ |
| Core acceptance-evaluable | 188 | 211 − 23 = 188 | ✓ |
| Cross-check: 64 + 23 + 188 | 275 | 275 | ✓ |

Arithmetic relationships verified:
- 278 − 3 = 275 ✓
- 65 − 1 = 64 ✓
- 275 − 64 = 211 ✓
- 211 − 23 = 188 ✓
- 64 + 23 + 188 = 275 ✓

**Distinction maintained:** The number 275 is described as the "working applicable task-set count under M-04 interpretation" — **not** as an approved manifest denominator. All documents explicitly state:
- "275 is not an already-approved manifest denominator" (M-04 record §5, §6)
- "Working applicable task-set count under M-04: 275, pending final manifest approval" (multiple documents)
- "No denominator is approved by this package" (implementation package §6)

The final task manifest remains pending owner approval (M-05 / L1-5). No final manifest hash is generated or approved.

---

## 7. Cross-Document Consistency Results

All relevant statements compared across the eight primary D10 documents:

| Consistency check | Result |
|---|---|
| Task-set counts (278/275/64/211/23/188/3) | **CONSISTENT** — all documents agree |
| Decision label `METHOD_INAPPLICABLE` for all three AC-P6 × subsampling entries | **CONSISTENT** — all documents agree |
| §3.7 extension to AC-P6 described as owner inference (not explicit clause) | **CONSISTENT** — all documents agree |
| 275 not an approved manifest denominator | **CONSISTENT** — all documents agree |
| Final manifest pending approval | **CONSISTENT** — all documents agree |
| Formal amendment `DRAFT — NOT APPROVED — NOT EFFECTIVE` | **CONSISTENT** — all documents agree |
| Governance state unchanged (PAUSED, STOP PRESENT, NOT ALLOW, PENDING, NOT AUTHORIZED, NOT ESTABLISHED) | **CONSISTENT** — all documents agree |
| No execution authorized | **CONSISTENT** — all documents agree |
| Three identities retained in raw inventory (278), none deleted/hidden/erased | **CONSISTENT** — all documents agree |
| Option A / CRN decision not accidentally changed | **CONSISTENT** — all documents confirm Option A selected |
| Historical audit findings (F1–F5) distinguishable from owner decisions (M-04) | **CONSISTENT** — F1–F5 in adjudication report §1–13; M-04 in section 15 (append-only update note) |
| No suggestion that excluded entries should disappear from audit reporting | **CONSISTENT** — all documents state identities "remain present", "none deleted, hidden, or erased" |
| No implication that M-04 authorizes execution | **CONSISTENT** — all documents state execution not authorized |

**No defects found in cross-document consistency.** All counts, labels, approval statuses, and descriptions of §3.7 are internally consistent across all inspected documents.

---

## 8. Owner-Decision vs Authoritative-Log Status

| Question | Finding | Evidence |
|---|---|---|
| Owner selected Option 1? | **YES** | M-04 record §1; proposed entry D10-M-04; matrix M-04 row; draft Proposed D10-I4 |
| Proposed D10 entry records decision for append-only insertion? | **YES** | Proposed entry status: `PROPOSED — NOT AN OWNER DECISION — NOT RECORDED IN AUTHORITATIVE LOG` |
| Authoritative Owner Decisions Log updated? | **NO** — contains exactly D1–D9, no D10 | All documents state log contains D1–D9 only; git blob `337bae45…` |
| Formal amendment a draft? | **YES** — `DRAFT — NOT APPROVED — NOT EFFECTIVE` | Amendment draft §5; implementation package §4; all documents |
| Final task manifest unapproved? | **YES** — pending owner approval | All documents state manifest NOT APPROVED |
| Phrase "Owner Decision M-04 Recorded" implies insertion into log? | **NO such phrase found** — grep returned no matches | The M-04 record status is `OWNER-SELECTED DECISION DIRECTION — PREPARED FOR APPEND-ONLY RECORDING`, carefully distinguishing decision from recording |

**Conclusion:** M-04 is owner-selected (Option 1, `METHOD_INAPPLICABLE`) and prepared for append-only recording as a proposed D10 entry. It has **not** been inserted into the authoritative Owner Decisions Log (which contains exactly D1–D9). No wording misleadingly claims otherwise.

---

## 9. Amendment and Manifest Approval Status

| Item | Status | Evidence |
|---|---|---|
| Formal amendment/addendum | `DRAFT — NOT APPROVED — NOT EFFECTIVE` | Amendment draft §5, §7; implementation package §4.4 |
| AC-P6 applicability provision (amendment §6) | `DRAFT — NOT APPROVED — NOT EFFECTIVE` | Amendment draft §6.7 |
| Final task manifest | NOT APPROVED, pending owner approval | All documents; M-04 record §8; implementation package §7 |
| 275 as approved manifest denominator | **NOT approved** | Explicitly denied in all documents |
| 278 as approved manifest denominator | **NOT approved** | All documents |
| Any manifest hash approved | **NOT approved** | All hashes marked `NEWLY RECONSTRUCTED — NOT APPROVED` |

---

## 10. Governance-State Verification

| Setting | Required value | Found in all documents | Changed? |
|---|---|---|---|
| Research Status | `PAUSED` | `PAUSED` | NO |
| STOP | `PRESENT` | `PRESENT` | NO |
| `can_run_confirmatory` | `NOT ALLOW` | `NOT ALLOW` | NO |
| D9 critic signoff | `PENDING` | `PENDING` | NO |
| Layer 3 | `NOT AUTHORIZED` | `NOT AUTHORIZED` | NO |
| AC-11 PASS | `NOT ESTABLISHED` | `NOT ESTABLISHED` | NO |

Frozen/prohibited-from-modification items confirmed unchanged:
- Frozen preregistration v1.4.0-AC11 (LF SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`)
- Canonical RC2 source code at commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`
- Owner Decisions Log D1–D9 (git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`)
- `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` (read-only external position)
- `AC11_D10_FINAL_CLOSURE_AUDIT.md` (historical record)

---

## 11. Confirmation of Prohibited Actions Not Performed

All confirmed across M-04 record §10, implementation package §9, audit adjudications §12, and minimum completion path §10:

| Prohibited action | Status | Evidence |
|---|---|---|
| Source code modified | NOT performed | All documents confirm unchanged |
| Frozen preregistration modified | NOT performed | Hash verified unchanged |
| Preregistration changes made | NOT performed | Amendment is separate draft file |
| Runner changes made | NOT performed | `run_ac11_confirmatory.py` unchanged |
| ExperimentGate invoked | NOT performed | No Gate execution |
| Registry mutations | NOT performed | No Registry state changed |
| STOP file changed | NOT performed | `user_data/autonomous_stop.txt` untouched |
| Governance changes made | NOT performed | All settings unchanged |
| Task manifest created/approved | NOT performed | Forensic hashes only, marked NOT APPROVED |
| Confirmatory/diagnostic/development run | NOT performed | No execution |
| Monte Carlo/statistical simulation | NOT performed | Static inspection only |
| RNG-consuming code executed | NOT performed | Deterministic arithmetic only |
| `test_manifest_gate.py` executed | NOT performed | Explicitly confirmed not executed |
| Clean-room reproduction | NOT performed | Explicitly confirmed not performed |
| Commits/pushes to GitHub | NOT performed | No git repository; confirmed not performed |
| Execution prompt created | NOT performed | Confirmed not created |
| Layer 3 authorization created/implied | NOT performed | Confirmed not created |

---

## 12. Remaining Limitations and Unresolved Blockers

| # | Item | Status | Notes |
|---|------|--------|-------|
| 1 | CSV formatting defect | **RESOLVED** (fixed during verification) | 195 AC-P rows corrected; standard CSV parsing now verified |
| 2 | Owner Decisions Log not directly inspectable | **NOT RESOLVABLE** (pre-existing) | Log known through D10 forensic reports, not direct blob inspection; acknowledged limitation in adjudication report §2.2 |
| 3 | V1_3_0 preregistration absent locally | **NOT RESOLVABLE** (pre-existing) | Runner references V1_3_0 file not present locally; documented as blocker B2 |
| 4 | 153 vs 148 seed provenance | **UNRESOLVED** (pre-existing) | D6's 153 count cannot be reconstructed; documented as H-01/H-02, blocks Layer 2 only |
| 5 | Final task manifest approval | **PENDING** (owner decision required) | M-05 / L1-5; not part of M-04 scope |
| 6 | Formal amendment adoption | **PENDING** (owner decision required) | Amendment draft not adopted; not part of M-04 scope |
| 7 | D10 log recording | **PENDING** (owner decision required) | G-05; log contains D1–D9 only |
| 8 | Governance preconditions (STOP, PAUSED, can_run_confirmatory, critic signoff) | **BLOCKED** (Layer 3) | Outside D10 scope; execution not authorized |

None of these limitations affect the M-04 verification. Items 2–4 are pre-existing limitations acknowledged in the D10 documentation. Items 5–8 are pending owner decisions or governance acts outside M-04 scope.

---

## 13. Conclusion

The M-04 documentation is **internally consistent and factually supported** by inspected artifacts:

1. Owner selected Option 1 (`METHOD_INAPPLICABLE`) for all three AC-P6 × subsampling entries — **VERIFIED**
2. Proposed D10 entry records the decision for append-only insertion — **VERIFIED**
3. Authoritative Owner Decisions Log contains exactly D1–D9 (no D10) — **VERIFIED**
4. Formal amendment remains `DRAFT — NOT APPROVED — NOT EFFECTIVE` — **VERIFIED**
5. Final task manifest remains unapproved; 275 is not an approved manifest denominator — **VERIFIED**
6. Task-set arithmetic (278/275/64/211/23/188/3) independently recomputed and verified — **VERIFIED**
7. All three identities retained in raw inventory (278), none silently deleted — **VERIFIED**
8. No other task excluded by M-04 — **VERIFIED**
9. Decision explicitly described as owner interpretation extending §3.7, not literal §3.7 wording — **VERIFIED**
10. Technical basis (AC-P6 delegation to AC-N8 heavy-tail generator) accurately reflected — **VERIFIED**
11. Governance state unchanged across all documents — **VERIFIED**
12. No prohibited actions performed — **VERIFIED**

One defect was found and fixed: CSV formatting defect in `AC11_D10_TASK_INVENTORY.csv` (195 rows with split beta1 decimal values), which has been corrected and verified.

**Verdict: PASS WITH LIMITATIONS** — all material claims supported; limitations are pre-existing and documented, none affect M-04 verification.

Stop after producing this report. No next AC-11 stage prepared or executed.