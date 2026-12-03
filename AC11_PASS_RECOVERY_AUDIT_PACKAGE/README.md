# AC-11 PASS Recovery — Evidence Package for Independent Audit

**Package:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Date:** 2026-12-03  
**Auditor:** Independent reviewer (ChatGPT/OpenAI or equivalent)  
**Purpose:** Independent verification of the AC-11 PASS Recovery Analysis and proposed recovery plan

---

## 1. PURPOSE OF THIS PACKAGE

This package contains primary evidence, governance records, and supporting artifacts enabling an independent auditor to verify:

1. The correctness of the OpenCode AC-11 PASS Recovery Analysis (`AC11_PASS_RECOVERY_PLAN.md`)
2. The trustworthiness of its conclusions
3. The achievability of the original AC-11 PASS under preregistration v1.4.0-AC11
4. The completeness of the evidence
5. The correctness of the proposed recovery plan
6. Compliance with the original preregistration v1.4.0-AC11
7. The absence of errors in seed lineage, statistical criteria, and governance

**The auditor must verify primary evidence, not rely on OpenCode's summary.**

---

## 2. PACKAGE STRUCTURE (211 files, ~103.6 MB)

| Directory | Files | Size (MB) | Contents |
|-----------|-------|-----------|----------|
| Root | 3 | — | README.md, EVIDENCE_INDEX.md, SHA256SUMS.txt |
| `A_final_documents/` | 7 | — | Final analysis reports |
| `B_protocols_governance/` | 11 | — | Frozen preregistration, owner decisions, governance records |
| `B_protocols_governance/release_lock_seed_provenance/` | 11 | — | Release Lock, seed history, timestamp proof, multiple testing policy |
| `C_statistical_evidence/validation_A/` | 48 | ~51.7 | **All 42 per-DGP JSON + aggregates + manifest + multiple testing + all_results.json** |
| `C_statistical_evidence/validation_A/per_dgp_key/` | 4 | ~3.0 | Key per-DGP files (AC-N1, AC-N4, AC-N12, AC-P10×0.4) |
| `C_statistical_evidence/validation_B/` | 48 | ~51.7 | **All 42 per-DGP JSON + aggregates + manifest + multiple testing + all_results.json** |
| `C_statistical_evidence/validation_B/per_dgp_key/` | 4 | ~3.0 | Key per-DGP files |
| `D_code_technical/rc2_canonical_code/` | 10 | — | RC2 canonical source code |
| `D_code_technical/staging_code/` | 44 | — | Staging code, tests, runners |
| `D_code_technical/staging_manifests/` | 1 | — | Staging SHA256 manifest |
| `D_code_technical/staging_results/` | 15 | — | Staging result files, logs |
| `E_defects_contradictions/` | 4 | — | Confirmatory A checkpoint (NOT CREDITABLE), execution log |

**Key files:**
- `EVIDENCE_INDEX.md` — full evidence table with SHA-256, types, related §16 conditions
- `SHA256SUMS.txt` — SHA-256 checksums for all 210 files
- `AC11_PASS_RECOVERY_PLAN.md` — the recovery plan to be audited
- `B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` — the frozen preregistration (normative basis)
- `FILE_INVENTORY.md` — complete file-by-file inventory with SHA-256
- `REPRODUCIBILITY_MATRIX.md` — reproducibility matrix for all results
- `PACKAGE_VALIDATION_REPORT.md` — package validation report

---

## 3. HOW TO VERIFY INTEGRITY

### 3.1 Verify SHA-256 checksums

On Windows PowerShell:
```powershell
Get-FileHash -Path "D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\SHA256SUMS.txt" -Algorithm SHA256
# Then verify each file:
Get-FileHash -Path "D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\<file>" -Algorithm SHA256
# Compare with SHA256SUMS.txt
```

On Linux/macOS:
```bash
sha256sum -c SHA256SUMS.txt
```

**Critical check:** The preregistration v1.4.0-AC11 must have SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`. This confirms the frozen document is unmodified.

### 3.2 Verify each file matches its original

All files are exact copies (no modification) of originals at `D:\ft_userdata\`. The `Original path` column in `EVIDENCE_INDEX.md` shows where each file came from. The SHA-256 in both `EVIDENCE_INDEX.md` and `SHA256SUMS.txt` must match.

---

## 4. THE NINE §16 CONDITIONS — WHAT TO VERIFY

The preregistration v1.4.0-AC11 §16 (lines 285–311) defines 9 conditions for AC-11 COMPLETED:

| № | Condition | Status | Primary evidence in package |
|---|-----------|--------|----------------------------|
| 1 | CI coverage HAC+bootstrap+wild-bootstrap on all size-valid DGPs | NOT SATISFIED | Validation A/B JSON show hac_fixed_lag computed; bootstrap/wild/subsampling NEVER computed (~700 units MISSING) |
| 2 | All three CI levels within MC CI for each passing pair | NOT SATISFIED | hac_fixed_lag passes only on AC-N4, AC-N11 (Val A); FAIL on 10/12 null DGPs |
| 3 | Confirmatory A + B computed (two independent series) | NOT SATISFIED | NOT STARTED; seeds 555774268 / 2026112704 allocated but unused |
| 4 | Methods fixed BEFORE confirmatory | SATISFIED | v1.4.0-AC11 frozen 2026-11-29 (SHA-256 recorded) |
| 5 | SHA-256 fixed BEFORE confirmatory | SATISFIED | SHA-256 `F79AFAF6…` recorded before confirmatory |
| 6 | Independent self-audit confirms correctness | NOT SATISFIED | No completed confirmatory to audit |
| 7 | HAC, bootstrap, wild-bootstrap each ≥1 passing | NOT SATISFIED (uncertain) | HAC: AC-N4, AC-N11 pass; bootstrap/wild: UNKNOWN — confirmatory required |
| 8 | Genuine failures documented as blockers | SATISFIED | Reading B (D3), subsamping blocker (D5) in prereg §4, §5 |
| 9 | Reading B recorded and honored | SATISFIED | §4 preregistration; D3/D3' in owner decisions |

**Key finding:** 4 of 9 conditions are SATISFIED (#4, #5, #8, #9). 5 are NOT SATISFIED (#1, #2, #3, #6, #7), all requiring confirmatory execution or governance actions.

---

## 5. KEY PRIMARY EVIDENCE FILES

### 5.1 Preregistration (normative basis)
- `B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` — FROZEN, SHA-256 `F79AFAF6…`
- `B_protocols_governance/AC11_PREREGISTRATION_SHA256.txt` — SHA-256 fixation record

### 5.2 Owner decisions (governance)
- `B_protocols_governance/AC11_OWNER_DECISIONS_LOG.md` — D1–D9 (2026-11-29)
- `B_protocols_governance/AC11_OWNER_DECISION_MEMO_D3_PRIME.md` — D3' Reading B confirmed unchanged
- `B_protocols_governance/AC11_OWNER_DECISION_REQUEST.md` — D1–D13 open decisions
- `B_protocols_governance/AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` — S-01/DEFECT-023 analysis
- `B_protocols_governance/FINAL_OWNER_DECISIONS_AND_AUTHORIZATIONS.md` — M/G decision table
- `B_protocols_governance/AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` — E.1–E.11 trust root decisions
- `B_protocols_governance/AC11_DEFERRAL_RECORD_20261127.md` — deferral record; Series A 26/304, Series B NOT STARTED

### 5.3 Validation A/B primary JSON (statistical evidence — ALL 48 files per validation)

**Validation A:** `C_statistical_evidence/validation_A/`
- All 42 per-DGP JSON files (12 null AC-N1…N12 + 30 positive AC-P1…P10 × {0.10, 0.20, 0.40})
- `aggregate_negative.json`, `aggregate_positive.json`
- `multiple_testing_negative.json`, `multiple_testing_positive.json`
- `manifest.json`, `all_results.json`

**Validation B:** `C_statistical_evidence/validation_B/`
- Same structure as Validation A

**Key per-DGP files (in per_dgp_key/ subdirectories):**
- `dgp_AC-N12.json` — CI coverage 0.8735/0.9297/0.9784 (Val A), 0.8691/0.9268/0.9799 (Val B) — all FAIL
- `dgp_AC-P10_beta1_0.4.json` — CI coverage 0.8711/0.9272/0.9826 (Val A), 0.8713/0.931/0.9817 (Val B) — all FAIL
- `dgp_AC-N4.json` — hac_fixed_lag 0.8947/0.9462/0.9885 (Val A) — PASS all 3 levels
- `dgp_AC-N1.json` — hac_fixed_lag 0.8899/0.9424/0.9876 (Val A) — FAIL

### 5.4 Defects and contradictions
- `E_defects_contradictions/ci_coverage_confirmatory_confirm_a_checkpoint.json` — 26/304 computations, seed 2026112703, b=7 code, NOT CREDITABLE
- `E_defects_contradictions/confirmatory_run.log` — last entry FAIL
- `E_defects_contradictions/*.deferral_copy*` — identical copies from deferral evidence

---

## 6. EXPLICIT GAPS (EVIDENCE NOT IN PACKAGE)

The following items are explicitly noted as gaps — they are NOT masked by substitute summaries:

| Gap | Description | Where to find original |
|-----|-------------|----------------------|
| None | All available primary evidence (48 files per validation) is included in the package | — |
| `__pycache__/*.pyc` | Compiled bytecode — not source, not needed for audit | Source .py files included in D_code_technical/ |
| Protected Holdout data | EXPLICITLY PROHIBITED — holdout closed | Not accessible |
| Private keys, credentials, API tokens | Not part of package | Not included |

---

## 7. READING B (D3/D3') — CRITICAL GOVERNANCE CONTEXT

Reading B was adopted by the owner (D3, 2026-11-29; D3' confirmed unchanged):

- **AC-N12 and AC-P10 are documented statistical blockers.** All methods classified SIZE_INVALID or METHOD_INAPPLICABLE.
- **No CI coverage is computed for AC-N12/AC-P10.**
- **AC-11 can complete with the blocker documented, not forced to PASS.**
- **Reading B does NOT cover subsampling** (that's D5) and does NOT cover detection/Type I error (that's D-5).
- Reading B is **not** a refusal of the PASS goal — it defines the boundary of what is achievable at n=300.

The auditor must verify that Reading B is consistently applied: AC-N12 and AC-P10 are excluded from coverage requirements in conditions #1, #2, #7.

---

## 8. S-01 / DEFECT-023 — FALSE ACCEPTANCE ISSUE

The fixed MC CI band is a failure-to-reject rule, not an equivalence test. False acceptance probability ≈ 61% for a single cell at 90% level when true coverage p = 0.895 (5 percentage points below nominal).

Three options (none selected yet):
- **Option A:** Descriptive-only (no claim-bearing PASS)
- **Option B:** TOST + FWER control (requires pre-registered δ)
- **Option C:** Simultaneous confidence bands (requires δ)

**δ is not selected in any existing document.** The auditor must verify that the recovery plan does not silently assume a δ value or claim-bearing interpretation without owner decision.

---

## 9. SEED LINEAGE — WHAT TO VERIFY

| Seed | Role | Status |
|------|------|--------|
| 555774268 | Confirmatory Series A | NEW, fresh, unused — allocated via `secrets` (OS crypto) |
| 2026112704 | Confirmatory Series B | RESERVED, UNUSED |
| 2026112703 | Prior Series A | CONSUMED (26/304 under v1.1.1-AC11, b=7) — NOT CREDITABLE |
| 2026112502 | Validation A | COMPLETED (Type I/power/multiple testing only) |
| 2026112503 | Validation B | COMPLETED (Type I/power/multiple testing only) |

**Critical:** Seed 2026112703 must NOT be used as Confirmatory A. Confirmatory A = 555774268 only. The 26 checkpoint computations under 2026112703 are NOT creditable (b=7≠b=6, seed consumed, code v1.1.1-AC11).

---

## 10. GOVERNANCE PRECONDITIONS FOR CONFIRMATORY

All must hold before Confirmatory A/B execution (§20 preregistration):

1. Research Status lifted from PAUSED — currently PAUSED
2. `autonomous_stop.txt` addressed — currently STOP
3. `can_run_confirmatory = ALLOW` — currently NOT ALLOW
4. Independent critic signoff = APPROVED — currently PENDING
5. Preregistration SHA-256 recorded — DONE (`F79AFAF6…`)
6. Canonical code RC2 designated — DONE
7. Seed allocation resolved — DONE (555774268 / 2026112704)

**None of these can be changed by the autonomous agent.** All require owner action.

---

## 11. COMPUTATIONAL COST OF REMAINING WORK

| Component | Method×DGP pairs | Time |
|-----------|-----------------|------|
| Confirmatory A (seed 555774268, b=6) | 304 | ~18–19 hours |
| Confirmatory B (seed 2026112704, b=6) | 304 | ~20 hours |
| **Total** | **608** | **~38–40 hours** |

Wall-clock: ~2 calendar days sequentially (single core). Based on actual checkpoint performance (~5 min per bootstrap/wild computation).

---

## 12. GO / NO-GO ASSESSMENT

**CONDITIONAL GO** — PASS is achievable in principle, but with significant scientific uncertainties:

1. Condition #7 (each family ≥1 passing) is NOT guaranteed by existing data
2. S-01/DEFECT-023 (false acceptance) is unresolved — δ not selected
3. Exact claim-bearing family F is not established (43–61 cells/series NOT SPECIFIED)

If any of HAC, bootstrap, or wild-bootstrap families has zero passing method×DGP combinations after confirmatory, PASS is unachievable without protocol change.

---

## 13. AUDITOR CHECKLIST

Before signing off, the independent auditor should:

- [ ] Verify all 210 SHA-256 checksums match `SHA256SUMS.txt`
- [ ] Verify preregistration v1.4.0-AC11 SHA-256 = `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`
- [ ] Read §16 conditions in preregistration (lines 285–311)
- [ ] Read Validation A/B JSON for AC-N12 and AC-P10 (confirm inapplicable + FAIL coverage)
- [ ] Read Validation A JSON for AC-N4 (confirm PASS all 3 levels for hac_fixed_lag)
- [ ] Confirm bootstrap/wild/subsampling CI coverage is NOT in any Validation JSON
- [ ] Confirm Confirmatory A checkpoint hash = `0F4D5679…` (26/304, b=7, NOT CREDITABLE)
- [ ] Confirm seeds 555774268 and 2026112704 are allocated but unused
- [ ] Verify Reading B (D3/D3') is consistently applied to AC-N12/AC-P10
- [ ] Verify S-01/DEFECT-023 open items (δ not selected)
- [ ] Confirm no Protected Holdout data, secrets, or credentials in package
- [ ] Confirm all governance preconditions are unmet (PAUSED, STOP, NOT ALLOW, PENDING critic)

---

## 14. IMPORTANT NOTICE

**Publication of this package does NOT approve the recovery plan and does NOT authorize Confirmatory execution.** Confirmatory A/B requires separate owner approval, independent critic signoff, and all governance preconditions.

**Do NOT run Confirmatory A/B, do NOT spend seeds 555774268 or 2026112704, do NOT open Protected Holdout.**

---

*End of README. Independent audit ready.*
