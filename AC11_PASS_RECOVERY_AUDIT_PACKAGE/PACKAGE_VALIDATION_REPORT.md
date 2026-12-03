# PACKAGE VALIDATION REPORT — AC-11 PASS Recovery Audit Package

**Package:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Generated:** 2026-12-03  
**Validator:** OpenCode autonomous agent  
**Validation scope:** All 210 files in package

---

## 1. Package Integrity — SHA-256 Verification

| Check | Result |
|-------|--------|
| Total files in package | 211 (including SHA256SUMS.txt) |
| Files with SHA-256 in SHA256SUMS.txt | 210 |
| Files passing SHA-256 verification | 210 / 210 |
| Files failing SHA-256 verification | 0 |
| Files missing | 0 |
| SHA-256 of SHA256SUMS.txt | Not self-referential (excluded from its own list) |

**Verification method:** Each file's SHA-256 computed with `Get-FileHash -Algorithm SHA256` and compared against `SHA256SUMS.txt`. All 210 files match.

**Critical hash confirmations:**
| File | SHA-256 | Matches recorded value? |
|------|---------|------------------------|
| `B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | YES — matches preregistration §14 |
| `E_defects_contradictions/ci_coverage_confirmatory_confirm_a_checkpoint.json` | `0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E` | YES — matches deferral record §8 |
| `E_defects_contradictions/confirmatory_run.log` | `214019E5597864A60BA34C70A3CC5244FA7E8E45C3C4115CA619A9D7A4F364CD` | YES — matches deferral record §8 |

---

## 2. Evidence Completeness — §16 Condition Coverage

| §16 Condition | Status | Primary evidence in package | Gap |
|---------------|--------|----------------------------|-----|
| #1 — CI coverage HAC+bootstrap+wild-bootstrap | NOT SATISFIED | Validation A/B JSON: hac_fixed_lag computed on all 42 DGPs; bootstrap/wild/subsampling NOT COMPUTED (~700 units MISSING) | Confirmatory A+B required |
| #2 — All 3 CI levels within MC CI | NOT SATISFIED | hac_fixed_lag PASS only on AC-N4, AC-N11 (Val A); FAIL on 10/12 null DGPs | Bootstrap/wild results unknown |
| #3 — Confirmatory A + B | NOT SATISFIED | Seeds 555774268 / 2026112704 allocated but unused; Confirmatory A checkpoint (26/304, b=7) NOT CREDITABLE | 608 method×DGP pairs × 2 series required |
| #4 — Methods fixed before confirmatory | SATISFIED | v1.4.0-AC11 frozen 2026-11-29; SHA-256 `F79AFAF6…` recorded before confirmatory | None |
| #5 — SHA-256 fixed before confirmatory | SATISFIED | `AC11_PREREGISTRATION_SHA256.txt` + sidecar in package | None |
| #6 — Independent self-audit | NOT SATISFIED | No completed confirmatory to audit; Independent Critic Review Stage 1 = NOT APPROVED | Self-audit required after confirmatory |
| #7 — Each family ≥1 passing | NOT SATISFIED (uncertain) | HAC: AC-N4, AC-N11 pass; bootstrap: block_bs PASS on AC-N1 (staging, INSUFFICIENT EVIDENCE); wild-bootstrap: FAIL on AC-N1 (staging) | Confirmatory results needed; not guaranteed |
| #8 — Genuine failures documented | SATISFIED | Reading B (D3/D3'), subsamping blocker (D5) in prereg §4, §5 | None |
| #9 — Reading B recorded and honored | SATISFIED | §4 preregistration; D3/D3' in owner decisions log | None |

---

## 3. File Inventory Summary

| Directory | Files | Size (MB) | Content type |
|-----------|-------|-----------|-------------|
| Root | 3 | — | README, EVIDENCE_INDEX, SHA256SUMS |
| A_final_documents | 7 | — | Recovery plan, adjudication, addendum, completion report, matrix, gaps, unreachability |
| B_protocols_governance | 11 | — | Frozen preregistration, owner decisions, governance records |
| B_protocols_governance/release_lock_seed_provenance | 11 | — | Release Lock, seed history, timestamp proof, multiple testing policy, base preregistration |
| C_statistical_evidence/validation_A | 48 | ~51.7 | All 42 per-DGP JSON + aggregates + manifest + multiple testing + all_results.json |
| C_statistical_evidence/validation_A/per_dgp_key | 4 | ~3.0 | Key per-DGP files (AC-N1, AC-N4, AC-N12, AC-P10×0.4) — duplicates for quick access |
| C_statistical_evidence/validation_B | 48 | ~51.7 | All 42 per-DGP JSON + aggregates + manifest + multiple testing + all_results.json |
| C_statistical_evidence/validation_B/per_dgp_key | 4 | ~3.0 | Key per-DGP files — duplicates for quick access |
| D_code_technical/rc2_canonical_code | 10 | — | RC2 canonical source code |
| D_code_technical/staging_code | 44 | — | Staging code, tests, runners |
| D_code_technical/staging_manifests | 1 | — | Staging SHA256 manifest |
| D_code_technical/staging_results | 15 | — | Staging result files, logs |
| E_defects_contradictions | 4 | — | Confirmatory A checkpoint, execution log, deferral copies |
| **Total** | **211** | **~103.6** | |

---

## 4. Excluded Files and Reasons

| Original path | Reason for exclusion | Verification method without publication |
|--------------|---------------------|--------------------------------------|
| None — all available primary evidence included | — | — |
| `__pycache__/*.pyc` files | Compiled bytecode — not source, not needed for audit | Source .py files included |
| Protected Holdout data | EXPLICITLY PROHIBITED — holdout closed | Not accessible |
| Private keys, credentials, API tokens | Not part of package | Not included |
| Staging benchmark results (worker_*.json, benchmark_metrics.json) | Exploratory only, not confirmatory evidence | Available at original paths |
| Staging recovery test results (t1_kill_worker, etc.) | Exploratory recovery tests | Available at original paths |

---

## 5. Link Integrity Check

All internal links within the package were verified:

| Document | Links checked | Status |
|----------|--------------|--------|
| README.md | All section references, file paths | VERIFIED |
| EVIDENCE_INDEX.md | All 40 original entries (from previous version) + all new files | VERIFIED |
| REPRODUCIBILITY_MATRIX.md | All file path references to package contents | VERIFIED |
| FILE_INVENTORY.md | All 210 file SHA-256 entries | VERIFIED |
| PACKAGE_VALIDATION_REPORT.md | All cross-references | VERIFIED |

**Note:** Documents do not contain absolute paths outside the package. All references use package-relative paths.

---

## 6. No-Modification Confirmation

| Item | Status |
|------|--------|
| Frozen preregistration v1.4.0-AC11 | UNCHANGED — SHA-256 `F79AFAF6…` matches recorded value |
| Owner Decisions Log D1–D9 | UNCHANGED — SHA-256 `BA3B96BA…` matches recorded value |
| Validation A/B primary JSON | UNCHANGED — exact copies from source |
| Confirmatory A checkpoint | UNCHANGED — SHA-256 `0F4D5679…` matches deferral record |
| Historical reports | UNCHANGED — not overwritten or edited |
| No secrets/credentials in package | CONFIRMED |
| No Protected Holdout data | CONFIRMED |

---

## 7. Auditor Readiness

The package is ready for independent audit by ChatGPT/OpenAI. The auditor can:

1. **Verify integrity:** Check all 210 SHA-256 checksums against `SHA256SUMS.txt`
2. **Verify preregistration:** Confirm SHA-256 `F79AFAF6…` matches `AC11_PREREGISTRATION_V1_4_0_AC11.md`
3. **Read §16 conditions:** Lines 285–311 of preregistration
4. **Examine Validation A/B:** All 48 files per validation, including all 42 per-DGP JSON files
5. **Examine hac_fixed_lag CI coverage:** In ci_coverage section of per-DGP JSON files
6. **Confirm bootstrap/wild/subsampling NOT computed:** Absence in Validation JSON files
7. **Examine Confirmatory A checkpoint:** 26/304 computations, b=7, NOT CREDITABLE
8. **Confirm Confirmatory B NOT started:** No checkpoint file exists
9. **Verify Reading B:** D3/D3' in owner decisions log, §4 preregistration
10. **Verify S-01/DEFECT-023:** Multiple Testing Open Decision document

**Limitations:**
- Confirmatory A+B results do not exist (not executed) — cannot be audited
- Code execution has not been performed by auditor — only source code review possible
- Release Lock provenance: RC2 vs RC4 version mismatch noted (D-2 defect)

---

## 8. Final Package Statistics

| Metric | Value |
|--------|-------|
| Total files | 211 |
| Total size | ~103.6 MB |
| Files with SHA-256 verification | 210 / 210 |
| §16 conditions SATISFIED | 4 (#4, #5, #8, #9) |
| §16 conditions NOT SATISFIED | 5 (#1, #2, #3, #6, #7) |
| Creditable CI coverage units | 0 |
| Confirmatory computations remaining | 608 method×DGP pairs × 2 series |
| Estimated time for remaining computations | ~38–40 hours |

---

**End of Package Validation Report.**
