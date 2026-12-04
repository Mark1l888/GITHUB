# AC11 PART 7C — SOURCE PROVENANCE AND DOCUMENTATION CLOSURE REPORT

Session: new independent critic session. Mode: static, read-only. No Gate call, no project import, no test/pytest run, no Monte Carlo, no RNG creation, no source change, no GitHub push.

Governance (preserved exactly):
- Research Status = PAUSED
- STOP = PRESENT
- can_run_confirmatory = NOT ALLOW
- AC-11 PASS = NOT ESTABLISHED

Allowed labels only: VERIFIED, REFUTED, PARTIALLY VERIFIED, CONDITIONAL, NOT VERIFIED, NOT REVIEWABLE — SOURCE MATERIAL MISSING, BLOCKED.

Machine-readable ledger: AC11_PART7C_EVIDENCE_LEDGER.json (77 records).

---

## 1. Executive conclusion

**Overall verdict: NOT ESTABLISHED / NO-GO. No positive verdict is given.** Critical prerequisites remain unresolved: RC1 executable source is unavailable, the external Gate/Registry identity is unavailable, no authenticated code identity exists, and the Series A seed in canonical RC2 (Track A) is the consumed seed.

Closed in this session (primary evidence):

1. The RC2 release ZIP full SHA-256 is 80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c. It equals the value recorded in AC11_TIMESTAMP_PROOF.md in the repository (the file is not in V2). Size is 127,315 bytes. All 9 code/*.py files are byte-identical to V2 Track A. It is a second copy of the same lineage, not independent provenance (section 2).
2. All 11 RC2-era test files were located and reviewed statically (section 3). The RC2 test_seed_routing.py pins the consumed seed 2026112703 as the "approved" Series A seed. It passes while DEFECT-016 / P3-01 exists.
3. N-32 is resolved: the Release Lock hash in the sidecar matches the CRLF serialization of the lock, not the raw LF bytes that are in V2 and the repository. Normalization is inconsistent across artifacts (section 7).
4. N-34 is resolved statically: the METHOD_TAGS fallback is unreachable from the task map in A, B and C. The only missing-f-string site is C run_ac11_confirmatory_parallel.py:357 (section 8).
5. P-10 is traced end to end: source_hash() is print-only. The runtime content hash is self-referential and never compared with a pinned value (section 9).
6. N-23 is resolved for track identity: the historical review evaluated the RC4 line, not canonical RC2. It is only partially read (section 6).
7. The previous status totals cannot be reproduced from the previous ledger file (section 12).

Still open: RC1 executable ZIP 4AA26D15…FBBA (NOT AVAILABLE), external Gate/Registry (BLOCKED), primary scientific texts (Andrews 1991 final, Andrews–Monahan 1992, Politis–Romano–Wolf, Künsch, Shao), full reading of the 75 KB N-23 review and of Stage 18/19/20.

### Ledger summary (reported from the machine-readable ledger)

Total unique records: **77** (75 original + 2 distinct NEW-P7; NEW-P7-03 merged into P-9). Groups: DEFECT: 8, N: 38, NEW-P7: 2, P: 29.

| Status | Count |
|---|---:|
| BLOCKED | 2 |
| CONDITIONAL | 1 |
| NOT REVIEWABLE — SOURCE MATERIAL MISSING | 3 |
| PARTIALLY VERIFIED | 28 |
| VERIFIED | 43 |

The later corrected ledger totals are reconciled in section 12. Do not treat this initial executive snapshot as the final source of counts.

---

## 2. Full RC2 release ZIP identity verification

### Retrieval and archive identity

Repository cloned read-only; HEAD = fb1ff3a41f49b7eb9f1ecca08c8639d648471d25.

V2 ZIP:
- size: 2,090,915 bytes;
- Git blob: 3912d5ea89e5740949db1ce6c07397c0e3680ab1;
- SHA-256: 603be2c165fd484890e128f24c5f5f64b686411580e38852ddd7ddc0ebd8422a;
- 86 entries;
- SHA256SUMS.txt fully matched, zero failures.

Handoff ZIP AC11_EXTERNAL_CRITIC_HANDOFF_20261202_v2.zip:
- size: 11,131,850 bytes;
- SHA-256: 02e28c8b6bdcf5c3b93c0ef93a0889eac6b0a9069c0f2c11a8c4c3470d85d17a.

RC2 ZIP path:
02_RC2_CANONICAL_BASELINE/rc2_canonical_zip/AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed.zip

| Check | Result |
|---|---|
| Size | 127,315 bytes |
| Full SHA-256 (computed) | 80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c |
| Expected full SHA-256 | Same 64-character value in AC11_TIMESTAMP_PROOF.md line 19 (document not in V2; its own SHA-256 is 4ff76035d1778b969cf2fbaba7d249de33e84f659252f81a4e228a32e8c19a22) |
| Full value comparison | VERIFIED, full 64-character equality |
| Same value in other documents | prereg v1.4.0 header, TRACK_COMPARISON.md, Stage24, Stage25, Owner Decisions Log |
| ZIP entries | 31; all entry timestamps uniform 2026-11-29 00:00 (DOS time) |

### Code-file identity

All nine .py files and SHA256_MANIFEST.json are byte-identical in the ZIP, V2 Track A and extracted_baseline.

| File | Size | SHA-256 | Result |
|---|---:|---|---|
| SHA256_MANIFEST.json | 835 B | a8bd608e27db51cc2b6ef675d45a9b087a0a3fdf654327b9da10445a9053066d | IDENTICAL |
| ac11_runner_common.py | 26,901 B | df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2 | IDENTICAL |
| dev_tasks.py | 4,386 B | 0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47 | IDENTICAL |
| dgp_ac.py | 16,036 B | dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82 | IDENTICAL |
| make_manifest.py | 1,102 B | 970338ff4fc02367468d1a6c053fb0e8a91c6aa7fcc5c69c4a45aba5d49d459a | IDENTICAL |
| run_ac11_confirmatory.py | 53,474 B | f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec | IDENTICAL |
| run_ac11_confirmatory_parallel.py | 100,918 B | 88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0 | IDENTICAL |
| run_main_wrapper.py | 307 B | 52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345 | IDENTICAL |
| stats_ac.py | 69,666 B | f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace | IDENTICAL |
| stats_ac_ci.py | 56,108 B | c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e | IDENTICAL |

Manifest hash reproduced independently:
28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba

Algorithm: SHA-256 over sorted per-file hex digests of the eight modules, each followed by a NUL byte. Reproduced = true; other tested formats = false.

The shipped make_manifest.py cannot regenerate this manifest:
- its file list includes a non-existent runner_ac_ci.py;
- it omits files that are in the canonical manifest;
- it uses different manifest keys/file selection;
- it writes to a D:\ path.

### Provenance assessment

This is **not independent provenance**. It is another copy of the same author-produced lineage. The expected hash lives only in author-written documents (timestamp proof, decisions log, preregistration). No third-party anchor exists.

The hash establishes byte identity of this ZIP with the ZIP the author's documents name. It does not establish when the ZIP was created: entry timestamps are uniform and provide no independent timing evidence; the timestamp proof itself says external TSA was not obtained.

It does not establish how seed 555774268 was generated. The "secrets OS crypto" claim is self-asserted.

The ZIP contains AC11_PREREGISTRATION_V1_3_0_AC11.md, not v1.4.0, and code with confirm_A = 2026112703.

RC2 ZIP identity: VERIFIED (byte identity). Independent provenance: NOT ESTABLISHED.

---

## 3. RC2-era test files — complete static review (none executed)

All 11 test files are in the RC2 ZIP under tests/, plus run_all_tests.py (SHA-256 f8b516e0390f6af7afe4c4ae2cad389b7129399395fb872af35082b8c8d559ab).

run_all_tests.py lists only 10 files; test_e2e_dev_serial.py is not in its list.

All 11 are Track A / RC2 line (v1.3.0-AC11-rc2-fixed ZIP).

Root 06_TESTS comparison:
- 10 of the 11 test files plus run_all_tests.py are byte-identical to repository-root 06_TESTS copies.
- Only test_seed_routing.py differs (RC2 = 16,169 bytes; root = 9,764 bytes).
- Root 06_TESTS is therefore a mixed RC2/RC3 set.

| Test file | SHA-256 prefix | Track | Actual behavior exercised | Mock/vacuity issue | Independent result |
|---|---|---|---|---|---|
| test_d1_coverage_pass_contract.py | f685d7b7…de1e | A | _coverage_pass on four inputs; imports both runners; sr.coverage_pass | assert (a,b,c)==(a,b,c) is tautological; wild_bootstrap_like checks CI widths only | PARTIALLY VERIFIED |
| test_d3_d4_task_identity.py | 9acc1258…baa | A | task_identity, normalize_task_key, task_key_str, build_full_compute_list, parse_beta1_from_method_key | Synthetic mini-maps; never run on real 278-task map; 2-/3-tuples default kind unknown | PARTIALLY VERIFIED |
| test_d5_fail_closed_resume.py | 8f618c74…45c1 | A | validate_checkpoint_provenance with injected hash-provider lambdas | Does not cover fail-open branches of P3-09/N-30 | PARTIALLY VERIFIED |
| test_d6_d9_merge_blocker.py | e0983681…35a8 | A | Pure boolean merge_blocker_decision | Test does not inspect main()/merge_results() callers; quality_status omitted | PARTIALLY VERIFIED |
| test_d7_dev_isolation.py | 891786f0…f05f | A | output_paths_for_series, DEV_TASKS and expected manifests | One test is assert True; counts are self-referential | PARTIALLY VERIFIED |
| test_d8_d11_d12.py | 39799511…fa6a | A | make_run_id, import_provenance_manifest, source_content_hash_files, read_stop_status, enforce_stop | Self-referential hash; codifies non-STOP content as allowed; lacks BOM/missing-symlink/case tests | PARTIALLY VERIFIED |
| test_d10_quality_validation.py | 32ca26d5…54b8 | A | quality_validate_results on 11 mutations | Internally inconsistent fixture still gets PASS; does not test unused stop_invalid_fraction_max | PARTIALLY VERIFIED |
| test_defect_fixes.py | 5665e374…ff67 | A | check() helper with source/inspect tests; full function bodies not read | Source inspection may pass on dead/commented code; per-function vacuity NOT VERIFIED | NOT VERIFIED |
| test_e2e_dev_serial.py | 48633f96…a146 | A | Would import parallel runner and execute serial runner with tiny cfg | Not run; body reviewed by AST outline only; confirmatory seed defect not covered | NOT VERIFIED |
| test_manifest_gate.py | fcc33ae3…5444 | A | JSON manifest comparisons; external Gate path; runner source checks | Gate file outside package; tests fail if absent; string-presence assertion can be satisfied by comment; no ALLOW path | PARTIALLY VERIFIED |
| test_seed_routing.py | 18db77ef…be16 | A (RC2) | resolve_confirmatory_base_seed, resolve_dev_base_seed, derive_dgp_seed, comp_seed, main(), merge_results, serial CONFIG | SEED_A=2026112703 is hard-coded as approved A in tests 1, 5 and 10b; mocks several execution paths | VERIFIED (codifies consumed seed) |

Additional test details:
- test_d1: arity checked on four inputs; one assertion tautological; width comparison is not an acceptance test.
- test_d3/d4: verifies identity shape only, not the full production task map.
- test_d5: hash providers are internally self-consistent lambdas; 11 single-field cases do not cover the fail-open config branches.
- test_d6/d9: the test claims main/merge share the same decision point, but it does not inspect either caller; quality_status is omitted from its loop.
- test_d7: one test is assert True; count 18 is self-referential.
- test_d8/d11/d12: D11 re-hashes the file the function itself reported; the test explicitly asserts that "something-else" STOP contents are allowed; no BOM, missing symlink or lowercase tests.
- test_d10: fixture has covered=valid=1000 but coverage=0.95 and still obtains PASS; consistency between covered/valid and coverage is not tested.
- test_defect_fixes and test_e2e_dev_serial were reviewed only by AST outline/import/helper/exit-path inspection; their per-function vacuity is NOT VERIFIED.
- test_manifest_gate: source assertions do not prove the actual runner uses the expected Gate; external Gate identity remains unresolved.
- test_seed_routing: test 8 is DEV only; test 10e asserts cfg["dev_seed"] = base_seed in serial source. The tests pass while the consumed seed defect and shared-beta seed issue exist.

Conclusion: the RC2 tests do not prove remediation of P3/N findings. "Passed 11/11" is documentary only and was not reproduced (prohibited).

---

## 4. Track B — six-document review

Track B documentary = RC1 documents. RC1 EXECUTABLE SOURCE = NOT VERIFIED / NOT AVAILABLE.

Expected RC1 ZIP SHA-256:
4AA26D15AE4CA93646BC705C72D0DE25215E18210A82389B8B97DCF1FCFEDBBA

No file matching the expected hash was found in V2, repository ZIPs or the searched nested artifacts. RC3/RC4/Track C were not substituted.

### Six canonical RC1 documents

| Document | Size | SHA-256 | Read status |
|---|---:|---|---|
| AC11_PREREGISTRATION_V1_4_1_RC1_DRAFT.md | 13,973 B | af11818ccfda0548bb422d1d8c83a2b57a72661deab56d4d85ad7bcb9ea0566f | FULLY READ |
| AC11_CRITICAL_REMEDIATION_REPORT.md | 10,072 B | 1547e1d7a8413f439f115ef91a33fb3aa5397bd8eca83ab86e63df597a3f6bc0 | Full canonical V2 copy claimed read; differing handoff variants not reviewed |
| AC11_OWNER_DECISION_MEMO.md | 4,744 B | 2453965797064611a81b2414485ae40990e2a30c8a24e39d9a2a1e500a3588a8 | FULLY READ |
| AC11_MULTIPLE_TESTING_OPEN_DECISION.md | 6,571 B | a1f8385af2c8dfa9b8cc91a3e9716fbecdf3b10efff5c839c21d49b0fb15a54a | FULLY READ |
| AC11_MULTIPLE_TESTING_POLICY.md | 11,628 B | c2d4a9c594f8902ccfa53930973bc880341bb10d201a75fcf3bee11a2edf5245 | FULLY READ |
| AC11_DEFECT_LEDGER.md | 4,158 B | 5cc682dd626848e4247dd2224da61edd7d63ebf9cfab1bb13e76f02b3cbe2097 | FULLY READ |

Copy identity caveat:
- AC11_CRITICAL_REMEDIATION_REPORT.md, AC11_OWNER_DECISION_MEMO.md and AC11_DEFECT_LEDGER.md also have differing handoff variants.
- Handoff variants include hashes 50f78a43…5071, ea90a85c…bea1 and f1a0c238…1b9b respectively; these differing variants were not reviewed.
- Track B six canonical V2 documents and differing handoff variants must be treated separately.
- The V2 02_FROZEN and 07_TRACK_B copies of the defect ledger are byte-identical.

### Documentary claims versus executable evidence

| Topic | RC1 documentary claim | Canonical RC2 Track A | Stage21/Stage23 B/C | Executable RC1 status |
|---|---|---|---|---|
| DEFECT-016 seed | confirm_A=555774268; consumed seed rejected; tests pass | CONFIG still 2026112703 | B/C changed to 555774268 | NOT VERIFIED |
| DEFECT-017 beta seed | comp_seed includes beta tag | Three-argument comp_seed has no beta | Stage23 signature unchanged | NOT VERIFIED |
| DEFECT-019 Gate | Real Registry and critic identity | ExperimentGate() with no Registry/signoff | Unchanged in C | NOT VERIFIED |
| DEFECT-020 invalid CI | Finite SE and bounds validation | Old mask admits +Inf | stats_ac_ci.py identical A=C | NOT VERIFIED |
| DEFECT-021 source pin | Pinned-manifest verification | Absent in RC2 | C pins preregistration only | NOT VERIFIED |
| DEFECT-022 multiplicity | multiplicity_method="none" | "holm" metadata at call site | Unchanged | NOT VERIFIED |
| DEFECT-023 multiple testing | Open decision, no delta | Fixed bands/family logic concern | No closure | NOT VERIFIED |

The remediation report says seven critical technical defects (016–022), while the ledger gives DEFECT-022 MEDIUM (six critical + one medium).

Other cross-document inconsistencies:
1. RC1/RC2 naming collisions: RC2's internal "rc1" code_version labels are not Track B RC1 v1.4.1.
2. Recorded RC1 ZIP/review bundle/manifest hashes cannot be authenticated because the artifacts are absent.
3. RC1 draft changelog conflates frozen preregistration seed and executable seed.
4. The remediation report claims critic_id checks, but the available Gate source does not establish an RC1 fix.
5. The Open Decision cites 153 cells although the canonical RC2 task map enumerates 148 DGP-method pairs and 278 tasks.
6. Open Decision §2 states approximately 61.1% using a normal approximation around 0.6139; exact binomial P(8941≤X≤9059 | p=0.895,n=10000) = 0.6230. Qualitative false-acceptance conclusion remains.
7. "Verified by tests" statements depend on tests unavailable in the canonical RC1 executable source.
8. The Owner Memo says comp_seed includes beta1; even if this were true, it would not remove shared data because derive_dgp_seed is beta-free.

The documented DEFECT-017 formula's arithmetic is collision-free under the stated tag bounds. This does not verify that formula in unavailable RC1 code.

---

## 5. Stage 18–20, 25 and supporting documents

| Document | Read depth | Key reconciled content |
|---|---|---|
| Stage18 (52 KB) | Structural survey, §1 verdict and headings | Four internal inconsistencies of Stage17; §20 count corrected to 3 DONE / 3 NOT DONE / 1 PENDING; D7 refers to T1-root manifest 28913cf6…; static Gate prediction BLOCK; overall NO-GO |
| Stage19 (41 KB) | §1 and headings | OD-A…OD-F matrix; final status BLOCKED_BY_UNRESOLVED_AUTHORITY; no new owner decisions after Stage18 |
| Stage20 (95 KB) | §1, §15 and headings | PARTIALLY_RECONCILED; U1–U10 unresolved; family_size=633 unapproved; no Release Lock for v1.4.0/RC2 (U7); OWNER_AUTHENTICITY NOT ESTABLISHED; critic PENDING |
| Stage25 (40 KB) | §6.3, §7.2 and headings | P-9 corrected to three stale B/C manifest entries (not two); P-4 does not resolve DEFECT-016…023; D1 vs D1' scope |
| Stage21/22/23/24, indexes and governance matrices | Searched / headline-checked only | No broader conclusion is claimed from a full read |

Track-specific P-items:
- P-1/P-2/P-3/P-5/P-6/P-8: Track A retains consumed seed, v1.3.0 protocol/data_version and D:\ wrapper. B/C changes were not re-read line by line in 7C; remain PARTIALLY VERIFIED.
- P-4: C has preregistration hash enforcement statically; no execution evidence.
- P-7: external Gate/Registry identity remains BLOCKED.
- P-9: VERIFIED; three stale entries in B/C. Stage25 §6.3 corrects Stage24's earlier count of two.
- P-10: VERIFIED; diagnostic-only legacy source_hash().

P3-15 remains PARTIALLY VERIFIED because Stage18–20 and the remaining documentary sub-items were not fully read.

---

## 6. N-23 — historical independent review

File:
05_HISTORICAL_INDEPENDENT_CRITIC_REVIEW/AC11_INDEPENDENT_FINAL_METHODOLOGICAL_REVIEW.md

- 806 lines;
- 75,480 bytes;
- SHA-256 f32668cc2fed5b2f71fd6e082ca18bb9a2d199b6c365078c63928ff64b7bef9b.

Read status: PARTIALLY READ — header, §0, §1.1–1.4, §9 table, §11 and headings of all 11 sections. §2–§8 and §10 were structurally surveyed only.

The review states that it evaluated the RC4 canonical runtime and RC4-DRAFT preregistration, not canonical RC2. Its cited RC4 identity includes:
- RC4-DRAFT preregistration SHA 663BE968…;
- task_count 275;
- task manifest 959504f0…;
- branch ac11-rc4-remediation.

These values match the available ac11-rc4-remediation snapshot lock. However, the source line numbers and constants cited by the review do not match the available snapshot, so the exact code the reviewer saw is not byte-identifiable.

Declared reviewer independence is not independently established beyond the review's own statement.

Track-independent conclusions potentially relevant to RC2:
- S-01 / DEFECT-023 false acceptance;
- governance state and missing independent signoff;
- beta1=0.10 claim-boundary concern.

Track-specific RC4 findings must not be transferred to RC2.

N-23: PARTIALLY VERIFIED. Track attribution is RC4; complete document review remains unfinished.

---

## 7. N-32 — RELEASE_LOCK hash and byte normalization

Artifacts: V2 AC11_RELEASE_LOCK.json and AC11_PREREGISTRATION_SHA256.txt. Repository .gitattributes contains * text=auto. V2/repository lock and preregistration copies have LF line endings only.

| Item | Full value / result |
|---|---|
| RC3 lock raw LF SHA-256 | 26a11f5141e1b7cefaf3853361b85e74d00de71be92d47de2bcffd405e77d2b4 |
| Sidecar-stored lock SHA | ea3582a81598327c868b57ee51383af2e5a692a3cd97883a5dee51836dfd546c |
| Serialization reproducing stored lock value | Same JSON with CRLF line endings, no trailing newline |
| RC3 prereg raw LF SHA-256 | 92ce9adaa119624b3143e61c89d72e4f08d1cd8b0a079c9c3554ab71436799d7 |
| Frozen v1.4.0 prereg raw LF SHA-256 | F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E |
| RC1 draft prereg raw LF SHA-256 | AF11818CCFDA0548BB422D1D8C83A2B57A72661DEAB56D4D85AD7BCB9EA0566F |
| RC4 prereg CRLF raw SHA-256 | 8da3b3d58232ef3cae81781d3450fdb7c420cb709fe725882434680c3f99beae |
| RC4 prereg LF-normalized hash | 663be968… (matches RC4 lock) |

Conclusions:
1. Stored SHA values refer to different byte representations: prereg hash is LF bytes, lock hash is CRLF bytes, and RC4 lock hash is LF-normalized bytes.
2. verify_release_lock reads preregistration bytes and hashes raw content. A CRLF checkout can fail where LF succeeds.
3. Sidecar lock hash is not verified by code; code verifies fields inside the lock.
4. Sidecar labels RC3 correctly but sits in a mixed-identity V2 folder alongside v1.4.0 and RC1 artifacts.
5. No Release Lock or sidecar exists for v1.4.0/RC2 (Stage20 U7).

N-32: VERIFIED as a byte-normalization/documentation inconsistency. It does not authenticate any release.

---

## 8. N-34 — method tags and f-strings

Systematic checks were static AST/source checks only; no project execution.

Tag tables:
- A RUNP:392-405 (comp_seed 408-411) and RUNS:207-220 (223-230);
- B corresponding serial/parallel tables;
- C RUNP:495 (511-514), RUNS:209.

Each has 12 unique tags: 1–9 for bootstrap-type methods and 20/21/22 for HAC.

All 12 method names in DGP_SIZE_VALID_CI (35 cells, 278 tasks in each track) appear in METHOD_TAGS. Therefore METHOD_TAGS.get(method_name,0) fallback is statically unreachable from the task map. It becomes reachable only if a new untagged method is added or an out-of-map task is injected.

If reached, tag 0 would collide only with another unknown method for the same DGP. Within the 12 tagged methods, dtag*1000+mtag is unique within a series under the inspected bounds.

comp_seed call sites use cfg['dev_seed'] in dev paths or base_seed in confirmatory paths. In the serial confirmatory path cfg["dev_seed"]=base_seed. This is a naming hazard, not a seed collision; RC2 test_seed_routing 10e asserts the literal assignment.

f-string scan across all .py in A/B/C:
- only C run_ac11_confirmatory_parallel.py:357 contains a plain-string-with-braces message fragment where an f-string segment is missing;
- other hits in runner docstrings and stats_ac.py are not runtime messages.

N-34: VERIFIED (static). Severity LOW.

---

## 9. P-10 — source hash diagnostic

Track A (B/C are line-shifted equivalents):

- source_hash() RUNP:243-266 is deprecated, path-dependent (includes full path), silently skips missing files, covers four files and has only one call: a print at RUNP:1989 (B:2003, C:2108). It is never compared, passed to Gate or persisted.
- source_content_hash_manifest() RUNP:268-316 hashes sys.modules paths for loaded modules: ac11_runner_common, dgp_ac, stats_ac_ci, stats_ac, dev_tasks, run_ac11_confirmatory_parallel, plus serial runner when imported. It reflects the modules actually loaded.
- The content hash is compared only with values produced by the same function in the same environment (worker/checkpoint self-consistency). It is never compared with the frozen 28913cf6… because the file set and algorithm differ.
- The wrapper inserts external D:\ paths at sys.path[0], so loaded files may differ from packaged files.
- Neither hash influences Gate arguments in the inspected call path.
- Local variable shadowing of source_hash in run_serial does not break main()'s global call.

P-10: VERIFIED. It overlaps P3-11/P3-13 and does not create a new finding.

---

## 10. Validation A/B — strict method mapping

Sources outside V2:
AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_A/
AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_B/

The outputs were not rerun.

Facts:
- Manifests identify v1.1.0-FIXED, seeds 2026112502 and 2026112503, n_rep=10,000, n=300, alpha=0.05.
- stats_ac.py source hash f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace equals canonical RC2.
- dgp_ac.py hash 13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03 differs from RC2 dd2aa58c…; the inspected difference is RNG plumbing, but draw-distribution equivalence is not established.
- runner_ac.py hash 2f7e1ee66429a76cf6b8be8acd03aea8c759e41a15986941cc486a5a48faa6da is not present anywhere in the audited material.
- stats_ac_ci.py is not in the Validation manifest; staging copy 84378af7… differs from RC2 c2840c37….
- Validation records hypothesis-test rejection rates for H0: beta1=0 (Type I error/power), not CI coverage of true beta1.
- dgp_*.json contains a ci_coverage key whose content was not analysed in this session.

Strict crosswalk to the 12 RC2 CI methods:

| Class | RC2 methods | Validation counterpart | RC2 tasks |
|---|---|---|---:|
| Exact name, same stats_ac.py hash | hac_fixed_lag, hac_andrews, hac_prewhiten | Present | 57 (18 negative, 39 positive) |
| Related, non-equivalent (test vs studentized CI; naming differs) | block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher/mammen, subsampling_studentized | block_bootstrap, stationary_bootstrap, wild_bootstrap_*, subsampling_regression | Not counted as exact matches |
| Unknown implementation identity | dependent_wild_bootstrap_studentized_rademacher/mammen | dependent_wild_bootstrap_* (names differ between manifest and aggregate) | Not counted |
| Unmatched | block_wild_bootstrap_studentized_rademacher/mammen | block_wild_bootstrap_* names differ | Not counted |

For the 57 HAC tasks, mathematical equivalence is conditional:
- for negative DGPs (beta_true=0), Wald CI coverage equals 1 minus rejection rate only if SE, critical value and draws are identical;
- draws are not identical (dgp_ac differs and seeds differ), so the relationship is distributional only;
- for positive DGPs the validated null is beta1=0 but coverage concerns beta_true>0, so Validation does not support the 39 positive HAC tasks.

Result:
Validation A/B can support only a conditional size-diagnostic statement for the three HAC methods on the 18 negative-control tasks, with unproven DGP/RNG equivalence. They cannot support positive-control HAC coverage, bootstrap, wild-bootstrap or subsampling CI claims. They are historical exploratory evidence, not confirmatory evidence.

NEW-P7-01 remains PARTIALLY VERIFIED, strictly limited to a historical size-diagnostic concern for negative-control HAC-PW cells.

---

## 11. P3-04 / P3-05 / P3-17 claim-level reconciliation

| Finding | Claim | Evidence class | Status |
|---|---|---|---|
| P3-04 | Code formula in STATS:202-251 estimates a replication-0-dependent lag and differs from the cited formula | Deterministic derivation in prior session | VERIFIED (code-formula claim) |
| P3-04 | Agreement with Cowles DP 877 | Working-paper precursor inspected | VERIFIED (against DP 877 only) |
| P3-04 | Agreement with final published Econometrica 59(3) text | Final journal text not inspected | NOT VERIFIED |
| P3-04 overall | | | PARTIALLY VERIFIED |
| P3-05 | Code behavior and SE inflation in STATS:1269-1368 | Source analysis and derivation in prior sessions | VERIFIED (claim-level) |
| P3-05 | t-critical-value convention | Part 7B source check | VERIFIED |
| P3-05 | Attribution to Andrews–Monahan (1992) | Primary text unavailable | NOT VERIFIED |
| P3-05 overall | | | PARTIALLY VERIFIED |
| P3-17 | Studentization, DWB, residual block and stationary bootstrap code behavior | Static analysis in 7B | VERIFIED as code description |
| P3-17 | Methodological correctness against primary literature | Primary texts unavailable | NOT VERIFIED |
| P3-17 overall | | | PARTIALLY VERIFIED |

---

## 12. Evidence Ledger reconciliation

The previous ledger file has 75 original rows plus three NEW-P7 proposal rows (78 table rows). Its original 75 rows were counted as 32 VERIFIED, 32 PARTIALLY VERIFIED, 6 NOT VERIFIED, 3 NOT REVIEWABLE and 2 BLOCKED.

The earlier snapshot totals (43 VERIFIED, 28 PARTIALLY VERIFIED, 3 NOT REVIEWABLE, 2 BLOCKED, 1 CONDITIONAL) cannot be reproduced from the previous ledger file. That file has no CONDITIONAL row and different counts.

NEW-P7-02 carried the non-vocabulary label DOCUMENTARY and is normalized to PARTIALLY VERIFIED. NEW-P7-03 is merged into P-9 because Stage25 §6.3 already corrected the count from two to three stale entries.

One row per unique ID: **75 original + NEW-P7-01 + NEW-P7-02 = 77**.

Status changes recorded in 7C:

| ID | Previous | 7C |
|---|---|---|
| N-32 | NOT VERIFIED | VERIFIED |
| N-34 | PARTIALLY VERIFIED | VERIFIED |
| P-10 | PARTIALLY VERIFIED | VERIFIED |
| N-18 | PARTIALLY VERIFIED | VERIFIED |
| N-23 | NOT VERIFIED | PARTIALLY VERIFIED |
| P3-04 | VERIFIED | PARTIALLY VERIFIED |
| P3-05 | VERIFIED | PARTIALLY VERIFIED |
| NEW-P7-02 | DOCUMENTARY | PARTIALLY VERIFIED |

Corrected status totals reported from the 77-record JSON ledger:
- VERIFIED: 34
- PARTIALLY VERIFIED: 34
- NOT VERIFIED: 4
- NOT REVIEWABLE — SOURCE MATERIAL MISSING: 3
- BLOCKED: 2
- REFUTED: 0
- CONDITIONAL: 0

These totals must be verified against the machine-readable ledger; do not rely on the report summary alone.

---

## 13. Remaining blockers and exact missing materials

1. **External Gate/Registry actually loaded by the runtime:** expected Gate SHA prefix 4126F6A6… and Registry SHA prefix 60D67909…; exact files and directory listing for D:\ft_userdata\research_platform\experiment_engine\ are missing (P3-18 BLOCKED).
2. **Part 5 report; Part 6 report, calculation scripts and Appendix C** are absent (Addendum A BLOCKED).
3. **RC1 executable release ZIP** SHA-256 4AA26D15AE4CA93646BC705C72D0DE25215E18210A82389B8B97DCF1FCFEDBBA and source behind manifest 517dc9f678671e085392a266bae66c1a3cd34676a1b4aaa5a4ee6b039b5c3569 are unavailable.
4. **Validation A/B runner_ac.py** hash 2f7e1ee6…, focused configs ac_config_validation_{A,B}_focused.json and CI-coverage Validation outputs for studentized methods are unavailable.
5. **Original bodies of N-19, N-21 and N-33** are missing.
6. **External trusted timestamp** for preregistration hash and origin of the 153-cell figure are unavailable.
7. **Primary texts**: Andrews–Monahan 1992, Politis–Romano–Wolf, Künsch 1989, Shao 2010 and final Andrews 1991 Econometrica publication were not inspected.
8. **Unread content**: complete 75 KB N-23 historical review; Stage18–20 bodies; Stage25 beyond reviewed sections; Stage21–24 beyond headline/selected sections; per-function bodies of test_defect_fixes.py and test_e2e_dev_serial.py; differing handoff variants of Remediation Report, Owner Memo and Defect Ledger; RC3-line tests.

---

## 14. Final governance readiness assessment

Established (static/verified):
- pinned source and V2 identity;
- canonical RC2 code matches three copies;
- RC2 Series A seed violates frozen preregistration;
- packaged Gate call is structurally unable to ALLOW as written (not an actual Gate result);
- STOP guard fails open for BOM-prefixed STOP and several other contents;
- resume/merge validation has fail-open or dead validation branches;
- hac_prewhiten returned SE is inflated by recoloring under the derivation and t_298 convention;
- Stage23 manifest is stale for three files and Stage23 inherits non-seed/preregistration statistical defects;
- root tests and Release Lock are mixed RC2/RC3 artifacts.

Refuted:
- concern that P3-05 used the wrong t-vs-normal critical value;
- suspected worker-resume series_seed mismatch;
- NEW-P7-03 as a distinct finding;
- claim that all ten hash comparisons were against the eight-entry manifest.

Blocked / unresolved:
- RC1 executable source;
- externally loaded Gate/Registry identity;
- missing Part 5/Part 6/Appendix C;
- missing N-19/N-21/N-33 bodies;
- primary literature access and incomplete document reads.

**Final verdict: NOT APPROVED.**

Research Status = PAUSED  
STOP = PRESENT  
can_run_confirmatory = NOT ALLOW  
AC-11 PASS = NOT ESTABLISHED

Static inspection is not a Gate result. Historical Validation outputs are not confirmatory evidence. Nothing in this report authorizes any run.