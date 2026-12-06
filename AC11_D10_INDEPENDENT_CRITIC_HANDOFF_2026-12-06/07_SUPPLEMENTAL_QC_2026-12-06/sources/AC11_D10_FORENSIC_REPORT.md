# HYBRID 3.0 AC-11 — WORKSTREAM A (D10) FORENSIC AND EVIDENCE INTEGRITY REPORT

**Scope:** A1–A6 (read-only forensic investigation). No files modified, no confirmatory runners executed, no RNG invoked, no ExperimentGate invoked. All hashing performed in-memory on raw file bytes (EOL-sensitive).

---

## Objective

Perform a read-only forensic reconciliation of the AC-11 D10 evidence: (A1) PowerShell line-count reconciliation of the Owner Decisions Log; (A2) M-04 four-copy reconciliation with line/byte-level diff; (A3) complete manifest inventory across six search roots; (A4) module integrity against declared manifests for RC2 and RC3-era bundles; (A5) current generator (make_manifest.py) digest verification and current six-file digest; (A6) corrected D10 forensic evidence conclusion table separating directly verified facts from reproduced, externally supported, incomplete, and not-established claims.

---

## Files Inspected (exact absolute paths)

### A1 — Owner Decisions Log
- D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md

### A2 — M-04 four copies (all exist)
1. D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md
2. D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md
3. D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md
4. D:\ft_userdata\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md

### A3 — Manifest search roots (all exist; 6 roots)
- D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\
- D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\
- D:\ft_userdata\AC11_D10_unpacked\
- D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\
- D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\
- D:\ft_userdata\research_staging\__audit_bundle\code\

### A4 — Module bundles
- RC2 expected bundle: D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\
- Duplicate evidence: D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\
- RC3-era bundle: D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\

### A5 — Generator
- D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\make_manifest.py
- Generator target staging dir: D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING_REMEDIATED\code\
- Generator output: D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING_REMEDIATED\SHA256_MANIFEST_REMEDIATED.json

---

## Exact Hashes and Paths

### A1 — AC11_OWNER_DECISIONS_LOG.md (single file)
| Field | Value |
|---|---|
| Exact path | D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md |
| Size (bytes) | 47,779 |
| Whole-file SHA-256 | B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13 |
| CRLF byte pairs (0x0D 0x0A) | 0 |
| Standalone LF (0x0A not preceded by 0x0D) | 597 |
| Standalone CR (0x0D not followed by 0x0A) | 0 |
| Final two bytes (hex) | 0A 0A |
| Genuine trailing blank line ("\n\n" = two terminal LFs) | TRUE |
| Single terminal LF after non-empty final record | FALSE (file ends in "\n\n") |
| Get-Content object count | 597 |
| Empty Get-Content objects | 205 |
| Non-empty Get-Content objects | 392 |
| Last object empty | TRUE |

**Verification vs previously reported values:** 47,779 bytes ✓; SHA-256 B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13 ✓; 597 LF terminators ✓; 597 Get-Content objects ✓; 392 non-empty / 205 empty ✓; last object empty ✓. **All previously reported values are confirmed.**

Critical distinction confirmed by measurement: the file ends in `0A 0A` (`\n\n`), i.e. a genuine trailing blank line. PowerShell's `Get-Content` does NOT emit a trailing empty object for a single terminal LF after non-empty content (measured FALSE here); the empty trailing object present is consistent with the genuine `\n\n`. Therefore the claim "every terminal LF adds an empty Get-Content object" is false and was correctly not applied.

---

### A2 — M-04 four-copy reconciliation

| Copy | Path | Size (bytes) | Whole-file SHA-256 | Group | Line endings | Line count |
|---|---|---|---|---|---|---|
| 1 | D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md | 14,084 | 10786188D8E3B5199C3AE497584CE9CF73CDE1FE1EACE730F98E92D3C52F8AE2 | Group 1 (10786188...) | LF only (CRLF=0, CR=0) | 186 |
| 2 | D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md | 14,058 | A49170DACEBF7848D577F0177D75DAE97D4A8D854D65B3AAC70C9590D6ECEB25 | Group 2 (a49170da...) | LF only | 186 |
| 3 | D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md | 14,084 | 10786188D8E3B5199C3AE497584CE9CF73CDE1FE1EACE730F98E92D3C52F8AE2 | Group 1 | LF only | 186 |
| 4 | D:\ft_userdata\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md | 14,058 | A49170DACEBF7848D577F0177D75DAE97D4A8D854D65B3AAC70C9590D6ECEB25 | Group 2 | LF only | 186 |

**Grouping confirmed:** copies 1 & 3 are byte-identical (Group 1, SHA 10786188..., R1 line-38 hash). Copies 2 & 4 are byte-identical (Group 2, SHA a49170da..., R2 line-38 hash). Size delta Group1−Group2 = +26 bytes (14,084 vs 14,058).

**Line-by-line comparison (Group 1 copy 1 vs Group 2 copy 2):**
- Both files: 186 lines, LF-only endings. **No lines added or removed.**
- Changed lines: **31, 38, 59, 60, 61** (five lines). The claim that "variants differ only in line 38" is **FALSE**.

| Line | Group 1 (copy 1, R1 = ddb5e58c...) | Group 2 (copy 2, R2 = f9601335...) | Nature of difference |
|---|---|---|---|
| 31 | `... DGP_SIZE_VALID_CI, lines 491, 500, 509 ...` | `... DGP_SIZE_VALID_CI, lines 469, 478, 487 ...` | Same-length digit substitutions (491→469, 500→478, 509→487) |
| 38 | `... SHA-256 ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f (canonical RC2, verified).` | `... SHA-256 f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec.` | Hash R1→R2 **plus** insertion of qualifier ` (canonical RC2, verified)` (26 bytes) in Group 1. Pinned commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` identical in both. |
| 59 | `... run_ac11_confirmatory.py line 491 ...` | `... run_ac11_confirmatory.py line 469 ...` | Same-length digit substitution |
| 60 | `... run_ac11_confirmatory.py line 500 ...` | `... run_ac11_confirmatory.py line 478 ...` | Same-length digit substitution |
| 61 | `... run_ac11_confirmatory.py line 509 ...` | `... run_ac11_confirmatory.py line 487 ...` | Same-length digit substitution |

**Line-length check:** only line 38 differs in length (Group 1 = 220, Group 2 = 194, delta = 26). Lines 31, 59, 60, 61 have identical lengths in both groups (same-length substitutions).

**Byte-level difference:** The entire 26-byte file-size delta is accounted for by line 38's inserted qualifier ` (canonical RC2, verified)` in Group 1. Lines 31, 59, 60, 61 are same-length substitutions (digit changes only: 8 substituted byte positions in line 31; 8 across lines 59–61). Because Group 1 inserts 26 bytes at line 38, every byte after line 38 is shifted by +26 in Group 1 relative to Group 2, so a raw positional (same-offset) byte comparison is not alignment-meaningful; the real differences are the five changed lines identified above.

**Byte-level difference positions within changed lines (same-length substitutions):**
- Line 31: "491, 500, 509" vs "469, 478, 487" → 8 substituted byte positions (491→469 = 2; 500→478 = 3; 509→487 = 3).
- Line 59: "line 491" vs "line 469" → 2; Line 60: "line 500" vs "line 478" → 3; Line 61: "line 509" vs "line 487" → 3 (8 total).
- Line 38: hash ddb5e58c...513f vs f9601335...353ec (two distinct 64-hex hashes) + 26-byte inserted qualifier.

---

### A3 — Complete manifest inventory

**Search result:** All 6 search roots exist. `__audit_bundle\code\` contained ZERO manifest-named files. Files matching `*manifest*` (case-insensitive) enumerated below.

#### JSON source-code SHA-256 manifests (the actual manifest files)

| # | Exact absolute path | File name | Size (bytes) | Whole-file SHA-256 | Embedded `_manifest_hash` | Manifest type | NTFS file identity |
|---|---|---|---|---|---|---|---|
| 1 | D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json | AC11_SOURCE_MANIFEST_SHA256.json | 932 | DA703AF188ED7611755B69D6609A3DC75D6FF34D4B5B051FAC67ADDD3E2E1B62 | e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b | Source-code SHA-256 manifest (9 module entries) | NTFS file ID ...0004000000028f0d |
| 2 | D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\SHA256_MANIFEST.json | SHA256_MANIFEST.json | 932 | DA703AF188ED7611755B69D6609A3DC75D6FF34D4B5B051FAC67ADDD3E2E1B62 | e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b | Source-code SHA-256 manifest (9 module entries) | NTFS file ID ...0004000000028f0e |
| 3 | D:\ft_userdata\AC11_D10_unpacked\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json | AC11_SOURCE_MANIFEST_SHA256.json | 932 | DA703AF188ED7611755B69D6609A3DC75D6FF34D4B5B051FAC67ADDD3E2E1B62 | e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b | Source-code SHA-256 manifest (9 module entries) | NTFS file ID ...000b00000004cf39 |
| 4 | D:\ft_userdata\AC11_D10_unpacked\05_SEEDS_AND_MANIFESTS\SHA256_MANIFEST.json | SHA256_MANIFEST.json | 932 | DA703AF188ED7611755B69D6609A3DC75D6FF34D4B5B051FAC67ADDD3E2E1B62 | e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b | Source-code SHA-256 manifest (9 module entries) | NTFS file ID ...000b00000004cf3c |
| 5 | D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json | SHA256_MANIFEST.json | 835 | A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D | 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba | Source-code SHA-256 manifest (8 module entries) | distinct root (ID not queried) |
| 6 | D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\SHA256_MANIFEST.json | SHA256_MANIFEST.json | 835 | A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D | 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba | Source-code SHA-256 manifest (8 module entries) | distinct root (ID not queried) |

#### Manifest-type documents (non-JSON, name contains MANIFEST; identical in D10_FORMSIC and D10_unpacked)
- 02_MANIFEST_VERIFICATION.md (17,793 bytes, SHA 52AF5DF022898ED30FAAC22C60DE707638EA59C950FA953BB8C3B6C2CD95BB0B)
- 02_VERIFY_MANIFESTS.ps1 (4,565 bytes, SHA 0C12CCA490AF8B572CFF8662EBCC85D7A7A7A44F8F4DF7C9F051308BDF5495C2)
- TRACK_P_PREREG_MANIFESTS.md (25,766 bytes, SHA 0E8F121E8175ED910EB92EF94361A62841D5CBC62A4CD3617C46883A480B3C79)
- TRACK_S_MANIFEST_CHECK.csv (6,059 bytes, SHA A557B2BAF8C45CE2F1C642F2634156DF70AC076DD2CCBD72C2698307CD0D5A01)
- ac11_runner_common.py_task_identity_and_manifest.md (3,138 bytes, SHA 066DDAF49A970A9B13F3F348FADF5F07FDB1F9C9FC9D3F4A40DC59EF77BA4707)
- test_manifest_gate.py (10,399 bytes, SHA FCC33AE33449118ADD7F36A1511453A4C95FB8F11EAA33654CFB7A7578755444 — D10_unpacked only, under 06_TESTS)

#### Two distinct manifest identities
- **932-byte / whole-file DA703AF1... / embedded `_manifest_hash` = e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b** (RC3-era manifest; 9 module entries incl. `hypothesis_registry.py`; `run_ac11_confirmatory.py` = ddb5e58c R1). Copies: #1–#4.
- **835-byte / whole-file A8BD608E... / embedded `_manifest_hash` = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba** (RC2 manifest; 8 module entries; `run_ac11_confirmatory.py` = f9601335 R2). Copies: #5–#6.

**NTFS file identity (critical):** `fsutil file queryFileId` shows the four 932-byte manifests (#1–#4) have FOUR DISTINCT NTFS file IDs (…28f0d, …28f0e, …4cf39, …4cf3c) despite identical size and content. They are separate files, NOT hard links. **Do not group files by size and embedded hash alone; enumerate all paths.**

#### Summaries

1. **Physical paths summary:** 6 JSON manifest files across roots #1, #2, #3 (D10_unpacked only), #4 (DUP only), #5 (RC2 bundle only). Root #6 (`__audit_bundle\code\`) had none. Manifest-type documents appear identically in both D10_FORMSIC and D10_unpacked (same sizes/hashes).
2. **NTFS file records summary:** 4 distinct NTFS identities for the DA703AF1/932-byte group; 2 additional distinct identities for the A8BD608E/835-byte group (different roots).
3. **Whole-file SHA-256 identities summary:** 2 distinct identities — DA703AF1… (×4 copies) and A8BD608E… (×2 copies).
4. **Embedded manifest digest identities summary:** 2 distinct identities — e86c052e… (×4 copies) and 28913cf6… (×2 copies).

#### Discrepancy resolution (A3) — PARTIAL / NOT FULLY TRACEABLE

Previously reported group counts 41, 8, 26, 3, 3, 3, 2, 4 (sum 90) vs 83 verified copies; Group 1: 20 vs 21 paths; Group 3: 28 vs 26 copies.

**This cannot be fully resolved from the six searched roots.** `02_VERIFY_MANIFESTS.ps1` and `TRACK_S_MANIFEST_CHECK.csv` reveal that copies exist across many ADDITIONAL roots outside the six searched: `AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04` (with `SHA256SUMS.txt` and `CI_COVERAGE_ARTIFACT_MANIFEST.json`), `research_staging/AC11_CI_COVERAGE_STAGING/`, `user_data/AC11_DEFERRAL_EVIDENCE_20261127/`, `AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1/`, `tmp_ac11_verify_final_20261202_004626/`, `wt_stage20/`. A full copy-ecosystem enumeration was not possible within scope. Therefore:

- Full inventory status: **PARTIAL / NOT FULLY TRACEABLE** (enumerated 6 roots completely; additional copy roots known to exist but not enumerated).
- Group 1 (20 vs 21 paths) and Group 3 (28 vs 26) discrepancies: **unresolved** without enumerating all copy roots.

Status of A3 search roots: all 6 roots accessed successfully; no access-denied or enumeration failures within the six roots. Limitation: copy ecosystem extends beyond the six roots.

---

### A4 — Module integrity (declared modules vs bundles)

Declared modules (8): `stats_ac_ci.py`, `dgp_ac.py`, `runner_ac_ci.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `dev_tasks.py`, `ac11_runner_common.py`, `run_main_wrapper.py`.

`runner_ac_ci.py`: **NOT LOCATED** in any of the three bundles (RC2, DUP, RC3) — confirmed absent in all three. (Note: it is present in the generator's staging dir, see A5.)

Declared hashes: two manifests exist.
- Manifest B (835-byte, whole-file A8BD608E…, the RC2 bundle's own `SHA256_MANIFEST.json`): `ac11_runner_common.py=df4ca44c…`, `dev_tasks.py=0088ce79…`, `dgp_ac.py=dd2aa58c…`, `run_ac11_confirmatory.py=f9601335… (R2)`, `run_ac11_confirmatory_parallel.py=88e1d4f4…`, `run_main_wrapper.py=52d234be…`, `stats_ac.py=f0491342…`, `stats_ac_ci.py=c2840c37…`.
- Manifest A (932-byte, whole-file DA703AF1…): `ac11_runner_common.py=444338fd…`, `dev_tasks.py=0088ce79…`, `dgp_ac.py=dd2aa58c…`, `hypothesis_registry.py=ae290d3c…`, `run_ac11_confirmatory.py=ddb5e58c… (R1)`, `run_ac11_confirmatory_parallel.py=6b189785…`, `run_main_wrapper.py=52d234be…`, `stats_ac.py=f0491342…`, `stats_ac_ci.py=e242a294…`.

Actual module hashes measured:

| Module | RC2 bundle actual (size) | RC3 bundle actual (size) | DUP actual (size) | Declared (Manifest B, RC2) | Declared (Manifest A, RC3-era) |
|---|---|---|---|---|---|
| stats_ac_ci.py | C2840C37… (56,108) | E242A294… (58,165) | C2840C37… (56,108) | c2840c37… | e242a294… |
| dgp_ac.py | DD2AA58C… (16,036) | DD2AA58C… (16,036) | DD2AA58C… (16,036) | dd2aa58c… | dd2aa58c… |
| runner_ac_ci.py | ABSENT | ABSENT | ABSENT | (not listed) | (not listed) |
| run_ac11_confirmatory.py | F9601335… (53,474) | DDB5E58C… (65,320) | F9601335… (53,474) | f9601335… (R2) | ddb5e58c… (R1) |
| run_ac11_confirmatory_parallel.py | 88E1D4F4… (100,918) | 6B189785… (112,375) | 88E1D4F4… (100,918) | 88e1d4f4… | 6b189785… |
| dev_tasks.py | 0088CE79… (4,386) | 0088CE79… (4,386) | 0088CE79… (4,386) | 0088ce79… | 0088ce79… |
| ac11_runner_common.py | DF4CA44C… (26,901) | 444338FD… (50,041) | DF4CA44C… (26,901) | df4ca44c… | 444338fd… |
| run_main_wrapper.py | 52D234BE… (307) | 52D234BE… (307) | 52D234BE… (307) | 52d234be… | 52d234be… |

Per-module status (using each bundle's applicable declared manifest; RC2 bundle carries Manifest B internally; RC3 bundle carries no local manifest but its actuals reproduce Manifest A):

| Module | Status |
|---|---|
| stats_ac_ci.py | HASH MATCH — EXPECTED BUNDLE PATH (RC2 C2840C37 = Manifest B). External identical copy in DUP. RC3 version differs (E242A294 = Manifest A). |
| dgp_ac.py | HASH MATCH — EXPECTED BUNDLE PATH (all bundles DD2AA58C = both manifests). External identical copy in DUP. |
| runner_ac_ci.py | NOT LOCATED IN SEARCHED ROOTS (absent from all 3 bundles). |
| run_ac11_confirmatory.py | HASH MATCH — EXPECTED BUNDLE PATH (RC2 F9601335 = Manifest B R2). External identical copy in DUP. RC3 version DDB5E58C = Manifest A R1. |
| run_ac11_confirmatory_parallel.py | HASH MATCH — EXPECTED BUNDLE PATH (RC2 88E1D4F4 = Manifest B). External identical copy in DUP. RC3 version differs. |
| dev_tasks.py | HASH MATCH — EXPECTED BUNDLE PATH (0088CE79 = both manifests). External identical copy in DUP; RC3 identical. |
| ac11_runner_common.py | HASH MATCH — EXPECTED BUNDLE PATH (RC2 DF4CA44C = Manifest B). External identical copy in DUP. RC3 version 444338FD = Manifest A. **EXISTS in all 3 bundles** — directly contradicts the prior claim of "two missing ac11_runner_common.py versions." |
| run_main_wrapper.py | HASH MATCH — EXPECTED BUNDLE PATH (52D234BE = both manifests). External identical copy in DUP; RC3 identical. |

**Previous claim assessment ("15/17 hash matches and two missing ac11_runner_common.py versions"):** NOT supported by direct evidence. `ac11_runner_common.py` exists in all three bundles and matches its declared hash in each. Do NOT upgrade to 17/17. Accurate statement per direct evidence: all 7 located declared modules in the RC2 bundle match Manifest B (7/7 HASH MATCH — EXPECTED BUNDLE PATH), each with a byte-identical external copy in DUP; `runner_ac_ci.py` is not located in any bundle; RC3 bundle actuals reproduce Manifest A (9/9 including `hypothesis_registry.py`, which was verified = ae290d3c…). The "two missing" and "15/17" figures are incorrect.

Search limitations: declared-hash source for RC3 bundle is Manifest A (external to the bundle; RC3 bundle has no local `SHA256_MANIFEST.json`). `runner_ac_ci.py` absent from bundles but present in generator staging dir (A5).

---

### A5 — Current generator digest

**Generator:** `D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\make_manifest.py`
- Size: 1,102 bytes ✓ (matches declared 1,102)
- SHA-256: 970338FF4FC02367468D1A6C053FB0E8A91C6AA7FCC5C69C4A45ABA5D49D459A ✓ (matches declared)

**Generator logic (read only, NOT executed):** `files = [stats_ac_ci.py, dgp_ac.py, runner_ac_ci.py, run_ac11_confirmatory.py, run_ac11_confirmatory_parallel.py, dev_tasks.py]`. Digest = SHA-256 over `sorted(files)`, where for each file the file's SHA-256 hex (UTF-8) is appended followed by `b"\0"` (including a trailing `\0` after the last file). `code_dir` = `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING_REMEDIATED\code`; output written to `…\SHA256_MANIFEST_REMEDIATED.json`.

**`runner_ac_ci.py` existence:** Absent from all three bundles (RC2/DUP/RC3). **FOUND** in the generator's target staging dir: `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING_REMEDIATED\code\runner_ac_ci.py` (27,015 bytes, SHA-256 `977dcad9ba838dda0d795748c4254986fc6efe7972dc9dced837b2cab0855ae3`).

**Staging dir exists** (`True`). All six input files present in staging (these are distinct versions from both RC2 and RC3 bundles):

| File | Staging size | Staging SHA-256 |
|---|---|---|
| dev_tasks.py | 2,531 | 47011ca000905977daf374a8e5871f2cfe9c3e82cc99a4b39279732dc461d97f |
| dgp_ac.py | 15,710 | 13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03 |
| run_ac11_confirmatory.py | 42,867 | a07d7d60c6dd848e25ce50de22bb064146639e0c6554213c67d53a040527d7c5 |
| run_ac11_confirmatory_parallel.py | 75,771 | 00be163a48f692a152359183fd02714b92b78e7bb334850147f8f58aa5ef27cd |
| runner_ac_ci.py | 27,015 | 977dcad9ba838dda0d795748c4254986fc6efe7972dc9dced837b2cab0855ae3 |
| stats_ac_ci.py | 61,700 | c5c5e64c0d8672a6a250e9884f9d1f32aa19b769262a5f226b0fdff6f2e3018d |

**Current six-file digest computation** (from actual staging file hashes, sorted, each + `\0`, including trailing; computed in memory, generator NOT executed):
- `b869d953a7961c959fbb6c5588ee4f1852f069f206e51bfd5fd22ea2c629958d`

**SHA256_MANIFEST_REMEDIATED.json** (4,358 bytes) declares `_manifest_hash = 748e3444dd9d088cc79273ad9b5c9668f03a9c763a33bd530c2c710d3d64a595` and is **self-consistent** (recomputed digest over its own declared hashes = identical `748e3444…`). However, 3 of its 6 declared hashes do **NOT** match the actual current staging files:
- `run_ac11_confirmatory.py`: declared `7be2ebc9d657677c3051ec35409130db8764499a8f5c579475a1d7e7af0b0604` vs actual `a07d7d60c6dd848e25ce50de22bb064146639e0c6554213c67d53a040527d7c5` → **MISMATCH**
- `run_ac11_confirmatory_parallel.py`: declared `fb407efa9197918dd3712b183514130eadc360aaed740dc12568d3a46ec5e634` vs actual `00be163a48f692a152359183fd02714b92b78e7bb334850147f8f58aa5ef27cd` → **MISMATCH**
- `runner_ac_ci.py`: declared `82b1a03ac735bc63ef4f3c3613f3dabb15c1fe3268c8b6c85c661fdd7b31f5bf` vs actual `977dcad9ba838dda0d795748c4254986fc6efe7972dc9dced837b2cab0855ae3` → **MISMATCH**
- `dev_tasks.py`, `dgp_ac.py`, `stats_ac_ci.py`: MATCH actual staging files.

So the remediated manifest describes a different (older) version of 3 files than currently on disk → integrity break between the generator's output manifest and the current staging files.

**A5 sub-results:**
1. Historical RC2 digest reproducibility: **TRUE** — recomputed SHA-256 over actual RC2 bundle module hashes = `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` = Manifest B `_manifest_hash`. ✓
2. Historical RC3-era digest reproducibility: **TRUE** — recomputed SHA-256 over actual RC3 bundle module hashes (9 modules incl. `hypothesis_registry.py`) = `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` = Manifest A `_manifest_hash`. ✓
3. Current six-file digest computation: **computable now** = `b869d953a7961c959fbb6c5588ee4f1852f069f206e51bfd5fd22ea2c629958d` (staging; all 6 files present). Earlier it was not computable from the 3 bundles because `runner_ac_ci.py` was absent there.
4. Current six-file source identity: make_manifest.py targets staging dir `AC11_CI_COVERAGE_STAGING_REMEDIATED\code` (exists, NOT the RC2/RC3 bundles). Staging files are distinct versions from both bundles.
5. Historical release authenticity: RC2 and RC3 release manifests are authentic (reproducible from actual bundle files). The remediated manifest (current generator output) is self-consistent but NOT authentic to the current staging files (3 of 6 declared hashes mismatch actual files).

---

### A6 — D10 forensic conclusion

Corrected evidence table. Statuses: **Directly verified** (measured in this investigation) / **Reproduced from declared values** (matches a declared manifest/hash) / **Supported only by an external identical copy** (byte-identical copy elsewhere) / **Incomplete** / **Not established**.

| # | Finding | Detail (path / hash / size / lines) | Status |
|---|---|---|---|
| A1-1 | Owner Decisions Log size | 47,779 bytes | Directly verified |
| A1-2 | Owner Decisions Log SHA-256 | B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13 | Directly verified |
| A1-3 | Line endings | CRLF=0, standalone LF=597, standalone CR=0 | Directly verified |
| A1-4 | Final two bytes | 0A 0A | Directly verified |
| A1-5 | Trailing blank line | Genuine `"\n\n"` (TRUE); single-terminal-LF rule not applicable | Directly verified |
| A1-6 | Get-Content objects | 597 total; 205 empty; 392 non-empty; last empty | Directly verified |
| A1-7 | Prior reported values | All confirmed (size, SHA, 597 LF, 597 objects, 392/205, last empty) | Directly verified |
| A2-1 | Four-copy paths & existence | All 4 exist; exact paths listed above | Directly verified |
| A2-2 | Copy sizes & SHA-256 | G1 (copies 1,3): 14,084 / 10786188… ; G2 (copies 2,4): 14,058 / a49170da… | Directly verified |
| A2-3 | Line endings | Both groups LF-only, 186 lines, CRLF=0, CR=0 | Directly verified |
| A2-4 | Changed lines | 31, 38, 59, 60, 61 (FIVE lines — NOT only line 38) | Directly verified |
| A2-5 | Line 31 | G1 `lines 491, 500, 509` vs G2 `lines 469, 478, 487` | Directly verified |
| A2-6 | Line 38 | G1 hash ddb5e58c (R1) + qualifier `(canonical RC2, verified)`; G2 hash f9601335 (R2), no qualifier; +26 bytes in G1 | Directly verified |
| A2-7 | Lines 59/60/61 | G1 line 491/500/509 vs G2 line 469/478/487 | Directly verified |
| A2-8 | Byte delta | Entire 26-byte size delta = line 38 inserted qualifier; rest same-length substitutions; post-line-38 bytes shifted by +26 | Directly verified |
| A2-9 | Claim "differ only in line 38" | FALSE | Directly verified |
| A3-1 | Manifest files found | 6 JSON manifests enumerated (exact paths, sizes, whole-file SHA, embedded _manifest_hash, NTFS IDs) | Directly verified |
| A3-2 | Distinct manifest identities | DA703AF1/e86c052e (932-byte ×4) and A8BD608E/28913cf6 (835-byte ×2) | Directly verified |
| A3-3 | NTFS identity | Four 932-byte manifests are 4 distinct NTFS files (not hard links) | Directly verified |
| A3-4 | Copy-discrepancy 90 vs 83; Group 1 20/21; Group 3 28/26 | Not resolvable from 6 roots; copies exist on additional unenumerated roots | PARTIAL / NOT FULLY TRACEABLE |
| A4-1 | runner_ac_ci.py | Absent from all 3 bundles (present only in generator staging dir) | NOT LOCATED IN SEARCHED ROOTS (bundles) |
| A4-2 | RC2 bundle modules | All 7 located declared modules match Manifest B (7/7 HASH MATCH — EXPECTED BUNDLE PATH); each has byte-identical copy in DUP | Directly verified |
| A4-3 | ac11_runner_common.py | Exists in all 3 bundles; matches declared hash — contradicts "two missing" claim | Directly verified |
| A4-4 | RC3-era bundle modules | Actuals reproduce Manifest A (9/9 incl. hypothesis_registry.py = ae290d3c…) | Reproduced from declared values |
| A4-5 | Prior claim "15/17 matches, two missing" | Not supported; do not upgrade to 17/17 | Directly verified (refutes prior claim) |
| A5-1 | make_manifest.py | Size 1,102 ✓; SHA-256 970338FF… ✓ | Directly verified |
| A5-2 | runner_ac_ci.py location | Staging dir only (27,015 / 977dcad9…); absent from bundles | Directly verified |
| A5-3 | Historical RC2 digest | Reproducible: 28913cf6… = Manifest B _manifest_hash | Reproduced from declared values |
| A5-4 | Historical RC3 digest | Reproducible: e86c052e… = Manifest A _manifest_hash | Reproduced from declared values |
| A5-5 | Current six-file digest | b869d953a7961c959fbb6c5588ee4f1852f069f206e51bfd5fd22ea2c629958d (staging, in memory) | Directly computed |
| A5-6 | Remediated manifest self-consistency | Self-consistent (_manifest_hash matches its own declared hashes) | Directly verified |
| A5-7 | Remediated manifest vs current staging files | 3 of 6 declared hashes MISMATCH actual staging files (run_ac11_confirmatory, run_ac11_confirmatory_parallel, runner_ac_ci) | Directly verified (integrity break) |
| A5-8 | Generator target dir | AC11_CI_COVERAGE_STAGING_REMEDIATED\code exists (not RC2/RC3 bundles) | Directly verified |

**Overall D10 forensic conclusion:** The directly verified core (A1 Owner Decisions Log; A2 four-copy M-04 grouping and five-line difference; A4 RC2 bundle hash integrity vs its own manifest; A5 historical RC2/RC3 digest reproducibility) is sound. However, several previously reported claims are refuted or unsupported: (i) M-04 variants do NOT differ only in line 38 (lines 31, 59, 60, 61 also differ; delta is line 38's 26-byte qualifier); (ii) `ac11_runner_common.py` is NOT missing — it exists in all three bundles; (iii) the prior "15/17 matches / two missing" figure is incorrect; (iv) the current generator's remediated manifest is self-consistent but mismatched to 3 current staging files (integrity break); (v) `runner_ac_ci.py` exists only in the generator staging dir, not in the RC2/RC3 bundles; (vi) the manifest copy-count discrepancy (90 vs 83; Group 1 20/21; Group 3 28/26) cannot be resolved from the six searched roots because copies exist on additional unenumerated roots — reported as PARTIAL / NOT FULLY TRACEABLE.

---

## Commands/Tests Performed

All read-only, executed via PowerShell on raw file bytes (EOL-sensitive), no file writes, no script execution:
1. `Get-Item` length + `[System.Security.Cryptography.SHA256CryptoServiceProvider]` whole-file hash for every file.
2. Byte-level scan for CRLF pairs / standalone LF / standalone CR; final two bytes; trailing `0A 0A` detection.
3. `Get-Content` object count; empty (`Length -eq 0`) vs non-empty count; last-object-empty check.
4. Per-copy size/SHA/line-ending/line-count for all four M-04 copies; line extraction for lines 31, 38, 59, 60, 61; line-by-line diff; line-length diff (isolated line 38 delta = 26); byte-level diff scoped to changed lines (same-offset comparison invalidated by the +26 insertion shift after line 38).
5. `Get-ChildItem -Recurse` name-filter `*manifest*` across all six roots; whole-file hash and `fsutil file queryFileId` for NTFS identity of each manifest.
6. `Get-Content -Raw` of both manifest JSONs (932-byte DA703AF1 and 835-byte A8BD608E) and `02_VERIFY_MANIFESTS.ps1` / `TRACK_S_MANIFEST_CHECK.csv`.
7. Per-module SHA-256 for all located modules in RC2, DUP, and RC3 bundles; comparison to declared manifest hashes.
8. `make_manifest.py` read (not executed); digest formula confirmed.
9. In-memory SHA-256 of each staging input file; recomputation of the six-file null-joined digest; recomputation of Manifest A `_manifest_hash` and Manifest B `_manifest_hash` from actual bundle files; recomputation of remediated manifest digest over its own declared hashes (self-consistency check).
10. `Test-Path` for `runner_ac_ci.py` in all bundles and for generator staging dir.

---

## Limitations

- The `shell` tool's scanner rejected complex nested-loop commands; A2 byte-level diff was scoped to changed lines rather than a full same-offset byte table (the +26 insertion shift after line 38 makes same-offset comparison alignment-invalid anyway).
- NTFS `fsutil file queryFileId` was queried for the four 932-byte manifests (all distinct); the two 835-byte manifests' IDs were not queried (distinct roots, treated as distinct).
- A3 copy-discrepancy (90 vs 83; Group 1 20/21; Group 3 28/26) is unresolved: the six roots were enumerated completely, but `02_VERIFY_MANIFESTS.ps1`/`TRACK_S_MANIFEST_CHECK.csv` show copies on additional unenumerated roots (`AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04`, `research_staging/AC11_CI_COVERAGE_STAGING`, `user_data/AC11_DEFERRAL_EVIDENCE_20261127`, `AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1`, `tmp_ac11_verify_final_20261202_004626`, `wt_stage20`). Full copy-ecosystem enumeration is out of scope.
- RC3-era bundle carries no local `SHA256_MANIFEST.json`; its declared values are taken from Manifest A (external to the bundle).
- `make_manifest.py` was read, not executed (per read-only constraint); its digest formula was reimplemented in memory.

---

## Unresolved Blockers

1. **A3 inventory incompleteness:** manifest/copy counts (90 vs 83; Group 1 20/21; Group 3 28/26) cannot be fully resolved without enumerating the additional copy roots identified above. Status: PARTIAL / NOT FULLY TRACEABLE.
2. **Remediated manifest integrity break:** `SHA256_MANIFEST_REMEDIATED.json` is self-consistent but declares hashes for `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, and `runner_ac_ci.py` that do not match the current files in its own target staging dir. The current six-file digest (`b869d953…`) differs from the manifest's `_manifest_hash` (`748e3444…`). Root cause (stale manifest vs replaced files) not determined.
3. `runner_ac_ci.py` is absent from the RC2/RC3/DUP bundles; it exists only in the generator staging dir, so it is not part of either historical release bundle's declared module set.

---

## Recommended Next Action

Enumerate the additional copy roots revealed by `02_VERIFY_MANIFESTS.ps1`/`TRACK_S_MANIFEST_CHECK.csv` (especially `AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04` and its `SHA256SUMS.txt`/`CI_COVERAGE_ARTIFACT_MANIFEST.json`, plus `research_staging/AC11_CI_COVERAGE_STAGING`, `tmp_ac11_verify_final_20261202_004626`, `wt_stage20`, `user_data/AC11_DEFERRAL_EVIDENCE_20261127`, `AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1`) to resolve the 90-vs-83 copy discrepancy and the Group 1 / Group 3 path-count discrepancies. Separately, investigate why `SHA256_MANIFEST_REMEDIATED.json` declares stale hashes for three files that differ from the current staging dir — determine whether the manifest or the staging files are authoritative for the current release. All actions remain read-only; do not execute confirmatory runners, RNG, or ExperimentGate.
