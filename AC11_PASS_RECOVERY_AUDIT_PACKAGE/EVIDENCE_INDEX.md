# AC-11 PASS Recovery — Evidence Index

**Package:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Generated:** 2026-12-03  
**Total files:** 211 (210 with SHA-256 + SHA256SUMS.txt)  
**Total size:** ~103.6 MB  
**Integrity file:** `SHA256SUMS.txt` (210 verified entries, PASS: 210/210)

---

## Evidence Type Legend

| Type | Meaning |
|------|---------|
| **PRIMARY** | Original primary artifact (raw execution result, preregistration, decision log) — directly verifiable against source |
| **SECONDARY** | Summary/analysis document derived from primary artifacts |
| **GOVERNANCE** | Owner decision, preregistration, deferral record, SHA-256 fixation, governance record |
| **SUPPORTING** | Supporting artifact (checkpoint, execution log, manifest, source code) |

## §16 Condition Reference

| № | Condition | Status |
|---|-----------|--------|
| 1 | CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs | NOT SATISFIED |
| 2 | All three CI levels within MC CI of nominal for each passing method×DGP | NOT SATISFIED |
| 3 | Both Confirmatory A (555774268) and Confirmatory B (2026112704) computed | NOT SATISFIED |
| 4 | Methods and parameters fixed BEFORE confirmatory calculation | SATISFIED |
| 5 | SHA-256 of preregistration fixed BEFORE confirmatory calculations | SATISFIED |
| 6 | Independent self-audit confirms implementation correctness | NOT SATISFIED |
| 7 | HAC, bootstrap, wild-bootstrap families each ≥1 passing method×DGP | NOT SATISFIED (uncertain) |
| 8 | Genuine failures (subsamping, AC-N12/AC-P10) documented as blockers | SATISFIED |
| 9 | Reading B selection for AC-N12/AC-P10 recorded and honored | SATISFIED |

---

## Evidence Table (210 files)

### A_final_documents (7 files)

| ID | Package path | SHA-256 | Evidence type | Related §16 condition | Notes |
|----|-------------|---------|---------------|----------------------|-------|
| A1 | `A_final_documents/AC11_COMPUTATION_MATRIX.md` | 716A7E13F9AF587B52F4C1BD9E044924BFCE2C304F53D7AE64F8B4EB52B474E4 | SECONDARY | #1, #2, #7 | Unified CI coverage computation matrix; §3.2 values unresolved provenance |
| A2 | `A_final_documents/AC11_CONFIRMATORY_UNREACHABILITY_ANALYSIS.md` | 1F9F0F156049A4F17C2170B6A3AD8BB64398BCC6FFAC726F0E8ACB6FEE0E47CC | SECONDARY | #3 | Confirmatory unreachable via live entrypoint |
| A3 | `A_final_documents/AC11_DGP_COVERAGE_GAPS.md` | 8144ABB8BECE39878F35A91BB32B50F235DC5DBB1A3C40CAC8DC811435DA3560 | SECONDARY | #1, #2, #7 | DGP coverage gaps; 97 of 102 null method×DGP combos not tested |
| A4 | `A_final_documents/AC11_FINAL_AUDIT_CONSISTENCY_ADDENDUM.md` | 32EDF4EE021AD9B3A23DBF8B84814A40FC3F35EC05EFD1444CE5EF2242472145 | SECONDARY | #1–#9 | Audit consistency addendum; §5.3 literal contradiction |
| A5 | `A_final_documents/AC11_FINAL_COMPLETION_REPORT.md` | AF15E271C997D171CCC7F5C9958F54D5071C624EEB42C15793AF6F7160DBBA39 | SECONDARY | #1–#3, #6, #7 | Final completion report; 0 creditable CI coverage units |
| A6 | `A_final_documents/AC11_FINAL_CONTRADICTION_ADJUDICATION_REPORT.md` | C9AD9AA9EFFCA9E8BD1C7721D149A32276D19E415AD5E169A5791893DB0B96A5 | SECONDARY | #4, #5, #8, #9 | Adjudication report confirming 4 conditions SATISFIED |
| A7 | `A_final_documents/AC11_PASS_RECOVERY_PLAN.md` | A85541635702D59078B5A974E09DD1D6DD37A663FCE8577F2D5E9864362FDCB8 | SECONDARY | All (#1–#9) | Recovery plan; evidence matrix; blockers; Reading B; owner decisions |

### B_protocols_governance (11 files)

| ID | Package path | SHA-256 | Evidence type | Related §16 condition | Notes |
|----|-------------|---------|---------------|----------------------|-------|
| B1 | `B_protocols_governance/AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` | ED0BD5B1FAD6FE948C010EE5E0872C5A64ECF033842C3FEA39BB85AFD3028471 | GOVERNANCE | #1–#7 | Consolidated dossier; S-01/DEFECT-023 false acceptance analysis |
| B2 | `B_protocols_governance/AC11_DEFERRAL_RECORD_20261127.md` | B9CEFC17930017C6E6CDF5B3A9C2BE03A5F899AFFC7F3D82BE63082CA817338D | GOVERNANCE | #3 | Deferral record; Series A 26/304, Series B NOT STARTED |
| B3 | `B_protocols_governance/AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | DB504F18D04150D01870BBCA0B54958E822056D49D7699F1FAF4EA94A0ADC03A | GOVERNANCE | #6 | Critic review Stage 1 — NOT APPROVED |
| B4 | `B_protocols_governance/AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | A1F8385AF2C8DFA9B8CC91A3E9716FBECDF3B10EFFF5C839C21D49B0FB15A54A | GOVERNANCE | #2, #7 | False acceptance ~61% per cell; options A/B/C |
| B5 | `B_protocols_governance/AC11_OWNER_DECISION_MEMO_D3_PRIME.md` | 2453965797064611A81B2414485AE40990E2A30C8A24E39D9A2A1E500A3588A8 | GOVERNANCE | #3, #8, #9 | D3' Reading B confirmed unchanged |
| B6 | `B_protocols_governance/AC11_OWNER_DECISION_REQUEST.md` | 772F86FBF5F889A2818A7B2179E04233C2907AA39DAEB09E1437A0A328946038 | GOVERNANCE | #1–#7 | Owner Decision Request; D1–D13 open decisions |
| B7 | `B_protocols_governance/AC11_OWNER_DECISIONS_LOG.md` | BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595 | GOVERNANCE | #3, #8, #9 | Owner Decisions Log D1–D9 (2026-11-29) |
| B8 | `B_protocols_governance/AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` | 251C8186F7947CABA02A4ED4C1D3FEC9B9F0A4B0DFC09511E6AF035FFFB0467B | GOVERNANCE | #6 | E.1–E.11 trust root decisions; S-01 E.6a–E.6d |
| B9 | `B_protocols_governance/AC11_PREREGISTRATION_SHA256.txt` | 34EB3E4C6C43EF0BED1053875AF7BE9EE5DAD0C53A5F6E7E183E22E195F7F419 | GOVERNANCE | #5 | SHA-256 fixation sidecar |
| B10 | `B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` | F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E | GOVERNANCE | #1–#9 | **FROZEN preregistration v1.4.0-AC11** — normative basis |
| B11 | `B_protocols_governance/FINAL_OWNER_DECISIONS_AND_AUTHORIZATIONS.md` | 7CEDB12905D24F90ECC4C0C5A763B29698F09F4DC2E33D8B9E7B93C40320ED1C | GOVERNANCE | #3, #6 | Final owner decisions; M-1…M-5, G-1…G-5 |

### B_protocols_governance/release_lock_seed_provenance (11 files)

| ID | Package path | SHA-256 | Evidence type | Related §16 condition | Notes |
|----|-------------|---------|---------------|----------------------|-------|
| B12 | `B_protocols_governance/release_lock_seed_provenance/AC11_MULTIPLE_TESTING_POLICY.md` | — | GOVERNANCE | #2, #7 | Multiple testing policy (v1.4.0-AC11 §10) |
| B13 | `B_protocols_governance/release_lock_seed_provenance/AC11_PREREGISTRATION_SHA256.txt` | — | GOVERNANCE | #5 | Duplicate SHA-256 sidecar |
| B14 | `B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK.json` | — | GOVERNANCE | #3, #6 | Release Lock (from AC11_REVIEW_HANDOFF) |
| B15 | `B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK_RC3.json` | — | GOVERNANCE | #3, #6 | RC3 Release Lock (for comparison) |
| B16 | `B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK_RC4.json` | — | GOVERNANCE | #3, #6 | RC4 Release Lock (for comparison) |
| B17 | `B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_NOTES_RC2.md` | — | GOVERNANCE | #3, #6 | RC2 Release Notes |
| B18 | `B_protocols_governance/release_lock_seed_provenance/AC11_SEED_HISTORY.md` | — | GOVERNANCE | #3 | Seed lineage and allocation |
| B19 | `B_protocols_governance/release_lock_seed_provenance/AC11_TIMESTAMP_PROOF.md` | — | GOVERNANCE | #5 | Timestamp proof of preregistration fixation |
| B20 | `B_protocols_governance/release_lock_seed_provenance/AC_PREREGISTRATION_FINAL.md` | — | GOVERNANCE | #1–#9 | Base preregistration v1.1.0-FIXED |
| B21 | `B_protocols_governance/release_lock_seed_provenance/DIFF_RC2_TO_RC3.txt` | — | GOVERNANCE | #3 | Diff RC2→RC3 |
| B22 | `B_protocols_governance/release_lock_seed_provenance/test_release_lock.py` | — | SUPPORTING | #3 | Release lock test |

### C_statistical_evidence/validation_A (48 files)

| ID | Package path | SHA-256 | Evidence type | Related §16 condition | Notes |
|----|-------------|---------|---------------|----------------------|-------|
| C1 | `C_statistical_evidence/validation_A/aggregate_negative.json` | CDD37C46AFD44AC87F6B5282BD82C5D41889B8CDB7F52C12BBBD101FCC3B7D57 | PRIMARY | #1, #7 | Validation A aggregate negative (Type I error summary) |
| C2 | `C_statistical_evidence/validation_A/aggregate_positive.json` | FE34826694D94CD2FFFCA944DBF77F810F5226DF2980392E6A9ACB9B1015F4D5 | PRIMARY | #1, #7 | Validation A aggregate positive (power summary) |
| C3 | `C_statistical_evidence/validation_A/all_results.json` | — | PRIMARY | #1 | Validation A all results (~29.6 MB) |
| C4 | `C_statistical_evidence/validation_A/manifest.json` | E21DB698AEAFD74AE9EA6954454147D26E061A25CFA2A37B12C7C4BF989EB4A4 | PRIMARY | #1–#3 | Validation A file manifest |
| C5 | `C_statistical_evidence/validation_A/multiple_testing_negative.json` | F6DA1F701C3FF4F7D25CE62012861B230875D8090C8B32519C983A397AB3AF78 | PRIMARY | #1 | Validation A multiple testing (negative) |
| C6 | `C_statistical_evidence/validation_A/multiple_testing_positive.json` | C1ACF3FD10E9C9C69DD35CFCD11934D148E72397592EF5E1246B7C82F999DA87 | PRIMARY | #1 | Validation A multiple testing (positive) |
| C7–C48 | `C_statistical_evidence/validation_A/dgp_AC-*.json` | See SHA256SUMS.txt | PRIMARY | #1, #2, #7, #8 | 42 per-DGP JSON files (12 null + 30 positive) |

**Key per-DGP files (also in per_dgp_key/):**
| ID | Package path | SHA-256 | Key DGP |
|----|-------------|---------|---------|
| C7a | `C_statistical_evidence/validation_A/per_dgp_key/dgp_AC-N1.json` | 46B085DE455785BEF2BF7BAB4FDFDF16D7397A3737A1B6B14D2E84EBFBD5E1D3 | AC-N1 (IID) |
| C8a | `C_statistical_evidence/validation_A/per_dgp_key/dgp_AC-N4.json` | D9DF7B706D1FEB55736D951050683DDA3F36CAAC29F65E52CD0098EF56F61B43 | AC-N4 (hetero time — PASS) |
| C9a | `C_statistical_evidence/validation_A/per_dgp_key/dgp_AC-N12.json` | B4263D79D57DE0B65036A6F1342E4DFEA14F49F4DED0B68FC440F7183B258F17 | AC-N12 (Reading B blocker) |
| C10a | `C_statistical_evidence/validation_A/per_dgp_key/dgp_AC-P10_beta1_0.4.json` | C129F287FF909D038F8859A8E15D03C623FDCFE3ADC5954D0A28472E40AED481 | AC-P10 β₁=0.4 (Reading B blocker) |

### C_statistical_evidence/validation_B (48 files)

| ID | Package path | SHA-256 | Evidence type | Related §16 condition | Notes |
|----|-------------|---------|---------------|----------------------|-------|
| C11 | `C_statistical_evidence/validation_B/aggregate_negative.json` | 7D314AACB0B7446DDA70848BEBC17A3D723F29902A882C12CFD583D97174D0B9 | PRIMARY | #1, #7 | Validation B aggregate negative |
| C12 | `C_statistical_evidence/validation_B/aggregate_positive.json` | F6DF9FD6B2753A13BB06A2D263264005D79F11D3FED39B9E328E3B6C334D0A55 | PRIMARY | #1, #7 | Validation B aggregate positive |
| C13 | `C_statistical_evidence/validation_B/all_results.json` | — | PRIMARY | #1 | Validation B all results (~29.6 MB) |
| C14 | `C_statistical_evidence/validation_B/manifest.json` | 3B173F1F7D3109AE5AAC02BEA649BF1605CF84E91A8DD773DE247ABD46CAD1DB | PRIMARY | #1–#3 | Validation B file manifest |
| C15 | `C_statistical_evidence/validation_B/multiple_testing_negative.json` | BF08F8C660329020A7A111632C15E6F41C527B34E83335325E9F6036748410B1 | PRIMARY | #1 | Validation B multiple testing (negative) |
| C16 | `C_statistical_evidence/validation_B/multiple_testing_positive.json` | 64C0B1C22EAD13FFADB0E26A03C37CA6F0ED64239BCB98F3A993FB692114B975 | PRIMARY | #1 | Validation B multiple testing (positive) |
| C17–C58 | `C_statistical_evidence/validation_B/dgp_AC-*.json` | See SHA256SUMS.txt | PRIMARY | #1, #2, #7, #8 | 42 per-DGP JSON files |

**Key per-DGP files (also in per_dgp_key/):**
| ID | Package path | SHA-256 | Key DGP |
|----|-------------|---------|---------|
| C17a | `C_statistical_evidence/validation_B/per_dgp_key/dgp_AC-N1.json` | CB1A665302F0E5E67F4688FA5D407B9D07EC1C04F596FA67D92CCFCC64BD00A8 | AC-N1 (IID) |
| C18a | `C_statistical_evidence/validation_B/per_dgp_key/dgp_AC-N4.json` | D3C2A2960D8CFFAE13735780619AA0933F87240144FD000C553EBA894B541A53 | AC-N4 (hetero time — PASS) |
| C19a | `C_statistical_evidence/validation_B/per_dgp_key/dgp_AC-N12.json` | 76B11E4DCA289307B86CEB26326895997A24B7E85E07E61B16163EBEEA9B1E4D | AC-N12 (Reading B blocker) |
| C20a | `C_statistical_evidence/validation_B/per_dgp_key/dgp_AC-P10_beta1_0.4.json` | 324BA3CDC532B048DF63E31876DAF8F8A7B88CA588348680C858A9A270A96085 | AC-P10 β₁=0.4 (Reading B blocker) |

### D_code_technical/rc2_canonical_code (10 files)

| ID | Package path | SHA-256 | Evidence type | Related §16 condition | Notes |
|----|-------------|---------|---------------|----------------------|-------|
| D1 | `D_code_technical/rc2_canonical_code/ac11_runner_common.py` | — | SUPPORTING | #6 | RC2 canonical runner common |
| D2 | `D_code_technical/rc2_canonical_code/dev_tasks.py` | — | SUPPORTING | #6 | RC2 dev tasks |
| D3 | `D_code_technical/rc2_canonical_code/dgp_ac.py` | — | SUPPORTING | #1, #2 | RC2 DGP implementation |
| D4 | `D_code_technical/rc2_canonical_code/make_manifest.py` | — | SUPPORTING | #3 | RC2 manifest generator |
| D5 | `D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` | — | SUPPORTING | #3 | RC2 confirmatory runner (serial) |
| D6 | `D_code_technical/rc2_canonical_code/run_ac11_confirmatory_parallel.py` | — | SUPPORTING | #3 | RC2 confirmatory runner (parallel) |
| D7 | `D_code_technical/rc2_canonical_code/run_main_wrapper.py` | — | SUPPORTING | #3 | RC2 main wrapper |
| D8 | `D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json` | — | SUPPORTING | #6 | RC2 code manifest |
| D9 | `D_code_technical/rc2_canonical_code/stats_ac.py` | — | SUPPORTING | #1, #2 | RC2 statistical methods |
| D10 | `D_code_technical/rc2_canonical_code/stats_ac_ci.py` | — | SUPPORTING | #1, #2 | RC2 CI coverage implementation |

### D_code_technical/staging_code (44 files)

| ID | Package path | Evidence type | Notes |
|----|-------------|---------------|-------|
| D21–D64 | `D_code_technical/staging_code/*.py` | SUPPORTING | Staging code: dev tests, quick tests, recovery tests, runners, DGP, stats |
| | Includes: dev_test_*.py (17 files), quick_test_*.py (8 files), recovery_tests*.py (8 files), runner_ac_ci.py, run_ac11_confirmatory.py, stats_ac_ci.py, dgp_ac.py, dev_tasks.py, analyze_benchmark_comparison.py, benchmark_6_8_workers.py, debug_block_wild_mammen.py, test_single_ci.py |

### D_code_technical/staging_manifests (1 file)

| ID | Package path | Evidence type | Notes |
|----|-------------|---------------|-------|
| D65 | `D_code_technical/staging_manifests/SHA256_MANIFEST.json` | SUPPORTING | Staging code manifest |

### D_code_technical/staging_results (15 files)

| ID | Package path | Evidence type | Related §16 condition | Notes |
|----|-------------|---------------|----------------------|-------|
| D66 | `D_code_technical/staging_results/AC11_DEV_CAL_REPORT_V1_2.md` | SUPPORTING | — | Development/calibration report |
| D67 | `D_code_technical/staging_results/AC11_DEV_CAL_SUMMARY.md` | SUPPORTING | — | Development/calibration summary |
| D68 | `D_code_technical/staging_results/AC11_PROGRESS_REPORT.md` | SUPPORTING | — | Staging progress report |
| D69–D80 | `D_code_technical/staging_results/confirmatory*.log/.err`, `dev_n10k.*`, `dev_test_fast.*`, `focused_ci_validation_A_batch2.json` | SUPPORTING | #3 | Staging execution logs and results |

### E_defects_contradictions (4 files)

| ID | Package path | SHA-256 | Evidence type | Related §16 condition | Notes |
|----|-------------|---------|---------------|----------------------|-------|
| E1 | `E_defects_contradictions/ci_coverage_confirmatory_confirm_a_checkpoint.json` | 0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E | SUPPORTING | #3 | Confirmatory A checkpoint (26/304, b=7, NOT CREDITABLE) |
| E2 | `E_defects_contradictions/ci_coverage_confirmatory_confirm_a_checkpoint.deferral_copy.json` | 0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E | SUPPORTING | #3 | Deferral evidence copy — identical hash |
| E3 | `E_defects_contradictions/confirmatory_run.log` | 214019E5597864A60BA34C70A3CC5244FA7E8E45C3C4115CA619A9D7A4F364CD | SUPPORTING | #3 | Confirmatory execution log — last entry FAIL |
| E4 | `E_defects_contradictions/confirmatory_run.log.deferral_copy` | 214019E5597864A60BA34C70A3CC5244FA7E8E45C3C4115CA619A9D7A4F364CD | SUPPORTING | #3 | Deferral evidence copy — identical hash |

### Root (3 files)

| ID | Package path | SHA-256 | Evidence type | Related §16 condition | Notes |
|----|-------------|---------|---------------|----------------------|-------|
| R1 | `EVIDENCE_INDEX.md` | — | SECONDARY | All | This evidence index |
| R2 | `README.md` | — | SECONDARY | All | Auditor instructions |
| R3 | `SHA256SUMS.txt` | — | GOVERNANCE | All | SHA-256 checksums for all 210 files |

---

## Explicitly Noted Gaps (Evidence NOT in Package)

| Gap | Description | Where to find original |
|-----|-------------|----------------------|
| None — all available primary evidence included | All 48 files from Validation A and all 48 from Validation B are included | — |
| `__pycache__/*.pyc` | Compiled bytecode — not needed for audit | Source .py files included |
| Protected Holdout data | EXPLICITLY PROHIBITED | Not accessible |
| Private keys, credentials, API tokens | Not part of package | Not included |

---

## Unresolved Provenance Issues

| Item | Description | Impact |
|------|-------------|--------|
| COMPUTATION_MATRIX §3.2 (0.8747/0.9310/0.9793) | Values do not match any primary artifact | Cannot be used as evidence |
| Subsampling_percentile (b=11) → 1.0000/1.0000/1.0000 | No primary JSON artifact; b=11 non-canonical | Cannot be used as evidence |
| Seed 2026112703 labeled "Confirmatory A" in some reports | Factually incorrect — Confirmatory A = 555774268 | Must be corrected in new documents |

---

**End of Evidence Index. All 210 files verified with SHA-256.**
