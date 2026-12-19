# HYBRID 3.0 — AC-11 D10 EXTERNAL CRITIC REPORT RECONCILIATION

**Source document:** `D:\ft_userdata\AC11_D10_FORENSIC_AUDIT_REPORT.md` (external auditor's report)
**Reconciliation method:** Read-only source inspection, SHA-256 hash verification, line-by-line document comparison, executable definition and call-site verification. No code executed, no RNG consumed, no governance records modified.

---

## 1. EXTERNAL REPORT IDENTITY (VERIFIED)

| Attribute | Claimed | Actual | Match |
|-----------|---------|--------|-------|
| File size | 63,901 bytes | 63,901 bytes | YES |
| SHA-256 | Not stated | `1c0fd457f5db9c4758ae10afe25288b8bb14e7b2b5675e5032bf010663a821f4` | N/A (baseline) |
| Line count | Not stated | 495 lines | N/A (baseline) |
| Encoding / BOM | Not stated | UTF-8, no BOM (first bytes: 35 32 72 = " #H") | N/A |
| Sections A–I | 9 sections declared | All 9 present (A: Executive verdict, B: Package integrity, C: Evidence-chain matrix, D: M-04/M-13, E: Runner/manifest/runtime, F: Owner decision audit, G: Contradiction register, H: Remediation plan, I: Explicit non-findings) + Methodology | YES |
| Contradiction Register entries | 21 claimed | 21 present (G1–G21) | YES |
| Appendices / tables / references | Referenced in main text | All present: package composition table, M-04 four-copy table, runner identity table, manifest tables, OD table, DQ table, remediation tables, non-findings list | YES |

**Conclusion:** The external report's self-described identity is accurate. Size 63,901 bytes confirmed. SHA-256 baseline recorded for future change detection. No BOM, no hidden entries.

---

## 2. CHECKSUM 26 VS 27 DISCREPANCY (MANDATORY FORENSIC CHECK)

### 2.1 Factual count of SHA256SUMS.txt

Both the local staging copy and the GITHUB copy were examined:

| Check | Local copy | GITHUB copy | Match |
|-------|-----------|-------------|-------|
| Path | `...\06_CHECKSUMS\SHA256SUMS.txt` | `D:\ft_userdata\GITHUB\...\06_CHECKSUMS\SHA256SUMS.txt` | — |
| Size | 3,147 bytes | 3,147 bytes | YES |
| Byte-for-byte identical | — | YES | YES |
| Total lines (ReadAllLines) | 26 | 26 | YES |
| Non-empty lines | 26 | 26 | YES |
| Lines starting with 64-hex SHA-256 | 26 | 26 | YES |
| Hidden entry / BOM row / duplicate row | None | None | YES |
| UTF-8 BOM | YES (EF BB BF) | YES | YES |
| Malformed lines | None | None | YES |

**Actual entry count: 26.** Not 27.

### 2.2 Auditor's claim vs reality

| Claim | Source | Status | Correction |
|-------|--------|--------|------------|
| "SHA256SUMS.txt contains 27 entries (4+4+13+5+1)" | External audit report, Section B, Contradiction Register G2 | **ERROR** | Actual count is 26, not 27 |
| Breakdown: 4 governance + 4 M-04 + 13 runners + 5 manifests + 1 report = 27 | External audit report G2 | **Miscounted** | Manifests category has 4 entries, not 5 |
| Erratum §5 claims old file has "26 entries" | Supplemental QC Erratum | **CORRECT** | Matches actual count of 26 |

### 2.3 Correct arithmetic

```
26 listed files in SHA256SUMS.txt
+ 1 self (SHA256SUMS.txt does not hash itself)
+ 6 omitted files (README.md, 00_EVIDENCE_REGISTER.md, M04_NTFS_FILEID_REGISTER.md, MANIFEST_PATH_INVENTORY.md, README_REPORTS.md, .gitattributes)
= 33 total files in original handoff
```

The auditor's "27" resulted from miscounting the manifests category as 5 instead of 4. The four manifest entries in SHA256SUMS.txt are:
1. `AC11_SOURCE_MANIFEST_SHA256_RC2_837.json`
2. `SHA256_MANIFEST_RC2_code_835.json`
3. `SHA256_MANIFEST_RC3_921.json`
4. `SHA256_MANIFEST_RC3_932.json`

### 2.4 QC Finding

**QC-01: External auditor's "27 entries" claim is an error.** The old checksum file SHA256SUMS.txt contains exactly 26 hash entries (verified byte-for-byte in both local and GitHub copies). The Supplemental QC Erratum's "26 entries" statement is correct. The auditor's arithmetic breakdown (4+4+13+5+1=27) miscounts manifests as 5 when there are 4. Correct total: 26 + 1 self + 6 omitted = 33 original handoff files.

**Correction required:** Yes — append-only QC finding documented here. The external report's Contradiction Register G2 and Section B table must be corrected to state 26 entries, not 27. The erratum's "26 entries" is correct and should NOT be "corrected" to 27.

---

## 3. OWNER DECISIONS LOG MATRIX (D1–D10, OD-1–OD-5, M-13)

All entries verified by direct reading of `AC11_OWNER_DECISIONS_LOG.md` (downloaded from staging copy, 47,779 bytes, SHA-256 `b6e4713d…`).

| Record | Recorded disposition | Exact subject | What it establishes | What it does NOT establish | Later clarification / conflict |
|--------|---------------------|---------------|---------------------|---------------------------|-------------------------------|
| **D1** | Option A — RC2 designated as sole canonical code base | Canonical AC-11 code version (directory `AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`) | RC2 directory is canonical code base; RC2 source manifest hash `28913cf6…` recorded in execution manifest; all 8 executable modules' hashes match `code\SHA256_MANIFEST.json` | Does NOT designate a runner identity; does NOT approve Version B as canonical runner; does NOT execute computations | OD-1 clarifies D1 line 27 = manifest/folder consistency only, not Version B approval |
| **D2** | Adopt v1.4.0-AC11 as preregistration | Preregistration v1.4.0-AC11 replaces v1.3.0-AC11 | v1.4.0-AC11 is FROZEN after SHA-256 fixation; prospectively governs Series A (seed 555774268) and Series B (seed 2026112704) | Does NOT change after seeing results (FROZEN); does NOT approve any runner | — |
| **D3** | Reading B | AC-N12 / AC-P10 scope | AC-N12/AC-P10 are documented statistical blockers; no CI coverage computed; AC-11 may complete with blocker documented | Does NOT make AC-11 feasible at n=300 under Reading A; does NOT claim universal mathematical impossibility | — |
| **D4** | Option A — 12-method set authoritative | Method set | 12-method set (v1.3.0-AC11 / rc2 code) is authoritative; no return to 17-method set | Does NOT add methods without separate scientific justification | — |
| **D5** | Accept — document subsampling + AC-N12/P10 as blockers | Documented blockers | Honest failure reporting; required combinations that cannot achieve coverage documented as blockers | Does NOT force failures to PASS | — |
| **D6** | Seed allocation: 555774268 (Series A, fresh) + 2026112704 (Series B, reserved); 2026112703 CONSUMED | Confirmatory Series A/B seeding | 2026112703 is CONSUMED, re-use prohibited; 2026112704 RESERVED UNUSED for Series B; new Series A seed 555774268 generated via OS cryptographic randomness | Does NOT permit re-use of consumed seed; does NOT repurpose dev/calibration seeds | — |
| **D7** | Option A — Record preregistration SHA-256, record code manifest hash, regenerate top-level source manifest against rc2-fixed code | RC2 code manifest + top-level source manifest agreement | Preregistration SHA-256 recorded; code manifest hash `28913cf6…` recorded in execution manifest; top-level `AC11_SOURCE_MANIFEST_SHA256.json` matches `code\SHA256_MANIFEST.json`; all 8 executable modules covered | Does NOT execute computations; does NOT designate canonical runner; does NOT approve manifest as final/canonical (that's OD-2 scope) | OD-2 neither confirms nor denies D7's manifest record; both OD-2=C leaves manifest authority open |
| **D8** | Option A — Conditional confirmatory authorization | Confirmatory execution permission (Series A + B) | Owner permits preparation and execution ONLY after ALL preconditions: Research Status lifted from PAUSED, stop files addressed, `can_run_confirmatory = ALLOW`, critic signoff = APPROVED, preregistration SHA-256 recorded, canonical code version (RC2) designated, seed allocation resolved | Does NOT bypass Experiment Gate; does NOT authorize execution now; does NOT establish current eligibility | Current state is NOT ELIGIBLE / NOT ALLOW — D8 is conditional and all preconditions remain unmet |
| **D9** | Option A — Require independent critic signoff = APPROVED | Independent critic signoff | Independent critic signoff = APPROVED is mandatory before confirmatory execution; critic cannot self-assign; own tests are not independent verification | Does NOT constitute critic signoff by OpenCode; does NOT change governance state before real external APPROVED signoff | Critic signoff remains PENDING |
| **D10** | Option 1 — AC-P6 × subsampling as METHOD_INAPPLICABLE | AC-P6 × Subsampling Applicability (Decision M-04) | Three AC-P6 × subsampling_studentized entries classified as METHOD_INAPPLICABLE; 275 is working applicable count (NOT approved denominator); no execution authorization granted | 275 not approved denominator; no execution authorization | Proposed D10 entry (Dec 5) is a separate document about Beta-level CRN/seed design — different subject |
| **OD-1** | B — D1 line 27 = manifest/folder consistency only | D1 line 27 interpretation (Version B identity vs manifest consistency) | D1 line 27 records only DEFECT-015 fix (top-level manifest hash consistency); no "approve/select/designate" language for Version B; Version B not approved as canonical parallel-runner identity | Does NOT approve Version B as canonical runner; does NOT definitively exclude Version B; does NOT waive Version B's defects (consumed seed, superseded prereg binding); canonical runner identity remains open | Clarifies (does not override) D1 line 27; no conflict with D7 (different subjects) |
| **OD-2** | C — Neither manifest recognized as canonical | Authoritative manifest for RC2 | Neither `28913cf6…` (RC2) nor `e86c052e…` (RC3-era) is recognized as canonical RC2 manifest; no document reconciles which governs frozen RC2 | Does NOT approve any manifest as final/canonical; does NOT bind any runner to RC2; does NOT authorize execution | Does not cancel D7's recording of `28913cf6…`; both records coexist — D7 records what was done, OD-2 declines to recognize either as canonical |
| **OD-3** | D — No release lock recognized as authoritative | Authoritative release lock for RC2 | None of detected locks (L1, L2, L4/L4b candidates) is recognized as authoritative for RC2 confirmatory execution against frozen v1.4.0 | Does NOT approve any release lock; does NOT treat DRAFT/CANDIDATE locks as valid; does NOT authorize execution | — |
| **OD-4** | C — Seed formula conflict unresolved | comp_seed formula (with vs without btag) | Technical conflict established as FACT: frozen prereg element 20 (line 74) = 3-arg formula no btag; R1/Version A = 4-arg +btag; R2/Version B = 3-arg but bind v1.3.0 + consumed seed | Does NOT approve any amendment; does NOT change frozen preregistration; does NOT declare any runner seed architecture compliant | — |
| **OD-5** | B — Confirmatory execution prohibited until genuine runtime lock enforcement | Runtime verify_release_lock() enforcement | `verify_release_lock()` defined but never called in any runner's main(); no runner cryptographically binds to any release lock at execution time; all 5 runtime enforcement requirements must hold | Does NOT authorize confirmatory execution; does NOT modify any runner source; does NOT approve any release lock; does NOT change governance state | — |
| **M-13 (ratified)** | Documentary provenance correction only | Serial runner identity mismatch in M-04 supporting record | M-13 is a verified defect (two serial-runner identities cited across M-04 copies); ratified 2026-12-06 as documentary provenance correction only; does NOT close DQ-5; does NOT alter M-04 decision | Does NOT identify any physical M-04 copy as authoritative; does NOT determine R1 vs R2 anchoring; does NOT close any DQ | DQ-5 remains OPEN; closure requires separate owner-approved append-only erratum |

### Key clarifications

**D7:** Records that preregistration SHA-256 and code manifest hash `28913cf6…` were recorded in the execution manifest, and the top-level source manifest was regenerated against rc2-fixed code. This is **documentary recording of the then-current RC2 manifest state**, not canonical manifest approval. Canonical manifest status is separately addressed by OD-2 (= C, neither recognized).

**D8:** Contains **conditional** owner permission for Series A and B execution, contingent on ALL preconditions being satisfied. It is **not** unconditional authorization. Current governance state (PAUSED, STOP, NOT ALLOW, critic PENDING) means all preconditions are unmet — execution remains NOT ELIGIBLE. D8 does not contradict the current NOT ALLOW state; it defines the conditions under which execution would become permissible.

**D9:** Requires independent critic signoff = APPROVED. The critic cannot self-approve. OpenCode's review does not constitute external independent critic signoff. Status: PENDING.

**OD-1 vs D7:** OD-1 interprets D1 line 27 as manifest/folder consistency only (not Version B approval). D7 records the manifest hash. These address different subjects — no conflict.

**OD-2 vs D7:** OD-2 (= C) declines to recognize either manifest as canonical. D7 records that `28913cf6…` was recorded in the execution manifest. These are not contradictory: D7 documents a historical recording action; OD-2 declines to confer canonical status on either manifest. No implied supersession exists in the text.

**D8 vs current state:** D8 is conditional permission. The current state (NOT ELIGIBLE, NOT ALLOW, all preconditions unmet) is fully consistent with D8 — the conditions have simply not been met.

---

## 4. RUNNER COMPLIANCE MATRIX

All four runners verified by whole-file SHA-256, source-line inspection, and call-site analysis.

| Attribute | R1 (serial) | R2 (serial, rc2-fixed) | Version A (parallel) | Version B (parallel) |
|-----------|-------------|----------------------|---------------------|---------------------|
| File | `run_ac11_confirmatory_R1.py` | `run_ac11_confirmatory_R2.py` | `run_ac11_confirmatory_parallel_VersionA.py` | `run_ac11_confirmatory_parallel_VersionB.py` |
| Whole-file SHA-256 | `ddb5e58c…` | `f9601335…` | `6b189785…` | `88e1d4f4…` |
| Size | 65,320 | 53,474 | 112,375 | 100,918 |
| comp_seed signature | 4-arg `(series_seed, dgp_id, method_name, beta1_true=0.0)` with `btag` | 3-arg `(series_seed, dgp_id, method_name)`, no btag | 4-arg with `btag` | 3-arg, no btag |
| Matches frozen prereg element 20 (3-arg, no btag) | NO | YES (literally) | NO | YES (literally) |
| Preregistration binding | v1.4.0-AC11 (frozen) | v1.3.0-AC11 (superseded) | v1.4.0-AC11 (frozen) | v1.3.0-AC11 (superseded) |
| Preregistration SHA | `F79AFAF6…` | (v1.3.0 hash) | `F79AFAF6…` | (v1.3.0 hash) |
| confirm_A seed | 555774268 (fresh) | 2026112703 (CONSUMED) | 555774268 (fresh) | 2026112703 (CONSUMED) |
| confirm_B seed | 2026112704 (reserved) | 2026112704 (reserved) | 2026112704 (reserved) | 2026112704 (reserved) |
| Manifest binding | `e86c052e…` (RC3-era) | `28913cf6…` (RC2) | `e86c052e…` (RC3-era) | `28913cf6…` (RC2) |
| verify_release_lock() in main() | NO | NO | NO | NO |
| verify_release_lock() imported | NO | NO | NO | NO |
| Fully admissible under frozen protocol + governance | NO | NO | NO | NO |

### Runner compliance analysis

**R1:** Binds correct frozen preregistration v1.4.0-AC11 and uses fresh seed 555774268, but deviates from frozen comp_seed formula (4-arg + btag instead of 3-arg). Does not call verify_release_lock() in main(). **Not fully admissible.**

**R2:** Matches frozen comp_seed formula literally (3-arg, no btag), but binds superseded v1.3.0-AC11 and uses consumed seed 2026112703 for confirm_A. Does not call verify_release_lock() in main(). **Not fully admissible.**

**Version A:** Binds correct frozen preregistration v1.4.0-AC11 and uses fresh seed 555774268, but deviates from frozen comp_seed formula (4-arg + btag). Does not call verify_release_lock() in main(). **Not fully admissible.**

**Version B:** Matches frozen comp_seed formula literally (3-arg, no btag), but binds superseded v1.3.0-AC11 and uses consumed seed 2026112703. Does not call verify_release_lock() in main(). **Not fully admissible.**

**Conclusion:** The auditor's conclusion — "none of the four runners is fully admissible under the complete frozen protocol + governance constraints" — is **CONFIRMED**. One matching component (e.g., comp_seed formula or preregistration binding) does not make a runner admissible overall; all four fail on at least one independent ground, and all four lack runtime lock enforcement.

---

## 5. MANIFEST MODULE IDENTITY MATRIX

All four manifests verified by reading downloaded bytes and recomputing embedded `_manifest_hash`.

| Manifest | Size | Whole-file SHA-256 | Embedded `_manifest_hash` | Declared modules | Bound by |
|----------|------|-------------------|--------------------------|-----------------|----------|
| `SHA256_MANIFEST_RC2_code_835.json` | 835 bytes (CRLF) | `a8bd608e…` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | 8 | Frozen prereg line 9 |
| `AC11_SOURCE_MANIFEST_SHA256_RC2_837.json` | 837 bytes | `9e84ebd5…` | `28913cf6…` (same) | 8 | Frozen prereg line 9 |
| `SHA256_MANIFEST_RC3_932.json` | 932 bytes (CRLF) | `da703af1…` | `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9 | RC3-DRAFT locks only |
| `SHA256_MANIFEST_RC3_921.json` | 921 bytes (LF) | `188f7b57…` | `e86c052e…` (same logical) | 9 | RC3-DRAFT locks only |

### Module counting (three distinct concepts)

| Concept | Value | Details |
|---------|-------|---------|
| Manifest declaration entries | **17** | 8 (RC2) + 9 (RC3) declaration entries across two bundles |
| Unique logical path names | **9** | ac11_runner_common.py, dev_tasks.py, dgp_ac.py, hypothesis_registry.py, run_ac11_confirmatory.py, run_ac11_confirmatory_parallel.py, run_main_wrapper.py, stats_ac.py, stats_ac_ci.py |
| Unique byte-content identities | **13** | 13 distinct SHA-256 content hashes across all declared modules |
| Fully shared identical modules (same path + same hash) | **4** | dev_tasks.py, dgp_ac.py, run_main_wrapper.py, stats_ac.py |
| Shared paths with different hashes | **2** | ac11_runner_common.py (RC2 vs R1 hash), stats_ac_ci.py (RC2 vs R1 hash) |
| Unique RC3-only modules (by path) | **1** | hypothesis_registry.py (appears only in RC3 manifest) |
| Unique RC3-only content identities | **5** | ac11_runner_common_R1, run_ac11_confirmatory_R1, run_ac11_confirmatory_parallel_VersionA, hypothesis_registry, stats_ac_ci_R1 |

### "17/17 module claim" assessment

**Status: NOT SUPPORTED / CONTRADICTED.**

The claim of "17/17 modules" cannot be verified. 8 + 9 = 17 declaration entries, but 4 modules appear in both manifests with identical content, so this is not 17 unique modules. The path inventory itself (observation #1) states this claim cannot be verified. The earlier "15/17 hash matches" figure is also refuted: direct evidence shows 7/7 RC2 modules match Manifest B, and `ac11_runner_common.py` exists in all three bundles (contradicting any "two missing" claim).

### Hypothesis registry path substitution

**Status: CONFIRMED (path/identity substitution, content match).**

RC3 manifest declares member `hypothesis_registry.py` with hash `ae290d3c…`. The package file is `hypothesis_registry_R1.py` with the same hash `ae290d3c…`. Same byte content, different path name. The manifest declared path (`hypothesis_registry.py`) does not match the package path (`hypothesis_registry_R1.py`). Content matching does not prove manifest path contract compliance.

---

## 6. RUNTIME LOCK FINDINGS

### verify_release_lock() analysis

| Check | ac11_runner_common_R1.py | ac11_runner_common_R2.py |
|-------|-------------------------|-------------------------|
| Function defined | YES (lines 840–929) | **NO** — function does not exist in R2's common module |
| Function imported by runners | NO (not imported by any runner) | N/A |
| Called from main() of any runner | NO | NO |
| Called before computation | NO | NO |
| Called before RNG | NO | NO |
| Fields validated | Preregistration SHA-256, source manifest SHA, code version, protocol version, task manifest hash, seed allocation | N/A |
| Runner identities/hashes checked | Lock's preregistration.sha256, source_manifest.sha256, code_version, protocol_version, task_manifest_hash, seed_allocation | N/A |
| Fail-closed | YES — any mismatch returns (False, detail) — BLOCK | N/A |
| Release lock protocol version | `v1.4.1-RC3-DRAFT` | N/A |
| Runner preregistration version | `v1.4.0-AC11` | N/A |
| Version match | **MISMATCH** — lock protocol `v1.4.1-RC3-DRAFT` vs runners' `v1.4.0-AC11`; lock would fail-closed against v1.4.0 | N/A |
| Lock contains literal runner hashes | NO | N/A |

### Bypass paths identified

1. `worker_process()` (line 1066 in Version A / Version B) — direct computation path bypassing main() guards
2. `run_serial()` (line 1577 in Version A / line 1539 in Version B) — serial computation path
3. Direct imports of `compute_ci_coverage_for_dgp_method` and `generate_confirmatory_data`
4. `run_main_wrapper.py` adds no independent guard

### Conclusion

The auditor's finding — "`verify_release_lock()` is defined but never imported or called in `main()` of any runner" — is **CONFIRMED**. Isolated unit tests passing do not establish runtime enforcement in the actual confirmatory entry point. The version mismatch (RC3-DRAFT lock vs v1.4.0 runners) means the lock cannot be meaningfully enforced until reconciled. This gap must not be fixed without separate owner-approved decision on runner, manifest, and lock.

---

## 7. M-04 / M-13 FINDINGS

### Four physical M-04 copies

| Copy | Size | SHA-256 | Content variant | Cited runner hash | Cited DGP lines | Line 38 content |
|------|------|---------|-----------------|-------------------|-----------------|-----------------|
| COPY_01_FORENSIC_R1.md | 14,084 | `10786188…` | Group 1 (R1) | `ddb5e58c…` (R1) | 491, 500, 509 | R1 hash + `(canonical RC2, verified.)` |
| COPY_02_FORENSIC_R2.md | 14,058 | `a49170da…` | Group 2 (R2) | `f9601335…` (R2) | 469, 478, 487 | R2 hash, no qualifier |
| COPY_03_UNPACKED_R1.md | 14,084 | `10786188…` | Group 1 (R1) | `ddb5e58c…` (R1) | 491, 500, 509 | R1 hash + `(canonical RC2, verified.)` |
| COPY_04_UNPACKED_R2.md | 14,058 | `a49170da…` | Group 2 (R2) | `f9601335…` (R2) | 469, 478, 487 | R2 hash, no qualifier |

### Verified relationships (confirmed by direct line-by-line diff)

- Copies 1 & 3 are byte-identical (same SHA-256, same size, 186 lines, LF-only)
- Copies 2 & 4 are byte-identical (same SHA-256, same size, 186 lines, LF-only)
- **Exactly five lines differ**: 31, 38, 59, 60, 61 — NOT only line 38
- Line 31: DGP_SIZE_VALID_CI line references (491/500/509 vs 469/478/487)
- Line 38: Group 1 adds 26-byte qualifier `(canonical RC2, verified.)`; accounts for entire 26-byte size delta (14,084 vs 14,058)
- Lines 59, 60, 61: line-number references in task table (491→469, 500→478, 509→487)

### M-04 line references verified against actual runner source

| Claim | Verified against source | Status |
|-------|------------------------|--------|
| R1 AC-P6 entries at DGP lines 491, 500, 509 | `run_ac11_confirmatory_R1.py` lines 491, 500, 509 | CONFIRMED |
| R2 AC-P6 entries at DGP lines 469, 478, 487 | `run_ac11_confirmatory_R2.py` lines 469, 478, 487 | CONFIRMED |
| R1 comp_seed is 4-arg with btag | Line 239 | CONFIRMED |
| R2 comp_seed is 3-arg, no beta | Line 223 | CONFIRMED |
| dgp_AC_P6 delegates to dgp_AC_N8 | `dgp_ac.py` lines 314–316 | CONFIRMED |

### M-13 ratification scope

- M-13 initially recorded as UNRESOLVED serial-runner identity mismatch defect (log lines 342–352)
- Ratified 2026-12-06 as **documentary provenance correction only** (log lines 358–370, M-13 erratum appendix)
- Does NOT modify/replace/rewrite original M-04 entry (D10, lines 186–224)
- Does NOT approve any amendment, manifest, runner, release lock, or execution
- **Does NOT close DQ-5** — closure requires separate owner-approved append-only erratum formally applied to M-04 supporting record
- Four physical M-04 copies were NOT rewritten; remain as-is with two content variants

### Unresolved physical-document questions

1. Which physical M-04 copy (if any) is authoritative? Not established. No controlling owner decision designates one.
2. Should R1 (`ddb5e58c…`) or R2 (`f9601335…`) anchor M-04's DGP citation? Not established.
3. Proposed D10 entry's M-04 subsection cites R2 lines (469/478/487), while COPY_01/03 (R1 variant) cites R1 lines (491/500/509) — unresolved provenance conflict.
4. The "canonical RC2, verified" qualifier at line 38 of Group 1 is unsupported by any governing record.

---

## 8. CONTRADICTION REGISTER ASSESSMENT (ALL 21 POINTS G1–G21)

| ID | Auditor claim | Primary evidence | Independent reproduction | OpenCode assessment | Correction required | Governance dependency |
|----|--------------|-----------------|-------------------------|---------------------|---------------------|----------------------|
| G1 | README §4: "The log itself states it contains exactly D1-D9 and no D10 entry" | README.md §4 line 153; statement actually in proposed D10 entry (Dec 5), not current log; current log contains Entry D10 (lines 186–224) | Direct read of README and Owner Decisions Log | **CONFIRMED** — README misattributes source statement; confuses chronology | Yes — correct README §4 attribution; clarify statement was true as of Dec 5 only | No (documentary correction) |
| G2 | Erratum §5: old checksum file has "26 entries" | SHA256SUMS.txt downloaded and counted: **26 entries**, not 27 | Byte-for-byte verified in local + GitHub copies; 26 hash lines, all valid | **CONTRADICTED** — auditor's "27 entries" claim is an error; erratum's "26" is correct | Yes — correct audit report G2 and Section B to state 26 entries; erratum does NOT need correction | No |
| G3 | M-04 variants "differ only in line 38" (earlier reports) | Direct diff shows 5 lines differ: 31, 38, 59, 60, 61 | Line-by-line diff of COPY_01 vs COPY_02 | **CONFIRMED** — 5 lines differ, not only line 38 | Yes — correct all reports to state 5 lines | No |
| G4 | `ac11_runner_common.py` "missing from two bundles" | File exists in all 3 bundles (R1 common, R2 common, RC3 manifest declares it) | Directory listing + hash verification | **CONFIRMED** — exists in all bundles; "two missing" claim refuted | Yes — correct to state exists in all 3 bundles | No |
| G5 | "15/17 hash matches" figure | Direct evidence: 7/7 RC2 modules match Manifest B; not 15/17 | Manifest recomputation | **CONTRADICTED** — inflates integrity claims | Yes — correct to accurate per-bundle counts | No |
| G6 | "17/17 module claim" | Manifests declare 8 (RC2) or 9 (RC3); 4 shared across both; not 17 unique | Manifest module counting | **CONFIRMED** — misrepresents manifest coverage; not 17 unique modules | Yes — path inventory obs. #1 already states claim cannot be verified | No |
| G7 | `hypothesis_registry.py` manifest member vs `hypothesis_registry_R1.py` package file | Same hash `ae290d3c…`, different path | Hash comparison of manifest entry vs package file | **CONFIRMED WITH QUALIFICATION** — same content, different path; path/identity substitution | Yes — clarify whether manifest path corresponds to package path | No |
| G8 | Copy 1 "canonical RC2, verified" qualifier at line 38 | No owner decision designates any copy or runner as canonical/verified | OD-1 = B; OD-2 = C; no designation anywhere | **CONFIRMED** — unsupported characterization in one physical copy only | Yes — remove qualifier or obtain owner decision designating authoritative copy/runner | Yes (for designation) |
| G9 | R1 vs frozen prereg comp_seed conflict | Frozen element 20 (line 74): 3-arg no-beta; R1: 4-arg +btag | Source code line 239 vs prereg line 74 | **CONFIRMED** — no runner fully complies with frozen prereg | Yes — owner decision D-C-Opt1/Opt2/Opt3; formal amendment if Opt2 | Yes |
| G10 | R2 matches frozen comp_seed but binds v1.3.0 + consumed seed | R2 uses 2026112703 (CONSUMED) for confirm_A | Source code lines 126-127, 223 | **CONFIRMED** — R2 inadmissible despite formula match | Yes — owner decision on runner selection + seed reconciliation | Yes |
| G11 | RC2 manifest `28913cf6…` vs RC3 manifest `e86c052e…` — which governs RC2? | No document reconciles; prereg line 9 binds `28913cf6…`; RC3 bound only by RC3-DRAFT locks | Manifest reading + OD-2 = C | **CONFIRMED** — manifest authority unresolved (OD-2 = C) | Yes — owner decision selecting canonical manifest or document reconciling | Yes |
| G12 | Release lock binds `v1.4.1-RC3-DRAFT`; runners use `v1.4.0-AC11` | Version mismatch; lock would fail-closed against v1.4.0 | `RELEASE_LOCK_PROTOCOL` = `v1.4.1-RC3-DRAFT` vs `CONFIG.preregistration_version` = `v1.4.0-AC11` | **CONFIRMED** — lock cannot be meaningfully enforced until reconciled | Yes — reconcile version strings; owner decision on authoritative lock | Yes |
| G13 | `verify_release_lock()` never called in any `main()` | Function defined (ac11_runner_common.py:840–929) but not invoked in any runner main() | Source inspection of all 4 runners; grep for verify_release_lock in main() | **CONFIRMED** — OD-5 blocker; runtime enforcement absent | Yes — implement call in selected runner's main() before computation/RNG, in isolated staging | Yes (implementation + owner approval) |
| G14 | Proposed D10 entry's M-04 subsection cites R2 lines (469/478/487); COPY_01 cites R1 lines (491/500/509) | Same M-04 decision documented with two different runner line-number sets | Direct diff of proposed D10 entry vs COPY_01 | **CONFIRMED** — provenance conflict across supporting record copies and proposed entry | Yes — resolve which runner anchors M-04's DGP citation via owner/governance determination | Yes |
| G15 | M-13 ratification does NOT close DQ-5 | M-13 is documentary provenance correction only; DQ-5 remains OPEN | M-13 erratum §7 items 3–4; log lines 563–565 | **CONFIRMED** — DQ-5 could be mistakenly considered closed | Yes — separate owner-approved append-only erratum formally applied to M-04 record | Yes |
| G16 | 148 vs 153 discrepancy unexplained | Earlier report: 148 not reproducible locally; 153 = cells per series; difference of 5 unexplained | Static search — 148 not found as standalone count | **CONFIRMED** — denominator ambiguity feeds DQ-2 | Yes — reconciliation artifact or owner ruling on which count governs | Yes |
| G17 | 140 vs 150 manifest copy discrepancy | 90-vs-83 and Group 1/3 discrepancies unresolved; additional copy roots unenumerated | `02_VERIFY_MANIFESTS.ps1` output / `TRACK_S_MANIFEST_CHECK.csv` roots (not executed, read-only) | **CONFIRMED** — neither count verified as complete/reproducible | Yes — enumerate additional copy roots or declare counts as partial/not fully traceable | No |
| G18 | Git blob SHA claims (ratified Owner Log `35dfa434…`; Stage14 `0ecd889c…`) | Git blob SHAs ≠ whole-file SHA-256; could not verify from raw bytes | Requires Git object API access (not available from raw downloads) | **INSUFFICIENT EVIDENCE** — unverifiable claims presented as fact | Yes — verify via Git object API or remove as unverified | No |
| G19 | §10.1 dependency ordering treated as binding | Explicitly marked INFERENCE; §10.1 is proposed decision-support, not binding rule | Workstream B dossier classification | **CONFIRMED** — converting inference to governance rule | Yes — maintain classification as non-binding analytical inference | No |
| G20 | Early report task-set count "213" (excluding beta1=0.10) vs current "275/211/188" chain | V5/V6: 278 → 213 → 188; M-04: 278 → 275 → 211 → 188 | Document comparison | **CONFIRMED** — relationship between 213 and 275/211 unexplained | Yes — clarify relationship or reconcile counting chains | No |
| G21 | "Canonical RC2" label applied to R1 via line-38 qualifier | OD-1 = B: no canonical runner designated | OD-1 text; no designation anywhere | **CONFIRMED** — misleading characterization | Yes — remove unsupported "canonical" qualifier or obtain owner designation | Yes |

### Summary of 21 findings

| Status | Count | IDs |
|--------|-------|-----|
| CONFIRMED | 12 | G1, G3, G6, G7(qualified), G9, G10, G11, G13, G14, G15, G16, G21 |
| CONFIRMED WITH QUALIFICATION | 1 | G7 |
| PARTIALLY CONFIRMED | 0 | — |
| NOT REPRODUCED | 0 | — |
| CONTRADICTED | 2 | G2, G5 |
| INSUFFICIENT EVIDENCE | 1 | G18 |
| OUTSIDE SCOPE | 0 | — |
| **Total assessed** | **21** | **G1–G21** |

---

## 9. NEW CONTRADICTIONS FOUND (NOT IN ORIGINAL REGISTER)

**QC-01 (new):** External auditor's "27 entries" claim for SHA256SUMS.txt is an error. Actual count is 26 entries (verified byte-for-byte in both local and GitHub copies). The erratum's "26 entries" is correct. The auditor's arithmetic breakdown (4+4+13+5+1=27) miscounts manifests as 5 instead of 4. Correct arithmetic: 26 listed + 1 self + 6 omitted = 33 original handoff files.

**QC-02 (new):** The auditor's Contradiction Register G2 incorrectly states the erratum's "26 entries" is wrong and should be "27". This is backwards — the erratum is correct, the auditor's count is wrong.

**QC-03 (new):** The external report states "SHA256SUMS.txt has 27 entries (4 governance + 4 M-04 + 13 runners + 5 manifests + 1 report = 27)". The manifests category actually contains 4 entries, not 5. This is a counting error by the auditor.

---

## 10. DQ-1–DQ-5 CURRENT STATUS

| DQ | Description | Current status | Exact closure requirements |
|----|-------------|---------------|---------------------------|
| DQ-1 | Approved task manifest and exact hash | UNRESOLVED / NOT APPROVED | Owner approval of exact task manifest with serialization and hash; acceptance-evaluable task identity set from approved manifest only |
| DQ-2 | Multiplicity denominator / acceptance family | UNRESOLVED / NOT APPROVED | Separate preregistered multiplicity rule via governed amendment; Holm not established |
| DQ-3 | Report-only beta1=0.10 tasks + METHOD_INAPPLICABLE subsampling tasks | UNRESOLVED / deferred | Task-category treatment is manifest/acceptance decision (D-D), not OD-1–OD-5 identity decision |
| DQ-4 | 148 vs 153 discrepancy (difference of 5) | UNRESOLVED / deferred | Reconciliation artifact or owner ruling on which count governs |
| DQ-5 | M-04 supporting-record serial-runner identity / provenance | UNRESOLVED / OPEN | Separate owner-approved append-only erratum formally applied to M-04 record; identify authoritative physical copy; determine R1 vs R2 anchoring |

**M-13 ratification does NOT close any DQ**, including DQ-5. All five DQs remain OPEN/UNRESOLVED.

---

## 11. REMEDIATION CLASSIFICATION (A–D)

### Class A — Documentary correction only

| # | Correction | Artifact | Append-only? | Source unchanged |
|---|-----------|----------|-------------|-----------------|
| A1 | Correct README §4 attribution error | README.md | N/A (edit existing) | Yes |
| A2 | Correct erratum §5: old checksum file has 26 entries (not 27 — auditor's 27 is wrong) | HANDOFF_QC_ERRATUM.md | N/A | Yes |
| A3 | Correct audit report G2: state 26 entries, not 27 | AC11_D10_FORENSIC_AUDIT_REPORT.md | N/A (do not modify original; record in reconciliation) | Yes |
| A4 | Correct all reports: M-04 variants differ in 5 lines (31, 38, 59, 60, 61), not only line 38 | All affected reports | N/A | Yes |
| A5 | Correct `ac11_runner_common.py` "two missing" claim; state exists in all 3 bundles | Affected reports | N/A | Yes |
| A6 | Correct "15/17 hash matches" figure; state accurate per-bundle counts | Affected reports | N/A | Yes |
| A7 | Clarify `hypothesis_registry.py` vs `hypothesis_registry_R1.py` path substitution in RC3 manifest | 04_MANIFESTS/ documentation or path inventory | N/A | Yes |

### Class B — Technical evidence required

| # | Evidence required | Artifact | Notes |
|---|-------------------|----------|-------|
| B1 | Verify Git blob SHA claims via Git object API (ratified Owner Log `35dfa434…`; Stage14 `0ecd889c…`) | GitHub API | Or remove as unverified |
| B2 | Resolve 148 vs 153 discrepancy with reconciliation artifact | New artifact or existing document | Difference of 5 unexplained |
| B3 | Enumerate additional manifest copy roots to resolve 90-vs-83 / Group 1/3 discrepancies | `02_VERIFY_MANIFESTS.ps1` output / `TRACK_S_MANIFEST_CHECK.csv` roots | Read-only; do not execute script |
| B4 | Investigate remediated manifest integrity break (3 of 6 declared hashes mismatch staging files) | `SHA256_MANIFEST_REMEDIATED.json` vs staging files | Determine whether manifest or staging files are authoritative |

### Class C — Owner decision required

| # | Decision | Record | Append-only? |
|---|----------|--------|-------------|
| C1 | Select (or reject) canonical runner: R1, Version A, R2, Version B, or none | Owner Decisions Log | Yes |
| C2 | Select canonical RC2 manifest: `28913cf6…`, `e86c052e…`, or neither | Owner Decisions Log | Yes |
| C3 | Select authoritative release lock, or determine none exists | Owner Decisions Log | Yes |
| C4 | Resolve seed formula: D-C-Opt1/Opt2/Opt3; if Opt2, approve formal amendment | Owner Decisions Log + preregistration amendment | Yes (log + amendment) |
| C5 | Approve exact task manifest with serialization and hash (DQ-1) | New task manifest artifact | Yes |
| C6 | Approve multiplicity denominator rule (DQ-2) via governed amendment | Preregistration amendment | Yes |
| C7 | Decide task-category treatment: report-only beta1=0.10 (64 tasks) non-acceptance-bearing; METHOD_INAPPLICABLE exclusions (3 tasks) | Owner decision tied to approved manifest | Yes |
| C8 | Approve separate append-only erratum formally applied to M-04 supporting record (DQ-5); identify authoritative physical copy; determine R1 vs R2 anchoring | Owner Decisions Log + M-04 supporting record erratum | Yes |

### Class D — Execution authorization required (must remain blocked)

| # | Gate | Current state | Required before execution |
|---|------|--------------|---------------------------|
| D1 | Canonical runner identity | OPEN (OD-1 = B) | Owner decision |
| D2 | Canonical manifest identity | OPEN (OD-2 = C) | Owner decision |
| D3 | Authoritative release lock | OPEN (OD-3 = D) | Owner decision |
| D4 | Seed formula resolved | OPEN (OD-4 = C) | Owner decision + formal amendment if Opt2 |
| D5 | Runtime lock enforcement | NOT IMPLEMENTED (OD-5 = B) | `verify_release_lock()` called in `main()` before computation/RNG |
| D6 | Task manifest denominator | NOT APPROVED (DQ-1) | Owner-approved manifest + hash |
| D7 | Multiplicity denominator | NOT APPROVED (DQ-2) | Governed amendment + owner decision |
| D8 | Independent critic signoff | PENDING | External critic APPROVED |
| D9 | Governance preconditions | ALL UNMET (PAUSED, STOP, NOT ALLOW, Layer 2 NOT READY, Layer 3 NOT PRESENT) | All six must hold |

**Execution authorization must remain blocked until ALL of D1–D9 are resolved.** No auditor or OpenCode action can substitute for owner approval.

---

## 12. WHAT REMAINS UNRESOLVED AND WHY

| Issue | Why unresolved | Required evidence |
|-------|---------------|-------------------|
| Canonical runner identity | OD-1 = B; no runner designated; all four runners inadmissible on multiple independent grounds | Owner decision selecting (or rejecting) R1, Version A, R2, Version B |
| Canonical RC2 manifest | OD-2 = C; neither `28913cf6…` nor `e86c052e…` recognized | Owner decision or document reconciling which manifest governs RC2 |
| Authoritative release lock | OD-3 = D; no lock recognized; version mismatch (RC3-DRAFT lock vs v1.4.0 runners) | Owner decision or document establishing an authoritative lock |
| Seed formula conflict | OD-4 = C; frozen 3-arg vs 4-arg+btag; no runner fully compliant | Owner decision (D-C-Opt1/Opt2/Opt3) + formal amendment if Opt2 |
| Task manifest denominator | DQ-1; 278 raw vs 275 applicable; hashes marked NOT APPROVED | Owner-approved exact task manifest with serialization and hash |
| Multiplicity denominator | DQ-2; Holm not established; 148 vs 153 unexplained | Separate preregistered multiplicity rule via governed amendment |
| M-04 supporting-record provenance | DQ-5; two serial-runner identities cited across copies; no authoritative copy | Separate owner-approved append-only erratum formally applied to M-04 record |
| Runtime lock enforcement | OD-5 = B; `verify_release_lock()` never called in any `main()` | Implementation in isolated staging + owner approval |
| Independent critic signoff | PENDING; OpenCode review does not constitute external signoff | External critic APPROVED record |
| Governance preconditions | PAUSED, STOP, NOT ALLOW, Layer 2 NOT READY, Layer 3 NOT PRESENT | Owner/governance actions (all six must hold) |
| Git blob SHA claims | Requires Git object API access; not available from raw file downloads | Git object API verification or removal as unverified |

---

## 13. WHETHER EXTERNAL CRITIC VERDICT REMAINS VALID

**The external critic's overall verdict — "MATERIAL CONTRADICTIONS — PACKAGE NOT READY FOR OWNER REVIEW" — remains broadly valid, but with one material correction:**

The auditor's claim that SHA256SUMS.txt has "27 entries" is **incorrect**. The actual count is 26 entries, confirmed byte-for-byte in both local and GitHub copies. The Supplemental QC Erratum's "26 entries" statement is correct and should not be "corrected" to 27. This is a counting error by the auditor (miscounting manifests as 5 instead of 4 in the 4+4+13+5+1 breakdown).

All other major findings of the external audit are **confirmed** by independent primary-source verification:
- Package composition (41 files, 33 + 8) verified
- M-04 four-copy structure with 5 differing lines verified
- Runner source-line claims verified against actual source
- Manifest contents verified by recomputation
- Owner Decisions Log entries D1–D10, OD-1–OD-5, M-13 verified
- No confirmatory execution occurred
- Runtime lock enforcement absent in all four runners
- Seed formula conflict verified
- Manifest-runner binding conflict verified
- 17/17 module claim refuted
- Hypothesis registry path substitution confirmed
- README attribution error confirmed
- 148 vs 153 discrepancy confirmed as unexplained
- Git blob SHA claims unverified

**Correction required:** One append-only QC finding (QC-01) documenting the auditor's 26-vs-27 counting error. The original external report file must NOT be modified. The correction is recorded here in this reconciliation document.

**Overall assessment:** The package is NOT ready for owner review. The external critic's verdict stands, subject to the QC-01 correction. All 21 contradiction register items have been independently assessed: 12 confirmed, 1 confirmed with qualification, 2 contradicted (including the auditor's own G2 count error), 1 insufficient evidence. No item was left unassessed.

---

**End of reconciliation report.** No governance records were modified. No code was executed. No RNG was consumed. No owner decisions were made.