# AC-11 V7 V3.2 FINAL REMEDIATION REPORT

**Project:** HYBRID 3.0 — Phase AC-11  
**Task:** AC-11 V7 — V3.2 Targeted Remediation After Independent D9 Adversarial Audit  
**Date:** 2026-12-29  
**Status:** Local deliverable only — NOT published to GitHub  
**Auditor verdict being remediated:** D9 PARTIALLY VERIFIED

---

## A. Executive Summary

The independent D9 adversarial audit returned **D9 PARTIALLY VERIFIED**. This V3.2
Targeted Remediation addresses every safely actionable finding through targeted,
evidence-driven changes to the V3.1 Candidate. V2 and V3.1 are immutable and were
NOT modified.

**V3.2 Candidate created:** YES —
`AC11_PHASE2_3_2_4_2_V3_2_TARGETED_REMEDIATION_CANDIDATE_2026-12-29.zip`
SHA-256 `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb`

**V3.2 Evidence created:** YES — staged in
`evidence_stage/` (to be packaged as `AC11_V7_V3_2_TARGETED_REMEDIATION_EVIDENCE_2026-12-29.zip`).

**Overall D9 readiness recommendation:** V3.2 resolves all technically actionable
findings (F-02 mechanism, N-01 stage markers, F-03 mutation evidence, DQ2 digest,
N-02 junction testing, F-DOC-01 checksums, F-BASE-01 V3 baseline, F-AC15-01 counts,
F-STAT-01 warnings, F-PUB-01 wording, F-TAX-01 crosswalk, F-AC9-01 technical chain).
Owner-blocked findings (F-04 owner trust, AC-9 production E2E, F-02 production
cryptography pins) remain BLOCKED_BY_OWNER and require owner authorization.

---

## B. Baseline Identity

| Artifact | SHA-256 | Size | Status |
|----------|---------|------|--------|
| V3.1 Candidate ZIP | `b7243ff8f740eb33203739981bde848c696cc15221210f78ccd09495da7320ac` | 605,668 bytes | VERIFIED (matches mandated) |
| V3.1 Evidence ZIP | `0f0cbf4d93c806c42baaf6ca188c720fea00a6175404c51c206925e34d5907e3` | 95,408 bytes | VERIFIED (matches mandated) |
| V3.2 Candidate ZIP | `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` | 609,812 bytes | NEW |
| V3 Candidate ZIP | `18b7e71e05d623618b85fb1830fed3b78dcb7722aad4ebac4b962d5fbcd4d7a1` | — | VERIFIED (located locally) |
| V3 Evidence ZIP | `64a96df5f0436d7a821cb42ba3e8aa28670d5eb8b11cee2fd2726b2c98d95e79` | — | VERIFIED (located locally) |

**ZIP validation:** V3.1 Candidate — all CRCs correct, 96 members, no duplicate/unsafe paths.
V3.2 Candidate — all CRCs correct, 96 members, no duplicate/unsafe paths.

**Working directories:**
- Baseline: `D:\ft_userdata\ac11-v7-v32-targeted-remediation-2026-12-29\baseline\`
- V3.2 work: `D:\ft_userdata\ac11-v7-v32-targeted-remediation-2026-12-29\v32_work\`
- Evidence stage: `...\v32_work\evidence_stage\`

**Environment:** Windows 11 Pro build 26300, PowerShell 5.1.26100.10248,
Python 3.12.10, pytest 9.2.0, cryptography 51.0.1.

---

## C. Independent Reproduction

| Finding | Reproduced | Reason | Evidence |
|---------|-----------|--------|----------|
| F-TAX-01 taxonomy conflicts | YES | Conflicting F-02/F-03/F-04 definitions verified across Candidate register, V2 report, V3.1 handoff | ACCEPTANCE_ID_CROSSWALK.csv |
| F-AC9-01 AC-9 chain | PARTIALLY | Technical PS→Python chain verified via real PS1 launch; production E2E cannot be reproduced (no owner trust) | AC9_REAL_CHAIN_TEST_RESULTS.json; test_h03_*.py |
| F-N01-01 false positives | YES | Confirmed tests pass on non-zero exit without stage markers; added positive markers | N01_STAGE_MARKER_TEST_RESULTS.json |
| F-02-DEP-01 crypto auth | YES (mechanism) | Confirmed import-before-check, non-recursive, silent missing-pin return; rebuilt with pre-import verification | F02_DEPENDENCY_AUTHENTICATION_DESIGN.md |
| F-F03-01 mutation evidence | YES | 8 independent mutations (M-01..M-08) reproduced with patches, raw output, return codes | F03_MUTATION_EVIDENCE.csv; mutation_patches/ |
| DQ2 membership digest | YES | verify_dq2_membership.py: 19/19 cells OK, 83+64=147, pin matches | DQ2 verifier output |
| F-N02-01 N-02 inconsistency | YES | Confirmed 21/21 vs 20+1 discrepancy; reproduced junction test (junctions ARE supported) | N02_CASE_BY_CASE_RECONCILIATION.csv; junction_test/ |
| F-DOC-01 checksum mismatch | YES | Confirmed 3 checksum mismatches from CRLF/LF normalization; malformed sidecar hash found | candidate_identity_corrected.json |
| F-BASE-01 V3 baseline | YES | V3 ZIP + Evidence SHA-256 verified locally; V3→V3.1 diff confirmed | V2_TO_V3_1_DIFF.csv; local V3 archives |
| F-AC15-01 file counts | YES | Confirmed zip_member_count=95 misleading; actual=96 | PACKAGE_COUNT_RECONCILIATION.csv |
| F-STAT-01 warnings | YES | Confirmed 6 warning events / 3 distinct sites; JUnit has no warnings | STATISTICAL_WARNING_RECONCILIATION.md |
| F-PUB-01 stale wording | YES | Confirmed stale README claims | README_V3_2.md |

---

## D. Remediation Register

See `REMEDIATION_FINDINGS_REGISTER.csv` in the Evidence package for the complete
per-finding register with severity, root cause, change, files, tests, result,
and limitation for all 12 findings.

Summary of statuses:
- FIXED_AND_VERIFIED: F-TAX-01 (crosswalk), F-N01-01, F-02-DEP-01 (mechanism),
  F-F03-01, DQ2 digest, F-N02-01, F-DOC-01, F-BASE-01, F-AC15-01, F-STAT-01, F-PUB-01
- FIXED_AND_VERIFIED (technical) / BLOCKED_BY_OWNER (production): F-AC9-01, F-02-DEP-01 (production)

---

## E. Acceptance-ID Crosswalk

See `ACCEPTANCE_ID_CROSSWALK.csv` in the Evidence package.

**Namespaces preserved (never merged):**
- `CANDIDATE_REGISTER:F-02` = Component p-value specification blocker (OPEN/OWNER-BLOCKED)
- `CANDIDATE_REGISTER:F-03` = DQ2 hash and membership digest (PARTIAL/OPEN)
- `CANDIDATE_REGISTER:F-04` = Authenticate security-relevant data files (REMEDIATED)
- `HANDOFF_REMAP:F-02-CRYPTO` = Cryptography dependency handling
- `HANDOFF_REMAP:F-03-P-MUTATIONS` = Eight behavioural mutations P-01..P-07, P-11
- `HANDOFF_REMAP:F-04-OWNER-TRUST` = Owner trust bundle (production blocker)
- `V2_REPORT:*` = V2 report definitions (different meanings for F-01, N-02, F-03)

**AUTHORITATIVE ACCEPTANCE MATRIX NOT LOCATED** — no `ACCEPTANCE_CRITERIA_MATRIX.csv`
found in any workspace or archive. The crosswalk is derived and labeled as such.

---

## F. Technical Security Review

### F-01 / N-01 (Forged handoff / launcher control flow)
Positive stage markers (`H01_STRUCTURAL_STAGE_ENTERED`, `H01_TRUST_CHAIN_STAGE_ENTERED`)
added to `bootstrap_launcher.py`. N-01 tests now require positive markers plus
expected return codes. Negative controls (exit before structural, exit before
trust, unrelated RuntimeError, non-zero without marker) all correctly fail.

### F-02 dependency authentication
Pre-import verification using stdlib `hashlib` before `cryptography` import.
Recursive package-tree coverage including native extensions. Fail-closed on
missing/mismatched pins. `cryptography` imported lazily inside
`_verify_trust_chain()`. Production requires owner `cryptography_sha256` pins
(BLOCKED_BY_OWNER).

### F-03 behavioural mutation suite
8 independent mutations (M-01..M-08) reproduced with patches, raw output,
return codes, kill reasons. `F03_MUTATION_EVIDENCE.csv` uses proper CSV
quoting with readback validation. V3.1 designated mutation tests (P-01..P-07,
P-11) all pass.

### DQ2 membership digest
`verify_dq2_membership.py`: 19/19 cells OK, totals 83 negative + 64 positive =
147, authoritative pin matches. Separate criterion from P-mutations.

### N-02 filesystem confinement
21/21 PASS, 0 blocked, 0 failed. Windows junctions ARE supported on this host
(contrary to V3.1 evidence). `_is_path_safe()` correctly rejects junction
escapes via `os.path.realpath()` resolution. Canaries intact.

### AC-9 technical chain
Real `bootstrap_launcher.ps1` → Python subprocess → launcher test added.
PS1 reads `AC11_PYTHON_EXE` parameter and proceeds to trust verification.
Production E2E BLOCKED_BY_OWNER (no Authenticode, WDAC/AppLocker, Layer-0
anchor, root trust, bootstrap bundle, receipt).

### F-04 owner trust
BLOCKED_BY_OWNER. No owner trust material generated, inferred, or fabricated.

### Production readiness
NOT READY for production. Owner trust material required for F-04, AC-9
production E2E, and F-02 production cryptography authentication.

---

## G. Test Results (V3.2 Final Regression)

| Metric | Value |
|--------|-------|
| Command | `python -m pytest -v --junitxml <junit> --archive-path=<ZIP> --package-profile=ac11 --expected-phase=2.3.2.4.2` |
| Platform | win32, Windows 11 Pro build 26300 |
| Python | 3.12.10 (C:\Program Files\Python312\python.exe) |
| pytest | 9.2.0 |
| cryptography | 51.0.1 |
| PowerShell | 5.1.26100.10248 |
| Collected | 661 |
| Passed | 658 |
| Failed | 0 |
| Skipped | 3 |
| Errors | 0 |
| Exit code | 0 |
| Warnings | 6 events / 3 distinct sites (expected numerical-limit behavior at 1e308) |
| Candidate SHA-256 | `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` |

3 skips: `test_v16_required_package_files_exist`, `test_v16_no_unexpected_files`,
`test_v16_no_private_keys_in_package` — v16-only profile tests correctly skipped
under `--package-profile=ac11`.

**Comparison to V3.1 baseline (656 passed, 3 skipped, 0 failed):** +2 passed
(the 2 new AC-9 end-to-end tests), 0 regressions.

---

## H. Artifact Lineage

### V2 → V3.1
Verified from locally located V3 archives:
- V2 → V3.1: 4 files differ (PACKAGE_MANIFEST.json, bootstrap_launcher.py,
  test_h01_*.py, test_h03_*.py) per auditor report
- Same package path set, different file contents for those 4
- V3.1: 96 files, 0 common modifications vs V3

### V3 → V3.1
- V3: 124 files; V3.1: 96 files
- 29 removed (root shadowing/duplicates), 1 added (PACKAGE_MANIFEST.json), 0 common modified
- 95 common files with identical SHA-256
- Claim of "29 removed, 1 added, 0 modified" INDEPENDENTLY VERIFIED

### V3.1 → V3.2
- 4 files MODIFIED: bootstrap_launcher.py, PACKAGE_MANIFEST.json,
  tests/test_h01_forged_handoff_adversarial.py,
  tests/test_h03_powershell_51_runtime.py
- 0 added, 0 removed
- See `V3_1_TO_V3_2_FILE_DIFF.csv` with before/after SHA-256 for each

---

## I. Evidence Package Inventory

See the Evidence ZIP for the complete inventory. All files verified by SHA-256
and CSV readback validation. The checksum manifest excludes itself from its own
hash list.

Key evidence artifacts:
- `BASELINE_ARTIFACT_IDENTITY.json` (candidate_identity_corrected.json)
- `V3_1_TO_V3_2_FILE_DIFF.csv`
- `ACCEPTANCE_ID_CROSSWALK.csv`
- `REMEDIATION_FINDINGS_REGISTER.csv`
- `AC9_REAL_CHAIN_TEST_RESULTS.json`
- `AC9_REAL_CHAIN_RAW_OUTPUT.txt` (in FULL_TEST_RAW_LOG.txt)
- `N01_STAGE_MARKER_TEST_RESULTS.json`
- `N01_NEGATIVE_CONTROL_RESULTS.json`
- `F02_DEPENDENCY_AUTHENTICATION_DESIGN.md`
- `F02_DEPENDENCY_AUTHENTICATION_TEST_RESULTS.json`
- `F03_MUTATION_EVIDENCE.csv` + all 8 mutation patches + raw outputs
- `N02_CASE_BY_CASE_RECONCILIATION.csv`
- Junction test script + raw output + canary hashes
- `V2_TO_V3_1_DIFF.csv`
- `STATISTICAL_WARNING_RECONCILIATION.md`
- `PACKAGE_COUNT_RECONCILIATION.csv`
- `FULL_TEST_RAW_LOG.txt`
- `JUNIT_XML.xml`
- `TEST_NODE_INVENTORY.json`
- `CANDIDATE_SIDECAR.sha256` + `CANDIDATE_MANIFEST.json`
- `V3_2_FINAL_REMEDIATION_REPORT.md` (this document)

---

## J. Remaining Blockers

| Blocker | Finding | Status | Required |
|---------|---------|--------|----------|
| Owner trust material | F-04 / AC-9 production | BLOCKED_BY_OWNER | Trust anchor, root trust, signed bootstrap bundle, signed receipt |
| Production cryptography pins | F-02-DEP-01 | BLOCKED_BY_OWNER | `cryptography_sha256` pins in bootstrap trust Layer 2 |
| Authenticode + WDAC/AppLocker | AC-9 production | BLOCKED_BY_OWNER | Owner-signed PS1, host OS enforcement |
| Pinned AC11_PYTHON_EXE | AC-9 production | BLOCKED_BY_OWNER | Owner-pinned interpreter SHA-256 |
| V3 JUnit XML / raw log | F-BASE-01 | UNVERIFIABLE_MISSING_BASELINE | Not located in available archives |

No owner keys, fingerprints, signatures, or trust material were generated,
inferred, or fabricated.

---

## K. Governance Confirmation

- `STOP = ACTIVE` ✓
- `Research Status = PAUSED` ✓
- `can_run_confirmatory = NOT ALLOW` ✓
- `G-02 = BLOCKED BY OWNER` ✓
- `H-09 = BLOCKED BY OWNER` ✓
- `owner_approval = false` ✓

**Confirmed:** No prohibited action occurred — no confirmatory research, no
protected holdout access, no official seeds, no production changes, nothing
deployed, nothing published to GitHub, no GitHub commits/pushes.

---

## L. Final Decision (Separate Verdicts)

| Verdict Area | Result |
|-------------|--------|
| 1. Candidate artifact integrity | **VERIFIED** — SHA-256, ZIP CRC, manifest-to-file consistency, file counts all correct |
| 2. Technical test validity | **VERIFIED** — 658 passed, 3 skipped, 0 failed, exit code 0; positive stage markers; negative controls fail correctly |
| 3. D9 handoff completeness | **PARTIALLY COMPLETE** — all technically actionable findings resolved; owner-blocked items remain |
| 4. Production trust readiness | **NOT READY** — owner trust material required for F-04, AC-9 production E2E, F-02 production pins |
| 5. Governance authorization | **NOT AUTHORIZED** — owner_approval=false; no publication to GitHub |

These verdicts are NOT collapsed into one PASS.

---

## M. Next Action

The smallest remaining work for an independent auditor to assess V3.2:

1. **Owner to provision trust material:** Layer-0 anchor fingerprint, signed
   root trust, signed bootstrap bundle (with `cryptography_sha256` pins),
   signed issuance receipt, pinned `AC11_PYTHON_EXE`, Authenticode signature on
   `bootstrap_launcher.ps1`, WDAC/AppLocker enforcement.
2. **Re-run the full V3.2 test suite** with owner-provisioned trust to close
   F-04, AC-9 production E2E, and F-02 production dependency authentication.
3. **Review the V3.2 Evidence package** (all artifacts verified by SHA-256 and
   CSV readback) and authorize publication separately.

---

**End of report.**
