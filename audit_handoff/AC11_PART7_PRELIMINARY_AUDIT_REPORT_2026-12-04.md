# AC11 PART 7 — COMPLETE REMAINING INDEPENDENT AUDIT REPORT

Generated 2026-12-04T17:24:41Z (UTC) by static, read-only analysis. Pinned commit fb1ff3a41f49b7eb9f1ecca08c8639d648471d25.

Governance states (unchanged): Research Status = PAUSED · STOP = PRESENT · can_run_confirmatory = NOT ALLOW · AC-11 PASS = NOT ESTABLISHED. No Gate call, no project module import/execution, no tests, no RNG object, no data generation, no Monte Carlo, no holdout, no source modification, no GitHub push.

## 1. Executive conclusion

* Environment check: bash available; GitHub reachable; pinned commit checked out detached (git rev-parse HEAD = fb1ff3a4…).
* V2 archive identity VERIFIED (size 2,090,915; blob 3912d5ea…; SHA-256 603BE2C1…422A; ZIP test OK; 86 entries; 85 of 85 listed entries match SHA256SUMS.txt; nested Stage25 ZIP 78914CD6… No errors detected in compressed data of /tmp/audit/v2/00_ORIGINAL_STAGE25_EXPORT/AC11_CRITIC_SOURCE_EXPORT_STAGE25.zip.).
* Part 6 report, its calculation scripts and Appendix C were NOT supplied to this audit (searched the whole filesystem and the repository). Part 5 is likewise absent. Therefore no Part 6 result is "independently verified as a document"; each numerical claim that the task lists was instead re-derived from primary artifacts and is marked below as REPRODUCED/NOT reproduced. Addendum A (line-by-line audit of Appendix C) is BLOCKED.
* Track A (canonical RC2) seed prerequisite: VIOLATED – CONFIG confirm_A=2026112703 (consumed) and the parallel runner rejects any other --seed; no override exists. Track A cannot satisfy frozen §2#14/§16#3/§20 without a source change (= new identity).
* Reproduced exactly (no execution of project code): 278 tasks / 148 (dgp,method) pairs / 65 positive groups / 19 DGP ids; ideal-cell joint FAIL probability 12.5558% (code band) and 10.9927% (prereg 4-decimal band); b=6 with 295 windows; N11 600 rows; _manifest_hash 28913cf6…; ten RC2 file hashes (8 manifest entries + make_manifest.py + manifest itself — the manifest covers 8 files, not 10).
* New independent evidence: hac_prewhiten recoloring is mathematically unnecessary and inflates SE by 1/(1−φ): ratios 2.00 (N2), 1.667 (N6), 5.05 (N10); coverage ≈ 0.9999/0.9990/1.0000 at 95%. Historical Validation A/B files (in the repository-root PASS_RECOVERY package, outside V2) show hac_prewhiten type-I error 0.0001–0.0029 on N2/N6/N10 and size_valid=False, while RC2's DGP_SIZE_VALID_CI lists hac_prewhiten on exactly these cells. Of 83 negative-control tasks, 17 non-subsampling tasks have size_valid=False in BOTH Validation A and B (+9 subsampling, a documented blocker). Caveat: Validation methods are the earlier test implementations; identity with RC2 code is not established.
* Andrews bandwidth defect (extra square on α) VERIFIED against the primary source (Cowles DP 877). Andrews–Monahan 1992 primary text obtained only as an unreadable scan → NOT VERIFIED.
* Ledger counts (unique IDs: 75): BLOCKED: 2, NOT REVIEWABLE — SOURCE MATERIAL MISSING: 3, NOT VERIFIED: 6, PARTIALLY VERIFIED: 32, VERIFIED: 32.
* Final verdict: NOT APPROVED / BLOCKED. AC-11 PASS NOT ESTABLISHED. No track is cleared.

## 2. Source provenance and archive identity

| Item | Result |
|---|---|
| Pinned commit | fb1ff3a41f49b7eb9f1ecca08c8639d648471d25 (detached checkout verified) |
| V2 size | 2,090,915 bytes — VERIFIED |
| V2 git blob | 3912d5ea89e5740949db1ce6c07397c0e3680ab1 — VERIFIED (git rev-parse HEAD:file) |
| V2 SHA-256 | 603BE2C165FD484890E128F24C5F5F64B686411580E38852DDD7DDC0EBD8422A — VERIFIED |
| Frozen prereg SHA-256 | F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E — VERIFIED (expected F79AFAF6…EA2E) |
| Part 6 report/scripts/Appendix C | NOT SUPPLIED — NOT REVIEWABLE — SOURCE MATERIAL MISSING |
| Part 5 | NOT SUPPLIED; not reviewed; nothing invented |
| Root-level vs canonical V2 files | 4 of 9 same-named code files differ (ac11_runner_common 444338fd… vs df4ca44c…; run_ac11_confirmatory ddb5e58c… vs f9601335…; parallel 6b189785… vs 88e1d4f4…; stats_ac_ci e242a294… vs c2840c37…). Root files = RC3 (separate artifacts); Part 4 conclusions based on them are NOT evidence on canonical RC2. |

## 3. Complete V2 inventory

All 86 ZIP entries enumerated (86 expected: VERIFIED). One nested ZIP (00_ORIGINAL_STAGE25_EXPORT/AC11_CRITIC_SOURCE_EXPORT_STAGE25.zip, integrity: No errors detected in compressed data of /tmp/audit/v2/00_ORIGINAL_STAGE25_EXPORT/AC11_CRITIC_SOURCE_EXPORT_STAGE25.zip.); its extracted counterpart is 01_SOURCE_EXPORT_EXTRACTED. Canonical Track A path confirmed: 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/ (10 files incl. manifest). Track B RC1 docs: 07_TRACK_B_RC1_DOCUMENTS/ (6 docs); Track B/C code: B_STAGE21_BASELINE, C_STAGE23_WORKING_COPY; finding ledgers: 02_…/04_GOVERNANCE/AC11_DEFECT_LEDGER.md, 05_HISTORICAL_… review; no Validation A/B outputs, no RC1 executable, no Part 5/6 files inside V2. Mismatches vs SHA256SUMS: none.

| Archive entry | Type | Size | Track | Reviewed? | Verification status | SHA-256 (16) |
|---|---|---:|---|---|---|---|
| 00_ORIGINAL_STAGE25_EXPORT/AC11_CRITIC_SOURCE_EXPORT_STAGE25.zip | zip | 238573 | C/all (original export) | hash only | MATCH | 78914CD6F8AE6CF6 |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/T1_RC2_CODE_SHA256_INVENTORY.txt | manifest/inventory | 1189 | A | hash only | MATCH | 28F44B707C0458BD |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/SHA256_MANIFEST.json | manifest/inventory | 835 | A | hash only | MATCH | A8BD608E27DB51CC |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/ac11_runner_common.py | code | 26901 | A | YES – static, targeted (see §4-§12) | MATCH | DF4CA44CD03B13CD |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/dev_tasks.py | code | 4386 | A | YES – static, targeted (see §4-§12) | MATCH | 0088CE796F4B4F25 |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/dgp_ac.py | code | 16036 | A | YES – static, targeted (see §4-§12) | MATCH | DD2AA58C279E5A5F |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/make_manifest.py | code | 1102 | A | YES – static, targeted (see §4-§12) | MATCH | 970338FF4FC02367 |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/run_ac11_confirmatory.py | code | 53474 | A | YES – static, targeted (see §4-§12) | MATCH | F9601335AE5C56BE |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/run_ac11_confirmatory_parallel.py | code | 100918 | A | YES – static, targeted (see §4-§12) | MATCH | 88E1D4F4CCFF43DC |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/run_main_wrapper.py | code | 307 | A | YES – static, targeted (see §4-§12) | MATCH | 52D234BE034C2B63 |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/stats_ac.py | code | 69666 | A | YES – static, targeted (see §4-§12) | MATCH | F04913420CF59721 |
| 01_SOURCE_EXPORT_EXTRACTED/A_T1_RC2_CANONICAL/code/stats_ac_ci.py | code | 56108 | A | YES – static, targeted (see §4-§12) | MATCH | C2840C370518109C |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/STAGE21_CODE_SHA256_INVENTORY.txt | manifest/inventory | 1189 | B | hash only | MATCH | 5878BA82CA6B235A |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/SHA256_MANIFEST.json | manifest/inventory | 835 | B | hash only | MATCH | A8BD608E27DB51CC |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/ac11_runner_common.py | code | 26901 | B | PARTIAL – hash/manifest/seed only | MATCH | DF4CA44CD03B13CD |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/dev_tasks.py | code | 4386 | B | PARTIAL – hash/manifest/seed only | MATCH | 0088CE796F4B4F25 |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/dgp_ac.py | code | 16036 | B | PARTIAL – hash/manifest/seed only | MATCH | DD2AA58C279E5A5F |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/make_manifest.py | code | 1102 | B | PARTIAL – hash/manifest/seed only | MATCH | 970338FF4FC02367 |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/run_ac11_confirmatory.py | code | 53472 | B | PARTIAL – hash/manifest/seed only | MATCH | ECE7F8DE9F306666 |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/run_ac11_confirmatory_parallel.py | code | 101552 | B | PARTIAL – hash/manifest/seed only | MATCH | 328075E2EDDB47C0 |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/run_main_wrapper.py | code | 349 | B | PARTIAL – hash/manifest/seed only | MATCH | C0D9A600C61AB6C7 |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/stats_ac.py | code | 69666 | B | PARTIAL – hash/manifest/seed only | MATCH | F04913420CF59721 |
| 01_SOURCE_EXPORT_EXTRACTED/B_STAGE21_BASELINE/code/stats_ac_ci.py | code | 56108 | B | PARTIAL – hash/manifest/seed only | MATCH | C2840C370518109C |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/AC11_PREREGISTRATION_V1_4_0_AC11.md | document | 26974 | C | hash only | MATCH | F79AFAF692E0B11A |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/PREREGISTRATION_SHA256_PROOF.txt | manifest/inventory | 389 | C | hash only | MATCH | 8856FA936922FB8D |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/STAGE23_CODE_SHA256_INVENTORY.txt | manifest/inventory | 1189 | C | hash only | MATCH | D866D2F02762BE09 |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/TESTS_SHA256_INVENTORY.txt | manifest/inventory | 306 | C | hash only | MATCH | A116D3744AE8439E |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/SHA256_MANIFEST.json | manifest/inventory | 835 | C | hash only | MATCH | A8BD608E27DB51CC |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/ac11_runner_common.py | code | 26901 | C | PARTIAL – diff vs A | MATCH | DF4CA44CD03B13CD |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/dev_tasks.py | code | 4386 | C | PARTIAL – diff vs A | MATCH | 0088CE796F4B4F25 |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/dgp_ac.py | code | 16036 | C | PARTIAL – diff vs A | MATCH | DD2AA58C279E5A5F |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/make_manifest.py | code | 1102 | C | PARTIAL – diff vs A | MATCH | 970338FF4FC02367 |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/run_ac11_confirmatory.py | code | 53926 | C | PARTIAL – diff vs A | MATCH | D98C0BDE1B3C480D |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/run_ac11_confirmatory_parallel.py | code | 106041 | C | PARTIAL – diff vs A | MATCH | 251394FD98418CFB |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/run_main_wrapper.py | code | 349 | C | PARTIAL – diff vs A | MATCH | C0D9A600C61AB6C7 |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/stats_ac.py | code | 69666 | C | PARTIAL – diff vs A | MATCH | F04913420CF59721 |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/code/stats_ac_ci.py | code | 56108 | C | PARTIAL – diff vs A | MATCH | C2840C370518109C |
| 01_SOURCE_EXPORT_EXTRACTED/C_STAGE23_WORKING_COPY/tests/test_p4_preregistration_enforcement.py | code | 16295 | C | PARTIAL – diff vs A | MATCH | C0B6CAF7B58FE57C |
| 01_SOURCE_EXPORT_EXTRACTED/D_LOCAL_EVIDENCE/PATH_AND_IMPORT_RESOLUTION.md | document | 930 | env | hash only | MATCH | D329A583060CA020 |
| 01_SOURCE_EXPORT_EXTRACTED/D_LOCAL_EVIDENCE/RUNTIME_ENVIRONMENT.txt | document | 354 | env | hash only | MATCH | BE9F1EFC0FBAE4C2 |
| 01_SOURCE_EXPORT_EXTRACTED/D_LOCAL_EVIDENCE/stage21_after_inventory.json | manifest/inventory | 1487 | env | hash only | MATCH | 7BF0560BD815760E |
| 01_SOURCE_EXPORT_EXTRACTED/D_LOCAL_EVIDENCE/stage21_before_inventory.json | manifest/inventory | 1487 | env | hash only | MATCH | 7BF0560BD815760E |
| 01_SOURCE_EXPORT_EXTRACTED/D_LOCAL_EVIDENCE/stage23_after_inventory.json | manifest/inventory | 1487 | env | hash only | MATCH | CD768CD07907D245 |
| 01_SOURCE_EXPORT_EXTRACTED/EXPORT_FILE_INVENTORY.csv | manifest/inventory | 8292 | A/B/C/D | hash only | MATCH | 32356922F1E9BE0D |
| 01_SOURCE_EXPORT_EXTRACTED/EXPORT_README.md | document | 3276 | A/B/C/D | hash only | MATCH | 2F295018ED55DE98 |
| 01_SOURCE_EXPORT_EXTRACTED/EXPORT_SHA256SUMS.txt | manifest/inventory | 5025 | A/B/C/D | hash only | MATCH | FE6D6800960F2A5A |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/01_PREREGISTRATION/AC11_OWNER_DECISIONS_LOG.md | document | 14354 | A governance (+RC1/RC3 stray) | hash only | MATCH | BA3B96BAB0520D3E |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/01_PREREGISTRATION/AC11_PREREGISTRATION_SHA256.txt | manifest/inventory | 2033 | A governance (+RC1/RC3 stray) | hash only | MATCH | BCEE9C44FB07948C |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/01_PREREGISTRATION/AC11_PREREGISTRATION_V1_4_0_AC11.md | document | 26974 | A governance (+RC1/RC3 stray) | YES – §0-§20 read | MATCH | F79AFAF692E0B11A |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/01_PREREGISTRATION/AC11_PREREGISTRATION_V1_4_1_RC1_DRAFT.md | document | 13973 | document | hash only | MATCH | AF11818CCFDA0548 |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/01_PREREGISTRATION/AC11_RELEASE_LOCK.json | document | 1164 | A governance (+RC1/RC3 stray) | hash only | MATCH | 26A11F5141E1B7CE |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/04_GOVERNANCE/AC11_DEFECT_LEDGER.md | document | 4158 | A governance (+RC1/RC3 stray) | YES/PARTIAL – read | MATCH | 5CC682DD626848E4 |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/04_GOVERNANCE/experiment_gate.py | code | 54218 | A governance (+RC1/RC3 stray) | hash only | MATCH | 84312022F25BE588 |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/04_GOVERNANCE/gate_token.py | code | 7540 | A governance (+RC1/RC3 stray) | hash only | MATCH | 5DCD7A4A75DCB54C |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/04_GOVERNANCE/hypothesis_registry.py | code | 15121 | code | hash only | MATCH | AE290D3CC312FB78 |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/05_SEEDS_AND_MANIFESTS/AC11_PREREGISTRATION_SHA256.txt | manifest/inventory | 2033 | A governance (+RC1/RC3 stray) | hash only | MATCH | BCEE9C44FB07948C |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/05_SEEDS_AND_MANIFESTS/AC11_SEED_HISTORY.md | document | 7459 | A governance (+RC1/RC3 stray) | YES/PARTIAL – read | MATCH | 2BE4640A61FDC86D |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json | manifest/inventory | 921 | manifest/inventory | hash only | MATCH | 188F7B579BD15821 |
| 02_FROZEN_GOVERNANCE_AND_PREREGISTRATION/05_SEEDS_AND_MANIFESTS/SHA256_MANIFEST.json | manifest/inventory | 921 | manifest/inventory | hash only | MATCH | 188F7B579BD15821 |
| 03_STAGE_REPORTS_18_TO_25/AC11_AUTONOMOUS_RECOVERY_CAMPAIGN_STAGE24_OWNER_DECISION_READINESS.md | document | 62161 | all | PARTIAL – P-1..P-10 tables | MATCH | 3006A3317F3CF7FC |
| 03_STAGE_REPORTS_18_TO_25/AC11_STAGE18_STAGE17_ERRATA_AND_OWNER_DECISION_READINESS_AUDIT.md | document | 52157 | all | hash only | MATCH | 430082AD25E7B62E |
| 03_STAGE_REPORTS_18_TO_25/AC11_STAGE19_OWNER_DECISION_MATRIX_AND_AUTHORIZATION_READINESS.md | document | 41491 | all | hash only | MATCH | DF6DB8A19B8D0379 |
| 03_STAGE_REPORTS_18_TO_25/AC11_STAGE20_CROSS_DOCKET_AUTHORITY_SCOPE_AND_PROVENANCE_RECONCILIATION.md | document | 94788 | all | hash only | MATCH | 47700BAD7F2625A4 |
| 03_STAGE_REPORTS_18_TO_25/AC11_STAGE21_BOUNDED_PROTOCOL_CONFORMANCE_REMEDIATION_REPORT.md | document | 45229 | all | hash only | MATCH | 5903C7322BE08ACC |
| 03_STAGE_REPORTS_18_TO_25/AC11_STAGE22_INDEPENDENT_STAGE21_VERIFICATION.md | document | 35038 | all | PARTIAL – P-1..P-10 tables | MATCH | 419AAB5224488521 |
| 03_STAGE_REPORTS_18_TO_25/AC11_STAGE25_STAGE24_ERRATA_AND_CODE_TRACK_RECONCILIATION.md | document | 40400 | all | PARTIAL – P-1..P-10 tables | MATCH | 960E4A6BB153B1D7 |
| 03_STAGE_REPORTS_18_TO_25/STAGE23_P4_FROZEN_PREREGISTRATION_HASH_ENFORCEMENT_REPORT.md | document | 27321 | all | hash only | MATCH | 6EF02472D12AE71C |
| 03_STAGE_REPORTS_18_TO_25/STAGE_REPORT_INDEX.md | document | 5507 | all | hash only | MATCH | 40B531E4E9B0E573 |
| 04_ERRATA/AC11_STAGE25_DEFECT016_CORRECTION.md | document | 7974 | A/B | hash only | MATCH | E43763DBED5FFF99 |
| 04_ERRATA/RC1_SOURCE_AVAILABILITY_AND_TRACK_B_SCOPE.md | document | 3682 | A/B | hash only | MATCH | A8001C09891B13A1 |
| 05_HISTORICAL_INDEPENDENT_CRITIC_REVIEW/AC11_INDEPENDENT_FINAL_METHODOLOGICAL_REVIEW.md | document | 75480 | RC4(?) | hash only | MATCH | F32668CC2FED5B2F |
| 06_TRACK_IDENTITY_AND_STATUS/GOVERNANCE_STATUS_MATRIX.md | document | 5727 | all | hash only | MATCH | 0A7ADB4ECD727B73 |
| 06_TRACK_IDENTITY_AND_STATUS/SOURCE_PROVENANCE_INDEX.md | document | 8854 | all | hash only | MATCH | 1AFBE9E0EF2478F6 |
| 06_TRACK_IDENTITY_AND_STATUS/TRACK_COMPARISON.md | document | 6594 | all | hash only | MATCH | 924978240F596AC9 |
| 07_TRACK_B_RC1_DOCUMENTS/01_PREREGISTRATION/AC11_PREREGISTRATION_V1_4_1_RC1_DRAFT.md | document | 13973 | B | YES/PARTIAL – read | MATCH | AF11818CCFDA0548 |
| 07_TRACK_B_RC1_DOCUMENTS/04_GOVERNANCE/AC11_CRITICAL_REMEDIATION_REPORT.md | document | 10072 | B | YES/PARTIAL – read | MATCH | 1547E1D7A8413F43 |
| 07_TRACK_B_RC1_DOCUMENTS/04_GOVERNANCE/AC11_DEFECT_LEDGER.md | document | 4158 | B | YES/PARTIAL – read | MATCH | 5CC682DD626848E4 |
| 07_TRACK_B_RC1_DOCUMENTS/04_GOVERNANCE/AC11_MULTIPLE_TESTING_OPEN_DECISION.md | document | 6571 | B | YES/PARTIAL – read | MATCH | A1F8385AF2C8DFA9 |
| 07_TRACK_B_RC1_DOCUMENTS/04_GOVERNANCE/AC11_MULTIPLE_TESTING_POLICY.md | document | 11628 | B | YES/PARTIAL – read | MATCH | C2D4A9C594F8902C |
| 07_TRACK_B_RC1_DOCUMENTS/04_GOVERNANCE/AC11_OWNER_DECISION_MEMO.md | document | 4744 | B | YES/PARTIAL – read | MATCH | 2453965797064611 |
| FILE_INVENTORY.csv | manifest/inventory | 15676 | package meta | hash only | MATCH | 4032FE0DCA0335DF |
| MISSING_MATERIALS_AND_LIMITATIONS.md | document | 7307 | package meta | YES/PARTIAL – read | MATCH | 3366EEF3960451EE |
| README_FINAL_CRITIC_PACKAGE.md | document | 9286 | package meta | hash only | MATCH | 3FC283DBCD14ADA5 |
| REVIEW_INSTRUCTIONS.md | document | 7709 | package meta | hash only | MATCH | FC2DB284533FE38C |
| REVIEW_SCOPE_MATRIX.md | document | 2028 | package meta | hash only | MATCH | 44A8D6CAF6896F6B |
| SHA256SUMS.txt | manifest/inventory | 11933 | package meta | self (not listed) | MATCH | EBCA32F206405891 |

## 4. Independent Part 6 verification (and Addendum A)

Appendix C and all Part 6 calculation scripts are absent → Addendum A line-by-line audit is BLOCKED; no Part 6 numeric is declared "verified as written". Each claim in the task statement was instead reproduced from primary artifacts (scripts: audit_artifacts/audit_calcs.py, plus AST parsing inline as recorded here):

| Part 6 claim (from task statement) | Part 7 outcome |
|---|---|
| Ten RC2 source-file hashes vs manifest | REPRODUCED (see table below) |
| confirm_A=2026112703, confirm_B=2026112704 | REPRODUCED (RUNS:126-127; RUNP:153-154) |
| P3-03 invalid-mask defect | REPRODUCED (logic); reachability unresolved |
| P3-04 extra square | REPRODUCED + primary source |
| P3-05 differs from Andrews–Monahan | REPRODUCED (code + derivation); AM primary text NOT VERIFIED |
| 278 tasks / 19 DGP datasets / 148 pairs | REPRODUCED (AST of DGP_SIZE_VALID_CI literal + build_compute_list; 35 map keys; P9 skipped; N12/P10 absent). The task map equals the runner builder output; frozen prereg does not enumerate cells (N-14), so completeness against the frozen text cannot be established |
| 65 positive groups, 3 beta variants share seeds | REPRODUCED (seeds/data); outcome identity algebraic |
| N11 600 rows vs n=300 | REPRODUCED (static) |
| P3-16 joint FAIL ≈12.5558% | REPRODUCED: 12.5558% (code band); prereg band 10.9927% |
| Subsampling block length 6 | REPRODUCED |
| N-37/N-38 partly documentary | REPRODUCED (see ledger) |

### Appendix-C-equivalent: canonical RC2 file hashes (expected vs actual)

| File | Expected | Actual SHA-256 (16) | Result |
|---|---|---|---|
| ac11_runner_common.py | df4ca44cd03b13cd… | df4ca44cd03b13cd… | MATCH |
| dev_tasks.py | 0088ce796f4b4f25… | 0088ce796f4b4f25… | MATCH |
| dgp_ac.py | dd2aa58c279e5a5f… | dd2aa58c279e5a5f… | MATCH |
| run_ac11_confirmatory.py | f9601335ae5c56be… | f9601335ae5c56be… | MATCH |
| run_ac11_confirmatory_parallel.py | 88e1d4f4ccff43dc… | 88e1d4f4ccff43dc… | MATCH |
| run_main_wrapper.py | 52d234be034c2b63… | 52d234be034c2b63… | MATCH |
| stats_ac.py | f04913420cf59721… | f04913420cf59721… | MATCH |
| stats_ac_ci.py | c2840c370518109c… | c2840c370518109c… | MATCH |
| make_manifest.py | 970338ff4fc02367… (inventory, NOT manifest) | 970338ff4fc02367… | MATCH (vs Stage25 inventory) |
| SHA256_MANIFEST.json | a8bd608e27db51cc… (inventory, NOT manifest) | a8bd608e27db51cc… | MATCH (vs Stage25 inventory) |

Aggregate _manifest_hash recomputed = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba (manifest 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba) → MATCH. Algorithm: SHA-256 over sorted file names of (hex file hash + NUL), 8 files. Note: the manifest has 8 entries, so '10 hashes verified' in Part 6 must count make_manifest.py and SHA256_MANIFEST.json against the Stage25 inventory (a non-manifest source), which is not an equivalent comparison for those two files.

## 5. Series A seed and §20 analysis

Seed path (all inspected): CONFIG["seeds"] (serial :125-128, parallel :152-155) → serial base_seed = CONFIG["seeds"][series] (:874) → derive_dgp_seed/comp_seed (:187-231 serial; 384-415 parallel). Parallel CLI: --seed default None; resolve_confirmatory_base_seed returns CONFIG value and SystemExit's on any other --seed (:1806-1846). No environment variable, config-file or override mechanism exists (grep for environ/getenv/argv: none; wrapper only imports main). Worker config receives base_seed from main. Prereg §2#14/§11/§12/§16#3/§20 require 555774268; §11.1 says 2026112703 consumed (26/304, b=7, no comp_seed). Stage21/23 seed corrections exist only in Track B/C code (555774268 in both runners) and are not transferable to RC2.

Determination: Track A seed prerequisite = VIOLATED. (Not 'unresolved': the executable's behaviour is fully determined.) Consequence: running canonical RC2 as shipped would consume a prohibited seed; running with the prereg seed is impossible without editing frozen code → changes the manifest identity (28913cf6…) and requires a new owner-approved identity. §20 shows 'Seed allocation resolved: DONE' and 'Canonical code RC2 designated: DONE' which cannot both be true (N-02). Arithmetic check: with 555774268 / 2026112704 the 148 comp_seeds + 19 dgp seeds are collision-free within and across series.

## 6. P3-05 prewhitening (details in ledger P3-05)

* N2: phi=0.500; SE ratio before recolor 1.0000; recolor factor 2.000; ratio after 2.0000; implied coverage 90/95/99 (t, df=298) = 0.999033/0.999917/0.99999978.
* N6: phi=0.400; SE ratio before recolor 1.0000; recolor factor 1.667; ratio after 1.6667; implied coverage 90/95/99 (t, df=298) = 0.994040/0.998962/0.99998445.
* N10: phi=0.800; SE ratio before recolor 1.0095; recolor factor 5.000; ratio after 5.0473; implied coverage 90/95/99 (t, df=298) = 1.000000/1.000000/1.00000000.

Derivation notes. N2: x~iid N(0,1), e AR(1) rho=.5 unit variance (innovation var .75). Transformed regression error u_t=e_t−φe_{t−1} is white, x*_t=x_t−φx_{t−1} (var 1+φ²); score x*_t u_t is white ⇒ n·Var(β̂_pw)=.75/1.25=0.6 and NW (consistent) gives the same value; recoloring multiplies SE by 1/(1−φ)=2 ⇒ P(|Z|<1.96·2)=0.99991 (miss 8.3e-5). OLS itself would have n·Var=1 (score white, so HAC is unnecessary for OLS here). Intercept column becomes (1−φ) constant (t≥1) and the first observation is unscaled: O(1/n) effect. N6: e_t=ρe_{t−1}+√(1−ρ²)σ_t z_t with σ_t=.5+|x_t|; φ→ρ=.4 (E[e_te_{t−1}]=ρE e²); u_t=√(1−ρ²)σ_t z_t, score an MDS ⇒ NW consistent for E s²=(1−ρ²)(E[x²σ²]+ρ² E σ²)=4.3457 (E σ²=2.0479, E x²σ²=4.8458) ⇒ ratio 1 before, 1.667 after. N10: e=(1/5)Σ_{j<5}z_{t+j}, γ(h)=(5−h)/25, ρ1=.8; u=e−.8e_{−1}; Γ_s(0)=.11808, Γ_s(1)=−.00512, Γ_s(h≥2)=0 ⇒ true LRV .10784 vs NW(L=4,Bartlett w1=.8) .109888 ⇒ ratio 1.0095; recolor ×5 ⇒ ≈5.05. Pooling φ across replications: R−1 boundary pairs, bias ≈ ρ(1−1/n) (negligible) but replications are made dependent through the common φ. Andrews–Monahan (1992): primary PDF (Cowles DP 942) obtained but is an image scan with no text layer → NOT VERIFIED — PRIMARY SOURCE UNAVAILABLE (machine-readable); the recoloring formula (I−Â)⁻¹Ĵ(I−Â')⁻¹ applied to the OLS score LRV is taken from secondary description only; the RC2 mismatch conclusion rests on the independent derivation, not on that source.

DGP_SIZE_VALID_CI meaning (executable): a hard-coded literal dict (lines 421-731) = the allowed task map that build_compute_list iterates; it is not computed from any data in the code. Prereg §2#16/§5.1 define eligibility as 'size-valid per Validation A/B per-DGP results'. The primary Validation A/B outputs are NOT in V2 but ARE in the repository root (AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_{A,B}/dgp_AC-N*.json; seeds 2026112502/2026112503). They show for hac_prewhiten: N2 rate .0001/.0006, N6 .0026/.0029, N10 0/0 — all size_valid=False — and N3/N7 .061-.069 (also invalid). So the map (hac_prewhiten ∈ N2,N6,N10 and N3,N7) contradicts §2#16 against the only empirical size data available (caveat: earlier test implementations; the exact code identity of those runs is not established). Evidence still required: Validation A/B scripts/hashes proving the implementation identity, and the source of the map. Full list of 26 map tasks with size_valid=False in both A and B is in audit_artifacts/map_vs_validation.json (non-subsampling: AC-N10:dependent_wild_bootstrap_mammen, AC-N10:dependent_wild_bootstrap_rademacher, AC-N10:hac_prewhiten, AC-N1:hac_fixed_lag, AC-N2:hac_prewhiten, AC-N3:hac_prewhiten, AC-N5:block_wild_bootstrap_mammen, AC-N5:block_wild_bootstrap_rademacher, AC-N5:hac_andrews, AC-N5:hac_fixed_lag, AC-N6:block_wild_bootstrap_mammen, AC-N6:block_wild_bootstrap_rademacher, AC-N6:hac_prewhiten, AC-N7:hac_prewhiten, AC-N8:hac_fixed_lag, AC-N9:hac_andrews, AC-N9:hac_fixed_lag).

## 7. P3-04 Andrews bandwidth

Code (stats_ac.py:202-251): alpha_hat=4ρ²/(1−ρ²)² (= Andrews α(1), eq. 5.4 for equal ρ; correct), L=1.1447*(n*alpha_hat2)(1/3) (extra square), ρ from lag-1 OLS residual autocorrelation of replication 0 only (not scores x_t û_t, not per replication), clip ±.99, int(round(L)), max(1,·), min(L,n−1); NW Bartlett weights 1−l/(L+1) for l=1..L (L lags included, weight at l=L is 1/(L+1)). Primary source: Cowles Foundation DP 877 (Andrews, July 1988, working-paper version of Econometrica 59(3):817–858; PDF SHA-256 2c635aac…, OCR text extracted): Bartlett M*=1.1447(αT)^(1/3) (5.9, 7.2); α for q=1 under AR(1) = 4ρ²/(1−ρ²)² (5.4). The published Econometrica text was not obtained.

| rho_hat | code lag | Andrews lag |
|---:|---:|---:|
| 0.0 | 1 | 1 |
| 0.02 | 1 | 1 |
| 0.05 | 1 | 2 |
| 0.058 | 1 | 2 |
| 0.1 | 1 | 3 |
| 0.15 | 2 | 3 |
| 0.2 | 2 | 4 |
| 0.3 | 4 | 6 |
| 0.4 | 7 | 7 |
| 0.5 | 11 | 9 |
| 0.7 | 29 | 15 |
| 0.9 | 154 | 34 |

Cells using hac_andrews: negative N1,N4,N5,N8,N9,N11 and positive P1,P4,P5,P6,P7 (3 betas each). In those cells the true score autocorrelation is ~0 so sample ρ̂≈N(0,.058²): code lag 1 vs Andrews 1–3. Material effect on coverage: NOT established (no data); historical Validation hac_andrews (earlier implementation) type-I .0504–.0583.

## 8. P3-16 acceptance arithmetic

n_rep=10000; code: mc_ci_coverage z=1.96 hard-coded, lo<=coverage<=hi with coverage=covered/total (float compare). Integer count ranges (code): 90%: [8942, 9058]; 95%: [9458, 9542]; 99%: [9881, 9919]. Prereg §2#13/§9: 4-decimal outward-rounded bands → [8941, 9059], [9457, 9543], [9880, 9920] (one extra count each side). Marginal ideal PASS/FAIL (code band): 90% 0.948850/0.051150; 95% 0.948884/0.051116; 99% 0.950272/0.049728. Joint (nested multinomial; levels dependent through one pivotal): P(all three PASS)=0.874442, P(≥1 FAIL)=0.125558 (code) / 0.109927 (prereg band). The independence product (0.1444) is NOT valid and is shown only for contrast.

| true coverage (95% level) | P(PASS) | P(FAIL)=power |
|---:|---:|---:|
| 0.9500 | 0.948884 | 0.051116 |
| 0.9475 | 0.783405 | 0.216595 |
| 0.9450 | 0.373272 | 0.626728 |
| 0.9425 | 0.080409 | 0.919591 |
| 0.9400 | 0.007090 | 0.992910 |
| 0.9350 | 0.000004 | 0.999996 |
| 0.9525 | 0.793099 | 0.206901 |
| 0.9550 | 0.356380 | 0.643620 |
| 0.9600 | 0.001999 | 0.998001 |

90% level P(FAIL) at true .8975/.895/.89: 0.1376/0.3894/0.9082; 99% level at .989/.988/.987/.986: 0.1820/0.5124/0.8226/0.9621. Joint scenarios (own, Part 6 scenarios unavailable): shortfall_0.0025_at_90_95_and_0.0005_at_99: FAIL 0.3053; shortfall_0.005_at_90_95_and_0.001_at_99: FAIL 0.6908; shortfall_0.010_at_90_95_and_0.002_at_99: FAIL 0.9948.

Families: the executable has no family-level logic (grep). The prereg names HAC (3), bootstrap, wild-bootstrap families and a subsampling family but never lists membership; ambiguous methods: block_bootstrap, stationary_bootstrap (bootstrap vs ?), dependent_wild ×2, block_wild ×2 (wild vs bootstrap?), subsampling. Under a narrow reading (bootstrap={block,stationary}; wild={4 iid-wild + DWB + block-wild}) the candidate pool differs from a broad one; "≥1 pass" becomes easier as family membership broadens → this is a frozen-protocol ambiguity, not merely missing documentation. Positive-beta duplicates: since the code counts nothing at family level, the duplicate effect cannot be read from code; any manual application of §16 that counts the 195 positive tasks gives 3 copies of 65 identical outcomes; no dependence model is asserted for the family probability.

## 9. P3-17 subsampling

See ledger P3-17: T_b|X = √(1−S_b/S_n)·t_(b−2) (derived above, assumptions: fixed X, iid Gaussian homoskedastic errors, intercept; b−k=4 df); R=S_b/S_n~Beta(2.5,147) for iid Gaussian x (exact; df (b−1) and (n−b)); marginal two-sided quantiles of T_b: 2.1139/2.7531/4.5655. Part-6-type approximation b/n=0.02 is replaced by E[R]=0.01672. Analytically derivable: conditional law for one window, marginal law for a random window (quadrature), overlap structure. NOT derivable here: law of the empirical quantile over 295 dependent windows, joint dependence with se_obs. Prereg b: §2#8 and §5.2 fix b=6 and mention 8–15 only as the range needed for success in development (a documented, different-purpose statement), so RC2 b=6 is not a violation.

## 10. P3-03 invalid-CI reachability

Call path verified: newey_west_regression* → _safe_se_from_var (passes +Inf) → hac_ci_from_stats (valid=(~isnan)&(se>0), +Inf valid) → _coverage_from_ci(..., valid) (mask trusted) → covered=True. Distinctions: (i) logical possibility in function: YES; (ii) permitted finite inputs: only via overflow (|x|,|y|~1e154); (iii) theoretical support of Normal: unbounded, yet float64 generator output is finite and bounded (~±9σ for 1e5 draws…) so overflow is not a realistic event; NOT claimed impossible; (iv) frozen seeds: cannot be established without generating data (prohibited); (v) empirical occurrence: none observed (no confirmatory outputs exist). Classification: latent / reachable in principle / not demonstrated for frozen inputs / unresolved; NOT promoted to VERIFIED reachable.

## 11. P3-07 / P3-08 DGP adequacy

Score analysis through x_t·e_t: see P3-07 (all executed DGPs white/MDS). Conclusion: HAC-type and dependent-bootstrap methods have no executed test where slope-relevant serial score dependence exists (N12/P10 excluded by Reading B; P9 descriptive). Part 6/Part 4 statements about N1–N11, P1–P8 independently CONFIRMED by derivation. N11: 600 rows, intentional "two hypotheses sharing x" docstring design but contradicts §2#2 n=300 → VERIFIED mismatch; CI-valid membership for N11 in the map: dependent_wild ×2, block_wild ×2, subsampling, hac ×3.

## 12. Remaining P3 findings (P3-01, 02, 09–15, 18, 19)

| ID | Result | Evidence summary |
|---|---|---|
| P3-01 | VERIFIED | VERIFIED on extracted canonical RC2. CONFIG["seeds"]["confirm_A"]=2026112703 (serial :126, parallel :153); resolve_confirmatory_base_seed (parallel ~1806-1846) raises SystemExit if --seed != CONFIG value, so 555774268 cannot be used; no env/override path found (grep argparse/environ/getenv: only --workers/--seed/--series/--mode/--dev/--output-dir). Prereg hash target = AC11_PREREGISTRATION_V1_3_0_AC11.md (parallel :3) |
| P3-02 | PARTIALLY VERIFIED | Call site verified: parallel main() builds ExperimentGate() with no arguments and passes critic_signoff=None, critic_id=None, multiplicity_method="holm", family_size_m=12 (parallel ~1880-1925). Gate internals (experiment_gate.py) were NOT re-read line by line by this audit; BLOCK is a static prediction, NOT a Gate result (Gate not invoked). |
| P3-09 | NOT VERIFIED | NOT re-audited in this session (validate_checkpoint_provenance/validate_resume_compatibility not read). Only supporting fact seen: merge config_mismatch=[] hard-coded (parallel :1418). |
| P3-10 | PARTIALLY VERIFIED | Verified: enforce_stop halts only on literal "STOP" or UNREADABLE; missing file or any other content = allowed (docstring + code 560-580). Dev mode accepts any --seed (parallel 1790-1803) and skips the Gate (if not args.dev). BOM scenario not tested. |
| P3-11 | VERIFIED | VERIFIED. (1) _manifest_hash 28913cf6… REPRODUCED = SHA256 over sorted(8 manifest keys) of hex(file_hash)+NUL. (2) make_manifest.py: file list of 6 names incl. NON-EXISTENT runner_ac_ci.py, omits ac11_runner_common, stats_ac, run_main_wrapper; hard-coded D:\ paths; writes SHA256_MANIFEST_REMEDIATED.json; same aggregate scheme but different file set => cannot output the shipped manifest (tested: 5-of-6 present names differ) |
| P3-12 | PARTIALLY VERIFIED | Verified only: merge_results is called with config_mismatch=[] hard-coded (parallel :1418). Remaining sub-claims (quality_validate, normalize_task_key, atomic_save) not re-read. |
| P3-13 | VERIFIED | VERIFIED: AC2025_CODE=D:\ft_userdata\... in runners (parallel :103, serial :44); run_main_wrapper.py inserts D:\...\AC11_CI_COVERAGE_STAGING\code then D:\...\AC\code at index 0 => external dir wins. Gate loaded from code/../../../research_platform (outside package). |
| P3-14 | PARTIALLY VERIFIED | Verified: V2 contains one test file (Track C test_p4_...). Referenced files (test_manifest_gate.py, test_seed_routing.py, test_hac_invalid_ci.py, …) are NOT in V2 but ARE present in the repository root 06_TESTS (16 files) whose track identity (RC3) is not established. Tests were NOT executed (prohibited). Vacuity of test 8a: lines 243-244 replace P._enforce_preregistration with a fake, line 280 captures orig_enforce afterwards |
| P3-15 | PARTIALLY VERIFIED | Verified: V2 folder 02_FROZEN… contains RC1 draft + RC1 ledger (identical copy of Track B ledger: cmp equal); prereg §20 shows "Seed allocation resolved: DONE" vs Track A CONFIG (P3-01); prereg §11.2 "153 cells" vs 148 pairs/278 tasks (reproduced 148/278; 153 not reproducible). Other sub-items (a RC3 lock hashes, b matrix numbering, e missing proofs) not re-read. |
| P3-18 | BLOCKED | Runner loads Gate from <code>/../../../research_platform/experiment_engine/experiment_gate.py (outside package). Packaged gate files are not proven identical to loaded ones; no external instance in V2 or repo. |
| P3-19 | PARTIALLY VERIFIED | Reproduced 148 unique comp_seeds, 19 dgp seeds, zero collisions within/between series (A prereg 555774268 vs B, and consumed 2026112703 vs B). "153 compute cells" (prereg §11.2) not reproducible. AC11_TIMESTAMP_PROOF.md / FINAL_SEED_ALLOCATION.md absent in V2; provenance of 555774268 (secrets.randbelow) unprovable from package. |

## 13. Complete N-01…N-38 crosswalk (generated from ledger)

Bodies of N-02…N-36 are collapsed headings in PART_123.txt; no other file contains N-ids (grep of V2 and repo). Where the heading is self-contained it was verified against code/prereg; otherwise NOT REVIEWABLE/NOT VERIFIED.

| ID | Original claim | Prior status (P3/P4) | Part 6 status | Part 7 result | Track | Severity | Independent result (summary) | Primary source | Remaining evidence |
|---|---|---|---|---|---|---|---|---|---|
| N-01 | Frozen prereg vs RC2 seed mismatch | Part 1: confirmed | Task §4 (claim) | VERIFIED | A (B,C aligned) | CRITICAL | VERIFIED = P3-01. A: 2026112703; Track B/C runners: 555774268 (grep confirmed lines B:126/154, C:128/176). | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | See P3-01. |
| N-02 | §20 two items "DONE" cannot both be true | Part 1 | n/a (not supplied) | VERIFIED | A | CRITICAL | Logical check: §20 "Canonical code RC2 designated: DONE" and "Seed allocation resolved (555774268/…704): DONE" are jointly false for the RC2 code (CONFIG=2026112703, --seed 555774268 rejected). | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Owner reconciliation. |
| N-03 | RC2 bound to superseded prereg v1.3.0 | Part 1 | n/a (not supplied) | VERIFIED | A (C fixed) | CRITICAL | parallel :326 hashes AC11_PREREGISTRATION_V1_3_0_AC11.md; Gate protocol=…V1_3_0…, data_version v1.3.0-AC11 (:1902). Track C: constant EXPECTED_PREREGISTRATION_SHA256=F79AFAF6… (diff) – Track C only. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | New code identity. |
| N-04 | RC2 cannot get ALLOW without code edit | Part 1 | n/a (not supplied) | PARTIALLY VERIFIED | A,B,C | CRITICAL | Call-site facts verified (no registry, critic_signoff=None); Gate internals not fully read; prediction only. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | See P3-02. |
| N-05 | Stage21/23 manifests stale for exactly 3 files | Part 1; Stage24 says 2 files | n/a (not supplied) | VERIFIED | B,C | HIGH | Recomputed: Track B and Track C manifests (8 entries) are stale for run_ac11_confirmatory.py, run_ac11_confirmatory_parallel.py, run_main_wrapper.py; aggregate hash still reproduces over the stale values. Track A manifest is NOT stale (8/8 match). Stage24 P-9 | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Regenerate (new identity). |
| N-06 | make_manifest.py is not the generator of the shipped manifest | Part 1 | n/a (not supplied) | VERIFIED | A,B,C | MEDIUM | See P3-11. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | See P3-11. |
| N-07 | "Frozen" folder contains RC3/Track B artefacts | Part 1 | n/a (not supplied) | PARTIALLY VERIFIED | package identity | HIGH | V2 02_FROZEN… contains RC1 draft and RC1 ledger (identical to Track B copy). RC3 lock identity not re-read. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Re-read RELEASE_LOCK. |
| N-08 | Dev mode accepts any --seed without Gate/protected-seed check | Part 1 | n/a (not supplied) | VERIFIED | A,B,C | HIGH | resolve_dev_base_seed returns int(args_seed) with no check; Gate only if not args.dev. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | None (audit). |
| N-09 | STOP guard: missing file/any other content allowed | Part 1 | n/a (not supplied) | VERIFIED | A,B,C | MEDIUM | enforce_stop code/docstring lines 560-580. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | None. |
| N-10 | Gate params Holm/mde/power/n_eff contradict prereg | Part 1 | n/a (not supplied) | VERIFIED | A,B,C | MEDIUM | Gate call passes multiplicity_method="holm", mde=.10, expected_power=.80, n_eff=10000, family_size_m=12; prereg §10 says Holm applicability not established. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | None. |
| N-11 | comp_seed lacks beta1 → positive cells share RNG streams | Part 1 | Task §4: 65 groups share seeds (claim) | VERIFIED | A | HIGH | Frozen §2#20 formula has no beta1; code identical; reproduced 148 unique pairs for 278 tasks; data seed also beta-free (P3-06). | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Owner decision. |
| N-12 | COMPLETED uses existential ≥1 passing family criterion | Part 1 | n/a (not supplied) | VERIFIED | A,B,C | HIGH | Prereg §6, §16 COMPLETED #7 text; no code implementation of the family rule. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | See P3-16. |
| N-13 | Prereg bands rounded outward; code exact | Part 1 | n/a (not supplied) | VERIFIED | A,B,C | LOW | Integer ranges: prereg 4-dec [8941, 9059],[9457, 9543],[9880, 9920] vs code [8942, 9058],[9458, 9542],[9881, 9919]: prereg accepts one extra count at each end. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | None. |
| N-14 | §6 FIXED matrix not enumerated in frozen doc | Part 1 | n/a (not supplied) | VERIFIED | A | HIGH | Prereg §6 refers to the FIXED matrix without enumerating cells; the only enumeration is the runner literal (278 tasks). | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Owner. |
| N-15 | Design changed after partial results | Part 1 | n/a (not supplied) | PARTIALLY VERIFIED | A | MEDIUM | Prereg §0.1 documents the 26/304 partial run with b=7 and later b=6; no judgement on post-hoc influence possible. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Owner log review. |
| N-16 | Independent dev manifest is a copy of DEV_TASKS | Part 1 | n/a (not supplied) | VERIFIED | A,B,C | LOW | ast.literal_eval of dev_tasks.py: DEV_TASKS set == DEV_EXPECTED_MANIFEST set → True. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | None. |
| N-17 | Version inconsistencies inside RC2 | Part 1 | n/a (not supplied) | VERIFIED | A | LOW | Serial CONFIG code_version "v1.3.0-AC11-rc1", phase "v1.1.1-AC11", docstring "v1.1.1", Gate protocol v1.3.0. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | None. |
| N-18 | References to absent tests | Part 1 (suspicion) | n/a (not supplied) | PARTIALLY VERIFIED | A | MEDIUM | See P3-14: absent in V2, present (unidentified track) in repo root 06_TESTS. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Identify root tests. |
| N-19 | Hash cycle: P-4 pins prereg in code while §0 pins code by hash | Part 2 heading only | n/a (not supplied) | NOT REVIEWABLE — SOURCE MATERIAL MISSING | A,C | HIGH | Body not present in any searched material (only PART_123, PART4 contain N-ids; headings only). | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Obtain Part 2 full body. |
| N-20 | Packaged Gate/Registry are not what T1 loads | Part 2 | n/a (not supplied) | BLOCKED | A,B,C | CRITICAL | See P3-18. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | External files. |
| N-21 | Gate unreachable for ALLOW more strongly than N-04 | Part 2 heading only | n/a (not supplied) | NOT REVIEWABLE — SOURCE MATERIAL MISSING | A,B,C | HIGH | Body missing. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Part 2 body. |
| N-22 | GOVERNANCE_STATUS_MATRIX misstates §16 COMPLETED list | Part 2 heading; P3-15b | n/a (not supplied) | NOT VERIFIED | package | HIGH | Frozen §16 COMPLETED list read (9 items, #1-#9 as stated by the task); matrix file not compared in this session. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Compare 06_TRACK_IDENTITY_AND_STATUS/GOVERNANCE_STATUS_MATRIX.md with §16. |
| N-23 | Historical Claude review pertains to RC4 not RC2 | Part 2 heading | n/a (not supplied) | NOT VERIFIED | package | HIGH | Historical review (75 KB) not read in this session. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Read review header. |
| N-24 | beta1=0.10 report-only in prereg but claim-bearing in code | Part 2 | n/a (not supplied) | VERIFIED | A | HIGH | Prereg §2#5: β1=0.10 exploratory (report only); map includes 0.10 for P1,P2 and (via other keys) P3-P8 with identical acceptance handling. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Owner. |
| N-25 | DEFECT-020: se=+Inf gives covering CI | Part 2/3 | Task §4 (claim) | PARTIALLY VERIFIED | A,B,C | HIGH | See P3-03: logic verified; reachability unresolved/latent. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | See P3-03. |
| N-26 | 195 positive tasks share RNG streams | Part 2; Part 4 independent | Task §4: 65x3 (claim) | VERIFIED | A | MEDIUM | 195 positive tasks = 65 (dgp,method) groups × 3 betas; identical dgp_seed and comp_seed within each group (verified arithmetic/static). | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Owner. |
| N-27 | STOP guard inactive in B/C due to path depth | Part 2 heading | n/a (not supplied) | NOT VERIFIED | B,C | HIGH | Depends on deployment directory layout; not determinable from extracted tree. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Resolve STOP path in real layout. |
| N-28 | Runtime does not verify frozen code identity | Part 2 | n/a (not supplied) | VERIFIED | A,B,C | MEDIUM | No runner code reads the manifest (P3-11). | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | See P3-11. |
| N-29 | Wrapper inserts external D:\ paths first | Part 2 | n/a (not supplied) | VERIFIED | A | MEDIUM | run_main_wrapper.py (A, sha 52d234be…) shown above. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Track C/B wrapper differs (6 changed lines vs A). |
| N-30 | Resume fail-open branches; environment not pinned | Part 2 | n/a (not supplied) | PARTIALLY VERIFIED | A,B,C | MEDIUM | Only config_mismatch=[] verified. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Read validate_checkpoint_provenance. |
| N-31 | P-4 tests partly vacuous (12/12) | Part 2 | n/a (not supplied) | PARTIALLY VERIFIED | C | MEDIUM | See P3-14 (lines 243-244/280-286). | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Read test fully. |
| N-32 | Sidecar hash mislabel; RELEASE_LOCK byte normalization | Part 2 heading | n/a (not supplied) | NOT VERIFIED | package | LOW | Not examined. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Hash RELEASE_LOCK.json variants. |
| N-33 | False-acceptance example in Track B imprecise for 3 levels | Part 2 heading | n/a (not supplied) | NOT REVIEWABLE — SOURCE MATERIAL MISSING | B | LOW | Example body missing; own exact joint arithmetic is in P3-16. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Part 2 body. |
| N-34 | dev_seed key holds live seed; silent tag 0; broken f-string | Part 2 | n/a (not supplied) | PARTIALLY VERIFIED | A (f-string: C) | LOW | Verified A: cfg["dev_seed"]=base_seed in confirmatory serial path (RUNS:876); METHOD_TAGS.get(m,0) silently maps unknown methods to 0. Broken f-string verified in Track C resolve_preregistration_path (second message line lacks f prefix); not searched in A. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Search A for similar. |
| N-35 | Provenance of seed 555774268 unprovable | Part 2 | n/a (not supplied) | VERIFIED | A | LOW | MISSING_MATERIALS §2.3: no external timestamp; AC11_TIMESTAMP_PROOF.md not in V2; Seed History asserts secrets.randbelow. | v2/MISSING_MATERIALS_AND_LIMITATIONS.md [sha256 3366EEF3960451EE…] (N-heading) | Trusted timestamp. |
| N-36 | RC1/RC2/RC3/RC4 line mixing and RC1 name collision | Part 2 | n/a (not supplied) | PARTIALLY VERIFIED | identity | MEDIUM | RC2 CONFIG code_version "v1.3.0-AC11-rc1"; repo root contains RC3 sources with different hashes (4 of 9 files differ); RC1 executable absent. | repo/PART_123.txt [sha256 A94377CD16F6158E…] (N-heading) | Single authenticated identity. |
| N-37 | RNG architecture declared (SeedSequence hierarchy) but code uses default_rng(int(seed)) | Part 4 (new) | Task §4: partly documentary (claim) | PARTIALLY VERIFIED | A | MEDIUM | DOCUMENTARY MISMATCH verified: dgp_ac docstring/prereg line 39 vs _make_rng -> np.random.default_rng(int(seed)). NOT an execution defect: default_rng(int) seeds via SeedSequence internally; integer-level collision check: 148/148 comp_seed, 19/19 dgp_seed unique. | repo/AC11_PART4_STATISTICAL_FINDINGS_ADJUDICATION.txt [sha256 4FE09BC49F1EE478…] (N-heading) | Fix docs or code (owner). |
| N-38 | N4/N9 docstring vs code; _t5_unit_variance dead code | Part 4 (new) | Task §4: partly documentary (claim) | VERIFIED | A | LOW | N4: docstring sigma(t)=0.5+t/n vs code 0.5+t/(n-1) (sigma_max 1.5 vs 1.4967) – code is the prereg spec (§2#2), so docstring-only mismatch. N9: shift[n//2:] (0-based) = t>n/2 in 1-based indexing: consistent. _t5_unit_variance defined at dgp_ac.py:70, referenced | repo/AC11_PART4_STATISTICAL_FINDINGS_ADJUDICATION.txt [sha256 4FE09BC49F1EE478…] (N-heading) | None. |

## 14. P-1…P-10 protocol reconciliation

| ID | Claim | Part 7 result | Track-specific detail |
|---|---|---|---|
| P-1 | Version pins updated (Stage21) | PARTIALLY VERIFIED | Track B/C: C parallel code_version v1.4.0-AC11-rc2 (diff) VERIFIED. Canonical A: serial CONFIG v1.3.0-AC11-rc1 => NOT applied in Track A. |
| P-2 | Seeds A=555774268,B=2026112704 | PARTIALLY VERIFIED | Track B/C VERIFIED (grep). Track A VIOLATED (2026112703). |
| P-3 | Gate protocol V1_4_0 | PARTIALLY VERIFIED | Track A uses V1_3_0 (RUNP:1902); B/C changed per Stage22 (not re-read here). |
| P-4 | Frozen prereg SHA enforcement | PARTIALLY VERIFIED | Stage22: PARTIALLY COMPLETE for B; Stage23/24: complete in C. Verified in C code: EXPECTED_PREREGISTRATION_SHA256 constant = F79AFAF6… and resolve_preregistration_path (single candidate, fail-closed). Tests not executed. Track A: none. |
| P-5 | Gate data_version v1.4.0 | PARTIALLY VERIFIED | Track A v1.3.0 (RUNP). B/C per Stage22; not re-read. |
| P-6 | Wrapper uses __file__ | PARTIALLY VERIFIED | Track A wrapper still D:\ paths (WRAP). C wrapper differs by 6 lines; AC2025_CODE still hard-coded per Stage22. |
| P-7 | Gate/Registry wiring and authority | NOT VERIFIED | NOT COMPLETE per Stage22/24; P3-18 BLOCKED. No audit conclusion. |
| P-8 | Serial/parallel version parity | PARTIALLY VERIFIED | Consequence of P-1; Track A serial vs parallel versions differ (v1.3.0-AC11-rc1 vs parallel-rc1). |
| P-9 | Runtime provenance closure / stale manifest | VERIFIED | Stale manifest entries: 3 (not 2): run_ac11_confirmatory.py, run_ac11_confirmatory_parallel.py, run_main_wrapper.py in both B and C manifests; Track A manifest consistent 8/8. Confined to B/C. Stage23 changes do not alter RC2. |
| P-10 | Legacy source_hash() diagnostic only | PARTIALLY VERIFIED | Stage22 VERIFIED; A parallel still prints source_hash() (P3-13); not independently traced here. |

Unique-ID counting: 10 P-items (P-1…P-10) are counted once each (Stage21 mention-count errors not repeated). Stale Stage23 manifest entries (3: both runners and run_main_wrapper.py): VERIFIED, confined to Tracks B and C; the Track A manifest is consistent. Stage23 did not change canonical RC2.

## 15. Track B — RC1 documentary audit

Six RC1 documents present (V2/07_TRACK_B_RC1_DOCUMENTS; SHA-256 prefixes: PREREG_RC1_DRAFT af11818c…, REMEDIATION_REPORT 1547e1d7…, DEFECT_LEDGER 5cc682dd…, MT_OPEN_DECISION a1f8385a…, MT_POLICY c2d4a9c5…, OWNER_MEMO 24539657…). Defect ledger = byte-identical copy of 02_FROZEN…/AC11_DEFECT_LEDGER.md (cmp). Ledger: DEFECT-016…022 FIXED and verified by tests, DEFECT-023 OPEN. Recorded RC1 artifact hashes (release ZIP 4AA26D15…, review bundle 58095632…, manifest 517dc9f6…): no file in V2, in any of the 7 repository ZIPs (all tested OK) or nested listings has these hashes. RC1 EXECUTABLE SOURCE = NOT VERIFIED / NOT AVAILABLE (RC3/RC4 are not substitutes). Documentary claims (tests such as test_seed_routing 10, test_hac_invalid_ci 17, … = 55 tests) are not evidence of executable fixes. Cross-document consistency check: the memo/ledger agree on DEFECT-016/017 fix statements; the memo says comp_seed includes beta1 (btag) — even if true, it does not remove shared data (derive_dgp_seed is beta-free) → remediation incomplete by design (P3-06).

### DEFECT-016…023 track-specific matrix (one row per ID; consistent with ledger)

| Defect ID | Original claim | Present in canonical RC2? | Claimed fixed in RC1 documentation? | Verified fixed in RC1 executable code? | Fixed in Stage23? | Independent conclusion |
|---|---|---|---|---|---|---|
| DEFECT-016 | Seed routing: CONFIG confirm_A still consumed 2026112703 | YES (RUNS:126; RUNP:153) | YES (Ledger: CONFIG updated, rejects 2026112703) | NOT VERIFIED (RC1 executable absent) | Seed value YES in Track C/B code (555774268 in both runners); Track A unchanged | PARTIALLY VERIFIED |
| DEFECT-017 | comp_seed lacks beta1_true | YES (RUNP:408-415; also data seed beta-free) | YES (btag claim) | NOT VERIFIED | NO: Track C comp_seed signature unchanged (3 args); data seed unaffected | PARTIALLY VERIFIED |
| DEFECT-018 | prereg identity points to v1.3.0 | YES (RUNP:326,1902) | YES | NOT VERIFIED | YES for hash pin (EXPECTED_PREREGISTRATION_SHA256); static only, tests not run | PARTIALLY VERIFIED |
| DEFECT-019 | ExperimentGate() with no registry, critic_signoff=None | YES (RUNP ~1880-1925) | YES | NOT VERIFIED | NO evidence of fix: Track C still constructs ExperimentGate() (CPAR:2012) | PARTIALLY VERIFIED |
| DEFECT-020 | HAC se=+Inf valid mask | YES (CI:638-656,130-174) – latent | YES | NOT VERIFIED | NO: stats_ac_ci.py byte-identical A=C | PARTIALLY VERIFIED |
| DEFECT-021 | Source hash not compared to pinned manifest | YES (no manifest reader; P3-11) | YES | NOT VERIFIED | NO for code manifest; C pins only prereg hash; C manifest stale for 3 files | VERIFIED |
| DEFECT-022 | Gate multiplicity_method="holm" metadata | YES (RUNP Gate call) | YES (multiplicity_method="none" claim) | NOT VERIFIED | NOT VERIFIED (grep of C parallel for multiplicity/signoff: 54:# any confirmatory computation. No critic signoff / registry / approved ; 2003:    # confirmatory computation. No critic signoff / registry / approved ; 2012: gate = ExperimentGate() ; 2023: critic_signoff=None, ; 2029: multiplicity_method="holm", ; 2038:) | PARTIALLY VERIFIED |
| DEFECT-023 | Multiple testing: false acceptance uncontrolled by fixed band | YES (exact P3-16 arithmetic) | Documented as OPEN (no delta chosen) | NOT VERIFIED (and not claimed fixed) | NO | VERIFIED |

Evidence / missing prerequisite (all rows): RC2 evidence: V2/…/A_T1_RC2_CANONICAL/code (hashes in §4); RC1 documents: 07_TRACK_B_RC1_DOCUMENTS/04_GOVERNANCE/AC11_DEFECT_LEDGER.md (sha256 prefix 5cc682dd…); Stage23: C_STAGE23_WORKING_COPY/code vs A (diff). Missing: RC1 executable ZIP (4AA26D15…). Stage23 results are Track C only and are not transferred to A or B.

## 16. Track C — Stage23 derivative review

Static diff vs RC2: changed = run_ac11_confirmatory.py (25 lines), run_ac11_confirmatory_parallel.py (165 lines), run_main_wrapper.py (6 lines); byte-identical = ac11_runner_common, dev_tasks, dgp_ac, make_manifest, stats_ac, stats_ac_ci (so P3-03/04/05/07/08 statistics are unchanged in Track C). Seed confirm_A=555774268 (both runners); frozen prereg SHA constant F79AFAF6… with single-candidate fail-closed path (P-4); version pins v1.4.0-AC11-rc2; Gate still ExperimentGate() (CPAR:2012); static manifest stale for the 3 changed files; manifest _manifest_hash still reproduces over stale values. One test file (not executed). Track C is not canonical (D1 not updated).

## 17. Scientific primary-source verification

| Source | Obtained/inspected | Limit | Status |
|---|---|---|---|
| Andrews (1991), Econometrica 59(3):817–858 | Cowles Foundation Discussion Paper 877 (1988; rev.) PDF obtained (SHA-256 2C635AAC566C4352…), OCR text inspected: eq. (5.4), (5.9), (7.2) | Working-paper precursor, not the journal text | VERIFIED (against DP 877) |
| Andrews & Monahan (1992), Econometrica 60(4):953–966 | Cowles DP 942 PDF obtained (SHA-256 DD7596A4346601FF…) but image-only (no extractable text) | recoloring formula only via secondary descriptions | NOT VERIFIED — PRIMARY SOURCE UNAVAILABLE |
| Politis & Romano / Politis-Romano-Wolf (1999) subsampling | not obtained | algebra for T_b derived independently | NOT VERIFIED — PRIMARY SOURCE UNAVAILABLE |
| Künsch (1989) block bootstrap | not obtained | not invoked in derivations | NOT VERIFIED — PRIMARY SOURCE UNAVAILABLE |
| Shao (2010) dependent wild bootstrap | not obtained | DWB kernel/ρ̂ clip not re-audited | NOT VERIFIED — PRIMARY SOURCE UNAVAILABLE |

## 18. Frozen §15 / §16 / §20 acceptance matrix

| Requirement | Frozen text (abridged) | Required evidence | Current evidence | Status | Missing prerequisite |
|---|---|---|---|---|---|
| §15-1 | Full source SHA-256 manifest recorded; per-DGP checkpointing; independent recomputation | Manifest + recomputation tool | Manifest 8/8 matches (A); recomputation tool absent; make_manifest.py unusable | PARTIALLY VERIFIED | Independent recompute script |
| §15-2 | Confirmatory B is confirmation of A | Both series | Neither executed | NOT VERIFIED | Execution (owner-authorized) |
| §15-3 | Clean-room reproduction by a separate reviewer (different provider ChatGPT/OpenAI); external pre-results timestamp | Reviewer + TSA | This is a static audit (not clean-room reproduction); external TSA NOT obtained | NOT VERIFIED | Reviewer + timestamp |
| §15-4 | Serial vs parallel equivalence (rtol 1e-12) | Equivalence run | No outputs (prohibited) | NOT VERIFIED | Authorized run |
| §16-1 | CI coverage computed for HAC AND bootstrap AND wild-bootstrap on size-valid DGPs | Confirmatory outputs | None | NOT VERIFIED | Run |
| §16-2 | All three levels within MC CI for each passing cell | Confirmatory outputs | None; cell rule in code verified | NOT VERIFIED | Run |
| §16-3 | Both Series A (555774268) and B (…704) computed | Two runs | Track A cannot use 555774268 | BLOCKED | New identity |
| §16-4 | Methods/parameters fixed before calculation | Freeze | Frozen doc hash verified; but executable differs (seed, prereg binding) | PARTIALLY VERIFIED | Align code |
| §16-5 | Prereg SHA-256 fixed before calculation | Hash + trusted time | Hash F79AFAF6… verified; no external timestamp | PARTIALLY VERIFIED | Trusted timestamp |
| §16-6 | Independent self-audit confirms implementation correctness | Clean audit | Defects P3-03/04/05 reproduced → cannot confirm | REFUTED | Remediation (outside audit) |
| §16-7 | HAC, bootstrap, wild-bootstrap families each ≥1 passing method×DGP | Outputs + family definition | Membership undefined; no code | BLOCKED | Owner definition |
| §16-8 | Genuine failures documented as blockers | Documents | Subsampling/N12/P10 documented (prereg §4-5) | VERIFIED | None (documentary) |
| §16-9 | Reading B recorded and honored | Doc + map | Map omits N12/P10 (VERIFIED static) | VERIFIED | None |
| §20-1 | Research Status lifted from PAUSED | Owner action | PAUSED (not done) | BLOCKED | Owner |
| §20-2 | autonomous_stop.txt addressed | Owner action | STOP present | BLOCKED | Owner |
| §20-3 | can_run_confirmatory = ALLOW | Gate result | NOT ALLOW; no Gate invoked; static prediction BLOCK | BLOCKED | Authorized Gate call |
| §20-4 | Independent critic signoff APPROVED | Signed review | Historical review NOT APPROVED; this audit does not approve | BLOCKED | Critic signoff |
| §20-5 | Prereg SHA-256 recorded | Hash | F79AFAF6… recomputed = recorded | VERIFIED | None |
| §20-6 | Canonical code RC2 designated | Designation | Designated (D1) but code violates §2#14 | PARTIALLY VERIFIED | Identity decision |
| §20-7 | Seed allocation resolved (A 555774268 / B …704) | Seeds in executable | Document YES; Track A executable NO | REFUTED | New identity |

Evidence classes are kept separate: static source evidence, deterministic calculation, historical empirical outputs (Validation A/B, repo root), confirmatory outputs (none exist), owner authorization (none), independent reviewer approval (none), actual Gate result (none; Gate was not invoked).

## 19. Single canonical evidence ledger

75 unique IDs (N-01…N-38, P3-01…P3-19, P-1…P-10, DEFECT-016…023). Machine-readable copy: audit_artifacts/AC11_PART7_EVIDENCE_LEDGER.json. All crosswalks above are generated from this ledger.

The complete 75-record provisional ledger is preserved separately in `audit_handoff/AC11_PART7_PRELIMINARY_EVIDENCE_LEDGER_2026-12-04.md`. It includes all original N-01…N-38, P3-01…P3-19, P-1…P-10 and DEFECT-016…DEFECT-023 records, plus the three proposed NEW-P7 findings in a separate section. Treat it as provisional evidence requiring Part 7B reconciliation.

## 20. All remaining blockers

1. Part 5, Part 6 report/scripts, Appendix C absent → Addendum A BLOCKED. Next: supply files; re-run line-by-line audit.
2. RC1 executable ZIP (4AA26D15…) absent → Track B code unverifiable.
3. External Gate/Registry/hypotheses.jsonl absent → any Gate conclusion BLOCKED.
4. Not audited this session (next action stated): P3-09 resume logic; P3-12 quality_validate; N-19/N-21/N-33 bodies (missing); N-22/N-23/N-27/N-32; Stage 18–20 full text and the 75 KB historical review (not read); experiment_gate.py/hypothesis_registry.py/gate_token.py (not read line by line); DWB/bootstrap implementations line by line; Andrews–Monahan/Politis–Romano–Wolf/Künsch/Shao primary texts.
5. Identity of historical Validation A/B code vs RC2 unknown; map provenance unknown.
6. Governance: PAUSED, STOP, NOT ALLOW, no signoff, no TSA.

## 21. Final independent verdict

NOT APPROVED / BLOCKED. Independently VERIFIED: archive/preregistration identity; RC2 file hashes and manifest aggregate; Track A seed prerequisite VIOLATED; task map (278/148/65/19); N11 600 rows; HAC-PW recoloring inflation (derivation + historical size data); Andrews extra square (primary source DP 877); P3-16 exact arithmetic (12.5558%); subsampling exact algebra and b=6 consistency with prereg; make_manifest.py mismatch; 3 stale manifest entries confined to B/C. REFUTED: §16-6, §20-7 (as met). PARTIALLY VERIFIED/UNRESOLVED: P3-03 reachability (latent), P3-02/N-04 (static prediction only), historical size-data identity. NOT VERIFIED / NOT REVIEWABLE / BLOCKED: as listed. Research Status = PAUSED; STOP = PRESENT; can_run_confirmatory = NOT ALLOW; AC-11 PASS = NOT ESTABLISHED.

---

HANDOFF NOTE FOR THE NEXT INDEPENDENT CRITIC

This is the previous, incomplete Part 7 audit report, preserved for continuity. It is not ground truth and does not replace primary-source review. Re-check every disputed or incomplete result against the pinned commit and canonical V2 artifacts. Do not rely on the previous critic's claims where evidence was unavailable, incomplete, or only indirectly referenced. The new task is Part 7B closure, not a repetition of completed inventory work.
