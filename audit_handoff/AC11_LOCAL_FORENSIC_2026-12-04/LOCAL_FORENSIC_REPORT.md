# AC-11 LOCAL FORENSIC INVESTIGATION - 2026-12-04

Mode: READ-ONLY local forensic audit. No Gate invocation, no confirmatory computation, no simulation, no RNG/DGP generation, no checkpoint resumption, no source modification, no STOP-file change. The only files created are inside this evidence package.

Governance preserved and independently verified:
- Research Status = PAUSED (user_data/HYBRID_CONTEXT.md line 635; Part 7D report section 12)
- STOP = PRESENT (D:\ft_userdata\user_data\autonomous_stop.txt, 6 bytes, SHA-256 61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D, content "STOP")
- data acquisition STOP = PRESENT (D:\ft_userdata\user_data\data_acquisition_stop.txt, 5 bytes, SHA-256 2AF183BE253FD571E13DD3D310357F3A1CCC7B18502A83ED918E0B88A1E5355F)
- can_run_confirmatory = NOT ALLOW; AC-11 PASS = NOT ESTABLISHED (Part 7D report and ledger, copied to EVIDENCE_FILES/reports/)

Evidence classes used below:
- DIRECT: observed on the local filesystem in this session, with SHA-256 recomputed.
- REPORT: statement in a historical local or GitHub report, not re-executed.
- STATIC: read from source code without execution.
- INFERENCE: conclusion drawn from DIRECT/REPORT/STATIC evidence.
- UNAVAILABLE: evidence that could not be obtained.

Traceability: every material conclusion references a file in this package. Copied files are byte-identical; their hashes are in SHA256SUMS.txt and, for CI artifacts, in CI_COVERAGE_ARTIFACT_MANIFEST.json.

---

## 1. Executive conclusion

| Question | Result | One-line basis |
|---|---|---|
| A. What CI coverage results exist and what is missing? | PARTIALLY RESOLVED | Zero creditable confirmatory results; 26 historical cells exist but lack provenance; 275 RC4 diagnostic and 42 validation cells are non-reusable. Frozen RC2 requires 278 cells/series (556 total), of which 213/series are claim-bearing (426 total). Owner decision on the denominator remains open. |
| B. Which Experiment Gate implementation was actually loaded? | PARTIALLY RESOLVED | The external file is present locally and its full SHA-256 exactly equals the authoritative full hash; dynamic module `ac11_experiment_gate`. No live process snapshot, module version or historical Gate verdict exists. |
| C. Locate the RC1 executable ZIP. | NOT FOUND IN SEARCHED LOCATIONS | 1,224 local ZIPs plus 33,384 local files hashed, no expected-hash match; a file named `AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1.zip` exists but is FOUND BUT HASH MISMATCH. No GitHub releases and no tags. Global non-existence is not claimed. |

Critical correction to prior records: Part 7D states that the external Gate file is unavailable and marks runtime identity BLOCKED. This is directly contradicted by the current local filesystem: the file exists and hashes exactly to the full expected value (DIRECT). Part 7D also cites only 16-hex-character hash prefixes; the full 64-character values were recovered from local Stage 15-20 reports.

Critical correction to the "304 x 2 = 608" premise: that figure comes from a superseded v1.1.1-AC11 historical matrix. The frozen RC2 release lock states `task_count: 278` per series (213 claim-bearing + 65 report-only beta1=0.10). 304 and 278 are different protocols, not a subset relation.

---

## 2. Actual CI coverage inventory

### 2.1 Authoritative requirement

- Frozen preregistration: `AC11_PREREGISTRATION_V1_4_0_AC11.md` (copied to EVIDENCE_FILES/ci_coverage/), SHA-256 0914CD53B682AC253317A4A3B6F9A59F3354AE8DB7AE6658A58BD23F08AA4E29.
- Release lock `AC11_RELEASE_LOCK.json`, SHA-256 EA3582A81598327C868B57EE51383AF2E5A692A3CD97883A5DEE51836DFD546C, field `task_count: 278`.
- Candidate task manifest `AC11_CANDIDATE_TASK_MANIFEST.json`, SHA-256 2EDE3582715C9D5D74E0A5831BBFAC600A497D6C4F67D26DAC363166013368D8, 213 `task_key` entries, status "CANDIDATE - NOT APPROVED, NOT CANONICAL".
- Classification matrix `AC11_CLASSIFICATION_MATRIX.md/.json` gives 213 + 360 + 111 = 684 classified combinations, 108 outside; beta1=0.10 is report-only.
- Frozen seeds: Series A = 555774268 (new, fresh), Series B = 2026112704; seed 2026112703 is consumed (EVIDENCE_FILES/ci_coverage/AC11_SEED_HISTORY.md).
- Acceptance levels: 90/95/99 with MC bands [0.8941,0.9059], [0.9457,0.9543], [0.9880,0.9920]; family rule requires at least one passing method x DGP in each of HAC, bootstrap and wild-bootstrap.

Authoritative required scenarios: 278 per series x 2 = 556 cells. Claim-bearing subset: 213 x 2 = 426 cells. The historical 304/608 claim is REPORT only (EVIDENCE_FILES/ci_coverage/AC11_COMPUTATION_MATRIX.md, SHA-256 150CAC1DAB27AC2AC876551EFE3B7CBEF49E80AF4C45FB8936CEFBD5B34401E8, lines 166-178).

### 2.2 Existing result families

| Family | Cells | Series/seed | Source identity | Class | Reusable for AC-11? | Evidence |
|---|---:|---|---|---|---|---|
| Historical partial checkpoint | 26 DGP x method pairs, 78 level values | confirm_A, seed 2026112703 | v1.1.1-AC11 code, b=7 not b=6, subsampling_studentized_b7 | development/historical, EXIST BUT LACK PROVENANCE | NO | EVIDENCE_FILES/ci_coverage/confirm_A_26_tasks_checkpoint.json, SHA-256 0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E |
| RC4 Diagnostic Variant A | 275/275 tasks | confirm_A, base_seed 5449285038804078282 | v1.4.1-rc4, execution_mode=diagnostic, AC-11-CI-DIAGNOSTIC | diagnostic | NO | EVIDENCE_FILES/ci_coverage/rc4_diagnostic_variant_A_result_275.json SHA-256 82E027E09CAEEBEA89A3470D20C4313C321A795DF738F3D25BD51F2C22872888; checkpoint SHA-256 33BD43C21F5CFEA5F5844EC6C79797E75672DE261DD3D12D0836929106AE9CE7 |
| Validation A coverage | 42 DGP x 3 levels | validation seed 2026112502 | pre-RC2 validation code | development/validation | NO (size-validity classification only) | EVIDENCE_FILES/ci_coverage/AC11_VALIDATION_REUSE_MATRIX.csv SHA-256 C584E5896CFA0477020BE9C9E601220AA26B3038707BDDB81C9480A1DF190365 |
| Dev micro-run | 3 cells | confirm_A, seed 2026112703 | v1.3.0-AC11-parallel-r1 | development | NO | AC11_COMMUTATION note in EVIDENCE_FILES/ci_coverage/AC11_304_275_RECONCILIATION.md SHA-256 3902EFD93EF623B36EB16ACC78EA8E9E97A42792A99E39E42439335E2040F822 |
| Frozen RC2 confirmatory | 0 | seeds 555774268 / 2026112704 | canonical RC2 | confirmatory | NONE EXIST | no file in the searched locations contains an executed frozen-seed confirmatory coverage result |

### 2.3 Scenario-by-scenario inventory

`CI_COVERAGE_INVENTORY.csv` contains 29 rows:
- 26 individually identified cells from the historical checkpoint (AC-N1: 11 methods, AC-N2: 6, AC-N3: 6, AC-N4: 3), all flagged EXIST BUT LACK PROVENANCE, NOT REUSABLE. The scenario IDs are exact DGP::method pairs read from the checkpoint.
- 3 explicitly labelled aggregate rows (NON_ENUMERATED_AGGREGATE_*) for the 278 Series A remainder, 304 Series B cells of the historical matrix, and the validation-A HAC family. These are not fabricated scenario IDs; they record that the remaining identities are not enumerated in any available artifact, or that the family is non-claim-bearing.
- The exact required method x DGP x beta1 mapping for the 213 claim-bearing cells is preserved byte-for-byte in `EVIDENCE_FILES/ci_coverage/AC11_CLASSIFICATION_MATRIX.json` (SHA-256 1CF642E74B4DB6246B11B8096A60F04AA2085E77AEE70726806456B399EB40FE). The auditor can expand it to 426 cells if needed; no expansion was fabricated here.

### 2.4 Counts (defensible)

- Authoritative required: 556 cells total (278 per series), of which 426 are claim-bearing.
- Valid existing confirmatory results: 0.
- Existing but not attributable to canonical RC2: 26 historical + 275 diagnostic + 42 validation + 3 dev = 346 cells, none creditable.
- Missing with no output at all: all frozen-seed confirmatory cells; in the claim-bearing interpretation, 426. In the historical 304 interpretation, 403 were reported with no output (190 Series A + 213 Series B) and 23 existed without provenance (REPORT, data-auditor).
- Incomplete/failed/unattributable: 26 incomplete historical cells; no confirmatory FAIL exists because no confirmatory run occurred.

### 2.5 Which prior results can be reused

Reusable: Validation A/B Type I error, power, multiple-testing results and the size-validity classification only; documented blocker evidence for subsampling and AC-N12/AC-P10 (Reading B); source/preregistration hash anchors. Not reusable: all CI coverage numbers, because every one comes from a non-frozen protocol.

### 2.6 Exact remaining work

1. Owner decision: designate the acceptance denominator (213 claim-bearing vs 278 including report-only beta1=0.10) and approve the candidate task manifest, which is currently explicitly NOT APPROVED / NOT CANONICAL.
2. Owner governance: can_run_confirmatory = ALLOW and critic signoff APPROVED; Research Status and STOP files may only be changed by the owner. This audit changed none of them.
3. Code-track adjudication: several local runner copies claim canonical status; only `AC11_REVIEW_HANDOFF/02_SOURCE_CODE/run_ac11_confirmatory.py` (SHA-256 DDB5E58C782587E4841192A68182E6B87E19C4F616BE8E967C8AC7D5543F513F) matches the source manifest. Resolve RC2-vs-RC3/RC4 identity before execution.
4. New confirmatory computation under frozen v1.4.0 with fresh seeds 555774268 and 2026112704, b=6, comp_seed(), fail-closed provenance envelope, per-cell checkpoints, 90/95/99 coverage, family rule, clean-room reproduction and final audit.
5. Can any remaining item be closed by analysis alone? No AC-11 coverage acceptance item can be closed by artifact analysis. Only documentation/classification reconciliation items (304 vs 275/278, 213/360/111) are already arithmetically consistent in existing artifacts.

---

## 3. External Gate identity

### 3.1 Full hashes recovered

The previously reported prefixes were incomplete. Full values from local authoritative reports (copied to EVIDENCE_FILES/reports/):

- Expected external Gate: `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`
- Packaged Gate: `84312022F25BE588B9927AD76BCCE95A8C93AE0A391EEAB0746908619EA61CFD`
- Tracked clone variant: `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0`
- External Registry: `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979`
- Registry store: `E4F031C3B2E6CCEC437FAD809B0793B69EC607D7F5D640637B111F94B0327583`

### 3.2 Runtime evidence (DIRECT unless marked)

- Import mechanism (STATIC): `importlib.util.spec_from_file_location("ac11_experiment_gate", _GATE_MODULE_PATH)` in the T1 runner (EVIDENCE_FILES/gate/run_ac11_confirmatory.T1.py, SHA-256 F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC) and the parallel runner (EVIDENCE_FILES/gate/run_ac11_confirmatory_parallel.runtime_files.py, SHA-256 88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0). The dotted-import fallback is not used because the file exists.
- Resolved path (STATIC + REPORT): `D:/ft_userdata/research_platform/experiment_engine/experiment_gate.py`. Three parent levels from the T1 code directory resolve to the project root. Stage16 line 350/619 and Stage19 line 63/179 state that T1 actually loads this file.
- Runtime diagnostic (REPORT): EVIDENCE_FILES/gate/check_imports_out.txt (SHA-256 B27BC29257466607C9D0AD3DC579DE1DC33CA88780E140D71EED260C4B44E159) and check_imports_out2.txt (SHA-256 32CD634EF8CFE21C370123B3DAA89FB2616DCFD1832867A752A908A2256B328D) record the exact gate path.
- Bytecode artifact (DIRECT): EVIDENCE_FILES/gate/experiment_gate.cpython-312.pyc, SHA-256 78185A59610C51A14C7446BB33C062888BC28416B329F2DC2F34053637580EA7. Its CPython 3.12 header source mtime 1796242574 and source size 66292 match the current source exactly; bytecode timestamp 2026-12-02 23:16:39. This proves a CPython 3.12 process imported/compiled this exact file version, not merely that it is installed.
- Current file (DIRECT): 66,292 bytes, last modified 2026-12-02T23:16:14+03:00, SHA-256 `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`, an exact match to the authoritative full expected hash. Copy: EVIDENCE_FILES/gate/experiment_gate.external.py.

### 3.3 Classification

| Item | Status |
|---|---|
| Packaged Gate source identity | ESTABLISHED (84312022... / D906F28B...) - not the runtime module |
| Actual runtime Gate module identity | ESTABLISHED (qualified): module `ac11_experiment_gate`, path and full hash above |
| Actual loaded file SHA-256 | ESTABLISHED by direct recomputation and matching bytecode metadata; NOT embedded in a runtime log |
| Evidence connecting file to runtime | ESTABLISHED indirectly: static resolution + historical diagnostics + bytecode source match. No live sys.modules snapshot exists. |
| Historical Gate execution result | NOT AVAILABLE. No verdict, token or gate_issued_at record exists. Static BLOCK prediction is not a result. |
| Interpreter/environment | PARTIAL: CPython 3.12 verified; two 3.12.10 venvs exist; which one executed T1 is not established. No active process was present. |
| Module/package version | NOT ESTABLISHED. No __version__ or dist-info; `data_version=v1.3.0-AC11` is a call argument, not a module version. |

No Python process was active during the audit; no Gate was invoked; no process was modified.

---

## 4. RC1 executable ZIP search

Expected SHA-256: `4AA26D15AE4CA93646BC705C72D0DE25215E18210A82389B8B97DCF1FCFEDBBA`.

Search locations and results are enumerated in `RC1_SEARCH_MANIFEST.json`. Summary:
- Recursive local scan of D:/ft_userdata: 1,224 ZIP files hashed with Get-FileHash; zero matches. A separate full sweep hashed 33,384 files; zero matches. Excluded from hashing: virtualenv/site-packages, node_modules, research_data and user_data/data (their ZIP files were already covered by the complete ZIP sweep), and files >=200 MB.
- All project archive, staging, handoff and critic-package directories were inside that scan. Ten meaningful candidates are recorded with exact size and SHA-256; none matches.
- A file named `AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1.zip` DOES exist at `research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1.zip`, 124,996 bytes, SHA-256 `E1E56BC936A49985DDBF03027E7C33A263DAF663153DA0CED30D6E27E3492029`. It is classified FOUND BUT HASH MISMATCH: its name and position match the documented RC1 release ZIP, but its bytes do not match the expected hash. Identity as the original RC1 executable is therefore NOT established. This file was NOT copied or published.
- The hash claim itself is preserved in `EVIDENCE_FILES/rc1/AC11_CRITICAL_REMEDIATION_REPORT.RC1_claim.md` (SHA-256 1547E1D7A8413F439F115EF91A33FB3AA5397BD8ECA83AB86E63DF597A3F6BC0), line 164.
- Local Git repositories: eight worktrees inspected read-only; no tags; no RC1 release branch. The three pinned commits are not present as objects in any local repository (DIRECT, `git cat-file -t`); they exist on the public remote (GitHub API verification).
- Public GitHub: releases API returned `[]`; no tags. No public release asset with the expected hash.
- No archive was executed; no archive was extracted. No binary was published.

Classification: NOT FOUND IN SEARCHED LOCATIONS. This is not a claim that RC1 does not exist globally: owner machines, private cloud storage and email attachments were outside the permitted scope. The expected binary hash cannot be independently recomputed until the original artifact is provided through an authorized channel.

---

## 5. Cross-cutting limitations

1. Local search excluded unrelated personal directories by design; private storage is inaccessible.
2. The three pinned commits exist on the public remote but not in any local Git object store; local commit-level verification was therefore done against fresh clone HEAD 724efe5a and GitHub API responses.
3. No active Python runtime existed; live process identity, sys.modules content and environment variables could not be observed. Environment variable values were never collected. Personal home path segments are redacted in GATE_RUNTIME_IDENTITY.json.
4. No Gate verdict exists; any BLOCK statement remains a static prediction.
5. The scenario IDs for the remaining required cells are available only inside the copied classification matrix; the CSV deliberately does not fabricate per-cell rows beyond the 26 observed checkpoint entries.
6. Validation A/B Type I error and power results are not CI coverage evidence. C06-B, AC-N12 and alternative-method investigations neither completed nor replaced the original CI coverage objective.
7. No hash is claimed for any file not actually hashed. Where a report cites a prefix only, the prefix is labelled as such.

---

## 6. Final status table

| Question | Status | Evidence | Next concrete requirement |
|---|---|---|---|
| A. CI coverage results and remaining work | PARTIALLY RESOLVED | CI_COVERAGE_INVENTORY.csv; CI_COVERAGE_ARTIFACT_MANIFEST.json; 19 copied artifacts; release lock task_count 278 | Owner decision on 213 vs 278 denominator plus governance authorization and a fresh two-series confirmatory run. Analysis alone cannot close any acceptance cell. |
| B. Actual external Gate identity | PARTIALLY RESOLVED | GATE_RUNTIME_IDENTITY.json; external Gate file hash 4126F6A6...; bytecode and import diagnostics | Provide a runtime log or process snapshot recording the loaded module path/hash, and determine the executing interpreter. A Gate verdict does not exist and was not created. |
| C. RC1 executable ZIP | NOT FOUND IN SEARCHED LOCATIONS | RC1_SEARCH_MANIFEST.json; 1,224 ZIP hashes + 33,384 file hashes; named RC1 ZIP FOUND BUT HASH MISMATCH (E1E56BC9...); empty GitHub releases/tags | Supply the original ZIP through an authorized channel for hash recomputation, or provide an exact storage location. |

---

## 7. Evidence handoff for independent verification

- Package root: `D:/ft_userdata/AC11_LOCAL_FORENSIC_PUBLISH/audit_handoff/AC11_LOCAL_FORENSIC_2026-12-04/`
- Canonical RC2 source commit: `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`
- Part 7C handoff commit: `655d72d35aed8d065610570f8fde09e4ca4afb9b`
- Part 7D audit commit / current remote main HEAD: `724efe5a9ebf5d53340e9eef0714a15d6e1bae08`
- Key hashes: external Gate `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`; packaged Gate `84312022F25BE588B9927AD76BCCE95A8C93AE0A391EEAB0746908619EA61CFD`; RC1 expected `4AA26D15AE4CA93646BC705C72D0DE25215E18210A82389B8B97DCF1FCFEDBBA`; STOP `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D`.
- Runtime module: `ac11_experiment_gate`; file `D:/ft_userdata/research_platform/experiment_engine/experiment_gate.py`; 66,292 bytes; bytecode SHA `78185A59610C51A14C7446BB33C062888BC28416B329F2DC2F34053637580EA7`.
- CI scenario status: 26 historical non-creditable DGP::method cells in the CSV; 0 creditable; 426 claim-bearing required cells (213 per series); 556 including report-only cells.
- All copied evidence files preserve original bytes and are listed in SHA256SUMS.txt. Generated files (this report, README, CSV, JSON manifests, checksum file, instructions) are explicitly identified as new analysis artifacts, not independent evidence.
