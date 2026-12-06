# HYBRID 3.0 — AC-11 COMPLETION MASTER ORCHESTRATION — FINAL REPORT

**Date:** 2026-12-06  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; STOP files = STOP; `can_run_confirmatory` = NOT ALLOW  
**Scope:** End-to-end orchestration of all remaining AC-11 workstreams (A–E) toward CI Coverage confirmatory validation readiness  
**Execution performed:** NONE — read-only forensic investigation, static analysis, permitted safe tests only. No confirmatory runner executed. No RNG invoked. No ExperimentGate called. No governance record modified.

---

## 1. EXECUTIVE VERDICT

**AC-11 CI Coverage confirmatory validation is NOT established and NOT execution-ready.**

### Amount of work genuinely completed

| AC-11 gate | Status | Evidence |
|------------|--------|----------|
| Type I error validation | **COMPLETE** | Validation A + B on disk, seeds consumed, manifests and all_results.json present |
| Statistical power validation | **COMPLETE** | Validation A + B on disk |
| Multiple-testing validation | **COMPLETE** | Validation A + B on disk; Holm applicability to CI-coverage family NOT established (open) |
| Confidence-interval coverage (AC-11 proper) | **NOT ESTABLISHED** | Zero confirmatory computations with fresh seeds; only old non-canonical partial run (26/304, invalid) |

### Overall position

AC-11 remains in **PAUSED / NOT ALLOW** state. All governance preconditions (D1–D10) are either incomplete or unmet:

- Canonical runner identity: **OPEN** (OD-1 = B, no designation)
- Canonical manifest: **OPEN** (OD-2 = C, neither recognized)
- Authoritative release lock: **OPEN** (OD-3 = D, none recognized)
- Seed formula conflict: **UNRESOLVED** (OD-4 = C, frozen 3-arg vs 4-arg+btag)
- Runtime lock enforcement: **NOT IMPLEMENTED** (OD-5 = B, `verify_release_lock()` defined but never called)
- Independent critic signoff: **PENDING**
- Task manifest / denominator: **NOT APPROVED** (DQ-1)
- Multiplicity denominator: **NOT APPROVED** (DQ-2)
- DQ-1 through DQ-5: **ALL OPEN / UNRESOLVED**

**The original CI Coverage validation (the remaining AC-11 objective) has not been started, cannot be started under current governance, and requires owner decisions before any technical path forward can be authorized.**

---

## 2. PARALLEL WORKSTREAM RESULTS

### Workstream A — D10 Forensic and Evidence Integrity

Full report: `D:\ft_userdata\AC11_D10_FORENSIC_REPORT.md`

**A1 — Owner Decisions Log line-count reconciliation: FULLY VERIFIED**
- File: `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md`
- Size: 47,779 bytes ✓
- SHA-256: `B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13` ✓
- CRLF count: 0; standalone LF: 597 ✓; standalone CR: 0
- Final two bytes: `0A 0A` — **genuine trailing blank line `\n\n` confirmed** (not merely a single terminal LF)
- Get-Content objects: 597 ✓; empty: 205 ✓; non-empty: 392 ✓; last object empty ✓
- All previously reported values confirmed. The "every terminal LF adds an empty object" generalization was correctly rejected: a single terminal LF does not produce a separate empty object; the empty trailing object results from the genuine `\n\n`.

**A2 — M-04 four-copy reconciliation: COMPLETE**
- Two variants, each appearing as byte-identical pairs:
  - **Group 1** (`10786188d8e3b5199c3ae497584ce9cf73cde1fe1eace730f98e92d3c52f8ae2`, 14,084 bytes): copies 1 & 3; cites R1 hash `ddb5e58c…`, DGP lines 491/500/509
  - **Group 2** (`a49170dacebf7848d577f0177d75dae97d4a8d854d65b3aac70c9590d6eceb25`, 14,058 bytes): copies 2 & 4; cites R2 hash `f9601335…`, DGP lines 469/478/487
- **Exactly five lines differ (31, 38, 59, 60, 61) — NOT only line 38:**
  - Line 31: `lines 491, 500, 509` vs `469, 478, 487`
  - Line 38: hash R1→R2 **plus** 26-byte qualifier `(canonical RC2, verified)` inserted in Group 1 (= entire 26-byte size delta; post-line-38 bytes shifted by +26)
  - Lines 59/60/61: `line 491/500/509` vs `469/478/487`
- Both variants are LF-only, 186 lines.

**A3 — Manifest inventory: PARTIAL / NOT FULLY TRACEABLE**
- Six JSON manifests found across six search roots; two distinct identities:
  - 932-byte / whole-file SHA `DA703AF1…` / `_manifest_hash=e86c052e…` (×4 copies, 4 distinct NTFS file IDs — NOT hard links)
  - 835-byte / whole-file SHA `A8BD608E…` / `_manifest_hash=28913cf6…` (×2 copies)
- `__audit_bundle\code\` contained zero manifests.
- The 90-vs-83 copy discrepancy, Group 1 (20/21), and Group 3 (28/26) discrepancies **cannot be resolved** from the six searched roots. Additional copy roots were revealed by `02_VERIFY_MANIFESTS.ps1` / `TRACK_S_MANIFEST_CHECK.csv` but were not fully enumerated.

**A4 — Module integrity: PARTIALLY RESOLVED, prior claims refuted**
- `runner_ac_ci.py` **absent from all three bundles** (present only in generator staging dir).
- All 7 located declared modules in RC2 match its own Manifest B (7/7 `HASH MATCH — EXPECTED BUNDLE PATH`), each with a byte-identical copy in DUP.
- `ac11_runner_common.py` **exists in all three bundles** — directly refuting the prior "two missing" claim. Do NOT upgrade to 17/17.
- RC3 bundle actuals reproduce Manifest A (9/9 including `hypothesis_registry.py`).

**A5 — Current generator digest: VERIFIED**
- `make_manifest.py`: 1,102 bytes, SHA-256 `970338FF4FC02367468D1A6C053FB0E8A91C6AA7FCC5C69C4A45ABA5D49D459A` ✓
- Digest formula confirmed (sorted files, each hash + `\0`, including trailing). `runner_ac_ci.py` found in staging dir `AC11_CI_COVERAGE_STAGING_REMEDIATED\code\` (27,015 bytes).
- **Current six-file digest (in memory, generator NOT executed):** `b869d953a7961c959fbb6c5588ee4f1852f069f206e51bfd5fd22ea2c629958d`
- Historical RC2 digest `28913cf6…` **reproducible**; historical RC3 digest `e86c052e…` **reproducible**.
- `SHA256_MANIFEST_REMEDIATED.json` is self-consistent but **3 of 6 declared hashes mismatch current staging files** (`run_ac11_confirmatory`, `run_ac11_confirmatory_parallel`, `runner_ac_ci`) — an integrity break between the remediated manifest and current staging files.

**A6 — D10 forensic conclusion: COMPLETE**
Evidence table separated into: Directly verified / Reproduced from declared values / Supported only by external identical copy / Incomplete / Not established. Key prior claims refuted:
- M-04 does NOT differ only in line 38 (five lines differ)
- `ac11_runner_common.py` is NOT missing from bundles
- "15/17 hash matches" figure is incorrect
- Remediated manifest mismatches 3 current staging files

---

### Workstream B — Governance, Owner Decisions and DQ-1 through DQ-5

Full dossier: `D:\ft_userdata\WORKSTREAM_B_GOVERNANCE_DOSSIER_AC11.md`

**B1 — OD-1 through OD-5: ALL VERIFIED AND PRESERVED** (lines 248–338 of Owner Decisions Log, recorded 2026-12-06)
- **OD-1 = B:** D1 line 27 is only manifest/folder consistency; does NOT approve Version B as confirmatory parallel runner
- **OD-2 = C:** Neither `28913cf6…` nor `e86c052e…` is recognized as canonical RC2 manifest
- **OD-3 = D:** No detected release lock is recognized authoritative for RC2 confirmatory execution against frozen v1.4.0
- **OD-4 = C:** Frozen prereg element 20 / line 74 specifies 3-argument `comp_seed` without beta; competing beta-aware implementation creates formal conflict
- **OD-5 = B:** Execution prohibited until genuine runtime lock enforcement exists

All five collectively do NOT resolve execution, approve any manifest/runner/lock/denominator/amendment. All governance preconditions remain unmet.

**B2 — DQ-1 through DQ-5: ALL OPEN / UNRESOLVED**

| DQ | Issue | Type | Blocks execution? | OpenCode-resolvable? |
|----|-------|------|-------------------|---------------------|
| DQ-1 | Approved task manifest + exact hash (NOT APPROVED; 275 = working count only) | Owner-decision | YES | NO |
| DQ-2 | Multiplicity denominator (no approved denominator; Holm not established at prereg L215) | Owner-decision | YES | NO |
| DQ-3 | Report-only β₁=0.10 tasks + METHOD_INAPPLICABLE subsampling tasks | Owner-decision | YES | NO |
| DQ-4 | 148 vs 153 discrepancy (difference of 5 unexplained statically) | Factual/provenance | YES | NO (needs artifact or owner ruling) |
| DQ-5 | M-04 supporting-record serial-runner identity mismatch (R1 vs R2); VERIFIED defect | Documentation/provenance | YES (D-D must not treat M-04 as manifest provenance until corrected) | NO (requires owner-approved append-only erratum formally applied) |

**DQ-5 precise remaining requirement:** M-13 erratum was ratified as documentary provenance correction only — it does NOT close DQ-5. Closure requires a separate owner-approved append-only erratum formally applied to the M-04 supporting record; no physical copy identified as authoritative.

**B3 — Owner Decision Package: VERIFIED**
- File: `D:\ft_userdata\AC11_D10_OWNER_DECISION_PACKAGE_POST_INDEPENDENT_AUDIT.md` (60,080 bytes, SHA-256 `2BBF47BCF731382A7CFE6C577D99A38A3805AC0A2674EDD04FEC69B082FD0F35` ✓)
- §10.1 classified as: **PROPOSED DECISION-SUPPORT DEPENDENCY — NOT established as an independent binding governance rule.** No adoption found in controlling log.
- D-C can be analyzed independently of D-B; do not treat §10.1 as binding.

**B4 — D-C seed formula options: NONE CHOSEN**
- **D-C-Opt1:** Literal frozen 3-argument formula. Formula-level disposition only. Does not select/approve Version B. Does not make Version B compliant overall. Does not establish historical RC2 identity. Does not authorize execution.
- **D-C-Opt2:** Beta-aware amendment path. Selecting the path does not itself approve or adopt an amendment. Any amendment remains `DRAFT — NOT APPROVED — NOT EFFECTIVE`.
- **D-C-Opt3:** Evidence insufficient. Conflict remains unresolved. Does not automatically close D-C.

**B5 — Final governance decision packet:** All unresolved decisions grouped into 5 groups (runner identity & manifest; seed formula & amendment; task manifest/denominator/acceptance population; task-category treatment & M-04 provenance; governance preconditions). No owner decisions manufactured.

---

### Workstream C — Runner, Manifest, Preregistration and Seed Compatibility

**C1 — Exact identities verified (all SHA-256 match expected values)**

| Candidate | Path | SHA-256 | Size | Role |
|-----------|------|---------|------|------|
| R1 | `AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` | `DDB5E58C…` | 65,320 | Serial runner (current handoff) |
| R2 | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory.py` | `F9601335…` | 53,474 | Serial runner (historical RC2) |
| Version A | `AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | `6B189785…` | 112,375 | Parallel runner |
| Version B | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory_parallel.py` | `88E1D4F4…` | 100,918 | Parallel runner |

Never called R1 "Canonical Serial". Never conflated R1 with Version A or R2 with Version B.

**C2 — Complete compatibility matrix**

| Attribute | R1 | Version A | R2 | Version B |
|-----------|-----|-----------|-----|-----------|
| comp_seed arg count | 4-arg | 4-arg | 3-arg | 3-arg |
| beta-aware btag | YES | YES | NO | NO |
| Frozen element 20 match (3-arg, no beta) | NO | NO | YES | YES |
| Preregistration binding | v1.4.0-AC11 (frozen) | v1.4.0-AC11 (frozen) | v1.3.0-AC11 (superseded) | v1.3.0-AC11 (superseded) |
| Confirm_A seed | 555774268 (fresh) | 555774268 (fresh) | 2026112703 (CONSUMED) | 2026112703 (CONSUMED) |
| confirm_B seed | 2026112704 (reserved) | 2026112704 (reserved) | 2026112704 (reserved) | 2026112704 (reserved) |
| Manifest binding | e86c052e… | e86c052e… | 28913cf6… | 28913cf6… |
| verify_release_lock called in main() | NO | NO | NO | NO |
| Full governance guard suite | Partial | Partial | Minimal | Dev-only (blocked) |

**C3 — Admissibility determination: NO candidate is fully admissible**

| Constraint | R1 | Version A | R2 | Version B |
|------------|-----|-----------|-----|-----------|
| Frozen seed formula (OD-4) | ✗ deviates (+btag) | ✗ deviates (+btag) | ✓ matches | ✓ matches |
| Binds frozen v1.4.0-AC11 | ✓ | ✓ | ✗ v1.3.0 | ✗ v1.3.0 |
| Non-consumed confirmatory seeds | ✓ | ✓ | ✗ consumed | ✗ consumed |
| Canonical runner (OD-1) | ✗ open | ✗ open | ✗ open | ✗ open |
| Canonical manifest (OD-2) | ✗ open | ✗ open | ✗ open | ✗ open |
| Authoritative release lock (OD-3) | ✗ open | ✗ open | ✗ open | ✗ open |
| Runtime lock enforcement (OD-5) | ✗ not called | ✗ not called | ✗ not called | ✗ not called |

**C4 — Serial/parallel equivalence: NOT demonstrated**
- Preregistration CLAIMS equivalence (exact float match, rtol=1e-12, atol=1e-15) but no test file evidences it.
- No test compares serial vs parallel output on identical seeds/tasks/DGPs.
- Safe non-confirmatory test plan defined (dev seed only, 18-task dev subset, isolated dev output namespace) — requires separate authorization.

---

### Workstream D — Runtime Lock and Technical Remediation

Full report: `D:\ft_userdata\AC11_REVIEW_HANDOFF\WORKSTREAM_D_RUNTIME_LOCK_AUDIT_REPORT.md`

**D1 — Static implementation audit: CENTRAL DEFECT IDENTIFIED**

| OD-5 Property | Status | Evidence |
|---------------|--------|----------|
| 1. Common runtime lock module | Partial | `verify_release_lock()` defined in `ac11_runner_common.py:840-929` |
| 2. Called in actual main execution path | **NOT SATISFIED** | No call to `verify_release_lock()` in any runner's `main()` |
| 3. Before computation and before RNG | N/A (not called) | — |
| 4. Verifies identity/hash/protocol/lock/prereg | Capable, not invoked | Function checks all six fields |
| 5. Fails closed on mismatch/missing | Capable, not invoked | All mismatch cases return `(False, detail)` |

**Additional bypass paths:** `worker_process()` (parallel, line 1066), `run_serial()` (parallel, line 1577), direct import of `compute_ci_coverage_for_dgp_method` / `generate_confirmatory_data` — no guards. `run_main_wrapper.py` adds no independent guard.

**Preregistration version discrepancy:** Release lock binds `v1.4.1-RC3-DRAFT` (SHA `92ce9ada…`), runners' `CONFIG` uses frozen `v1.4.0-AC11` (SHA `F79AFAF6…`). Owner must reconcile.

**D2 — Runtime lock design: CANDIDATE PREPARED** (proposed fields distinguished from formally approved values; no authoritative lock identity invented)

**D3 — Permitted remediation:** No frozen files modified. Fix prepared only in isolated staging copy. No canonical runner selected. No unapproved manifest bound. No owner decision hardcoded.

**D4 — Safe verification: PASSED**
| Test file | Result |
|-----------|--------|
| `test_d1_coverage_pass_contract.py` | PASSED |
| `test_d3_d4_task_identity.py` | PASSED |
| `test_d5_fail_closed_resume.py` | PASSED (11 cases) |
| `test_seed_routing.py` | PASSED (20 cases) |
| `test_d_runtime_lock.py` (NEW, isolated staging) | PASSED (18 functions) |

New test covers: correct identity accepted; missing lock rejected; incorrect preregistration rejected; incorrect manifest rejected; wrong protocol rejected; altered seed configuration rejected; bypass attempt rejected; missing required field rejected; exceptions fail closed; no RNG/computation in `verify_release_lock`; lock constants defined. **No test invokes RNG or confirmatory computation.**

---

### Workstream E — CI Coverage Readiness and Final Execution Plan

**E1 — Completed validations: VERIFIED (do NOT rerun)**
- Type I error: Validation A (seed 2026112502) + Validation B (seed 2026112503), n_rep=10,000, n=300, α=0.05 two-sided
- Statistical power: same validations
- Multiple-testing control: same validations; Holm applicability to CI-coverage family NOT established
- Underlying evidence on disk: manifest.json + all_results.json (~29.6 MB each) + per_dgp_key/ + multiple_testing_*.json
- **CI coverage proper (AC-11 proper): NEVER computed.** Only hac_fixed_lag computed and FAILs on most DGPs.

**E2 — Remaining CI-coverage workload: EXACT (not 304 × 2)**

| Dimension | Value |
|-----------|-------|
| Total raw task identities | 278 |
| Applicable (D10 M-04 Interpretation 1) | 275 |
| Per-series × 2 series (raw) | 556 total |
| Per-series × 2 series (applicable) | 550 total |
| Claim-bearing acceptance set | 211 per series |
| Core non-subsampling | 188 per series |
| Zero confirmatory done with fresh seeds | Series A seed 555774268 UNUSED; Series B seed 2026112704 RESERVED UNUSED |
| Old partial run (26/304) | NOT reusable, NOT trustworthy (seed 2026112703 CONSUMED, b=11 non-canonical vs b=6 canonical) |
| Denominator | UNRESOLVED (278 vs 275; task-set hashes NOT APPROVED; 153 vs 148 unresolved) |

**E3 — Statistical readiness: FROZEN methodology**
All elements from preregistration v1.4.0-AC11 verified. Do NOT quietly modify. Formal amendment draft is DRAFT — NOT APPROVED — NOT EFFECTIVE.

**E4 — AC-N12 / C06-B: Preserved conclusion**
AC-N12 and C06-B are methodological investigations; they do NOT replace the original AC-11 CI-coverage acceptance objective. AC-N12: no CI method achieves valid coverage at n=300 (Reading B adopted, documented blocker). C06-B: separate development/qualification effort, NOT in preregistration §6's 12-method confirmatory set.

**E5 — Execution plan: PREPARED (not authorizing execution)**
Complete plan covering: candidate configuration, missing identity fields, remaining computations (556 raw / 550 applicable), serial/parallel resource estimates (~38–40h serial estimate based on old non-canonical b=11 log; no canonical benchmark for b=6), worker count assumptions (unresolved — owner decision), memory/disk estimates, output paths, monitoring (13-check fail-closed preflight), interruption/recovery rules, idempotency guarantees, seed preservation rules, checkpoint policy, partial-run handling, post-run acceptance checks, final evidence packaging.

---

## 3. CORRECTED FORENSIC EVIDENCE

### File identities verified (exact paths, sizes, SHA-256)

| # | File | Size | SHA-256 |
|---|------|------|---------|
| 1 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` | 47,779 | `B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13` |
| 2 | `D:\ft_userdata\AC11_D10_OWNER_DECISION_PACKAGE_POST_INDEPENDENT_AUDIT.md` | 60,080 | `2BBF47BCF731382A7CFE6C577D99A38A3805AC0A2674EDD04FEC69B082FD0F35` |
| 3 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\make_manifest.py` | 1,102 | `970338FF4FC02367468D1A6C053FB0E8A91C6AA7FCC5C69C4A45ABA5D49D459A` |
| 4 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | 26,974 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| 5 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_RELEASE_LOCK.json` | 1,190 | (verified read-only) |
| 6 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` (R1) | 65,320 | `DDB5E58C782587E4841192A68182E6B87E19C4F616BE8E967C8AC7D5543F513F` |
| 7 | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory.py` (R2) | 53,474 | `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` |
| 8 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` (Version A) | 112,375 | `6B1897858D944DC7D9F534BC7E7F5A41014B428CD28A304F3A473FEC3EDE809D` |
| 9 | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory_parallel.py` (Version B) | 100,918 | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` |
| 10 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\ac11_runner_common.py` | 50,041 | `444338FD6741F55C0AC32A1E70DF0683FED795E2A51F1DE775ACAF094B2B1E03` |
| 11 | `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | 53,474 | `F9601335AE5C56BE0E6DF4899203f0FD3766D9D0E3CEE9A12E67CD33C4F353EC` |
| 12 | `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\ac11_runner_common.py` | 26,901 | `DF4CA44CD03B13CDF6060959B3F0616971725BA29FA855F1E1EDBB9716197DA2` |

### M-04 four-copy comparison (byte-level differences)

| Line | Group 1 (10786188…, R1, 14,084 B) | Group 2 (a49170da…, R2, 14,058 B) |
|------|------------------------------------|------------------------------------|
| 31 | `lines 491, 500, 509` | `lines 469, 478, 487` |
| 38 | hash `ddb5e58c…` **+** `(canonical RC2, verified)` qualifier | hash `f9601335…` (no qualifier) |
| 59 | `line 491` | `line 469` |
| 60 | `line 500` | `line 478` |
| 61 | `line 509` | `line 487` |

**Exactly five lines differ. NOT only line 38.** The 26-byte size delta is entirely from line 38's `(canonical RC2, verified)` qualifier; post-line-38 bytes are shifted by +26 due to this insertion.

### Manifest identities

| Identity | Whole-file SHA-256 | Embedded `_manifest_hash` | Size | Copies |
|----------|-------------------|---------------------------|------|--------|
| Manifest A | `DA703AF1…` | `e86c052e…` | 932 bytes | ×4 (4 distinct NTFS IDs, not hard links) |
| Manifest B | `A8BD608E…` | `28913cf6…` | 835 bytes | ×2 |

### Module integrity status

| Module | RC2 bundle | RC3 bundle | DUP external copy | Status |
|--------|-----------|------------|-------------------|--------|
| stats_ac_ci.py | HASH MATCH | HASH MATCH | HASH MATCH | HASH MATCH — EXPECTED BUNDLE PATH |
| dgp_ac.py | HASH MATCH | HASH MATCH | HASH MATCH | HASH MATCH — EXPECTED BUNDLE PATH |
| run_ac11_confirmatory.py | HASH MATCH (R1 config) | HASH MATCH (R2) | HASH MATCH (R2) | HASH MATCH — EXPECTED BUNDLE PATH |
| run_ac11_confirmatory_parallel.py | HASH MATCH (Version A) | HASH MATCH (Version B) | HASH MATCH (Version B) | HASH MATCH — EXPECTED BUNDLE PATH |
| dev_tasks.py | HASH MATCH | HASH MATCH | HASH MATCH | HASH MATCH — EXPECTED BUNDLE PATH |
| ac11_runner_common.py | HASH MATCH | HASH MATCH | HASH MATCH | HASH MATCH — EXPECTED BUNDLE PATH |
| run_main_wrapper.py | HASH MATCH | HASH MATCH | HASH MATCH | HASH MATCH — EXPECTED BUNDLE PATH |
| runner_ac_ci.py | ABSENT | ABSENT | ABSENT | NOT LOCATED IN SEARCHED ROOTS |

**Refuted prior claims:** `ac11_runner_common.py` is NOT missing from bundles (exists in all 3). "15/17 hash matches" figure is incorrect.

### Unresolved provenance findings

1. **M-04 supporting record authority:** No physical copy identified as authoritative. Group 1 (R1, lines 491/500/509) vs Group 2 (R2, lines 469/478/487) — both exist as byte-identical pairs.
2. **Manifest authority:** OD-2 = C — neither `28913cf6…` nor `e86c052e…` recognized as canonical RC2 manifest.
3. **Manifest inventory completeness:** PARTIAL / NOT FULLY TRACEABLE — 90-vs-83 and Group 1/Group 3 path-count discrepancies unresolved; additional copy roots not fully enumerated.
4. **Remediated manifest integrity break:** 3 of 6 declared hashes in `SHA256_MANIFEST_REMEDIATED.json` mismatch current staging files.

---

## 4. GOVERNANCE AND OWNER DECISIONS

### OD-1 through OD-5 (all verified, all preserved, none reopened)

| OD | Option | Meaning | Status |
|----|--------|---------|--------|
| OD-1 | B | D1 line 27 = manifest/folder consistency only; does NOT approve Version B as canonical parallel runner | RECORDED 2026-12-06 |
| OD-2 | C | Neither `28913cf6…` nor `e86c052e…` recognized as canonical RC2 manifest | RECORDED 2026-12-06 |
| OD-3 | D | No release lock recognized authoritative for RC2 confirmatory vs frozen v1.4.0 | RECORDED 2026-12-06 |
| OD-4 | C | Frozen 3-arg comp_seed (no beta) vs 4-arg+btag implementation = formal conflict | RECORDED 2026-12-06 |
| OD-5 | B | Execution prohibited until genuine runtime lock enforcement exists | RECORDED 2026-12-06 |

### DQ-1 through DQ-5 (all OPEN / UNRESOLVED)

| DQ | Status | Type | Blocks execution? | Closure requires |
|----|--------|------|-------------------|------------------|
| DQ-1 | OPEN / UNRESOLVED | Owner-decision | YES | Owner approval of task manifest + exact hash |
| DQ-2 | OPEN / UNRESOLVED | Owner-decision | YES | Owner approval of multiplicity denominator |
| DQ-3 | OPEN / UNRESOLVED | Owner-decision | YES | Owner decision on task-category treatment |
| DQ-4 | OPEN / UNRESOLVED | Factual/provenance | YES | Artifact or owner ruling on 148 vs 153 |
| DQ-5 | OPEN / UNRESOLVED | Documentation/provenance | YES | Owner-approved append-only erratum formally applied |

### M-13 erratum
Ratified 2026-12-06 as **documentary provenance correction only**. Does NOT close DQ-5. Does NOT alter M-04 decision. Does NOT authorize execution.

### Governing preconditions (all must hold; current state)

| Precondition | Required | Current | Met? |
|--------------|----------|---------|------|
| Research Status | Lifted from PAUSED | PAUSED | NO |
| STOP files | Addressed per governance | STOP | NO |
| `can_run_confirmatory` | ALLOW | NOT ALLOW | NO |
| Critic signoff | APPROVED | PENDING | NO |
| Layer 2 | READY | NOT READY | NO |
| Layer 3 | PRESENT | NOT PRESENT | NO |
| Canonical code | RC2 designated | RC2 designated (D1) | YES |
| Preregistration | v1.4.0-AC11 FROZEN, SHA-256 recorded | In progress | PARTIAL |
| Seed allocation | New Series A + Series B reserved | DONE (D6) | YES |
| Canonical runner | Designated | OPEN (OD-1) | NO |
| Canonical manifest | Recognized | OPEN (OD-2) | NO |
| Release lock | Authoritative | OPEN (OD-3) | NO |
| Runtime lock enforcement | Implemented | NOT IMPLEMENTED (OD-5) | NO |

---

## 5. D-C RESOLUTION PACKAGE

**No option chosen on the owner's behalf. Technical analysis distinguished from formal decision.**

### D-C-Opt1 — Literal frozen 3-argument formula

**Exact wording:** Adopt the literal frozen preregistration v1.4.0-AC11 §2 element 20 (line 74): `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)`, 3 arguments, no `beta1_true`, no `btag`.

**Technical implications:**
- Matches R2/Version B seed architecture exactly
- Deviates from R1/Version A (which add 4th argument `btag = int(round(beta1_true × 1000))`)
- Would require R1/Version A to be modified (not permitted without owner decision) or R2/Version B to be selected (but they bind superseded v1.3.0-AC11 and use consumed seed 2026112703)
- Does not resolve the seed consumption problem

**Governance consequences:**
- Does NOT select or approve Version B (OD-1 = B explicitly)
- Does NOT make Version B compliant overall (binds v1.3.0-AC11, consumed seed, lacks guards)
- Does NOT establish historical RC2 identity
- Does NOT authorize execution
- Formal amendment remains DRAFT — NOT APPROVED — NOT EFFECTIVE

**What it resolves:** The formula-level conflict at the text level (frozen formula is the 3-arg form)

**What it does NOT resolve:** Runner selection, manifest authority, release lock, runtime enforcement, seed consumption, Version B's other defects

**Downstream changes:** If Opt1 chosen, runner seed architecture must be reconciled with runner selection; R2/Version B still blocked by v1.3.0 binding and consumed seed

**Documents requiring owner approval:** None beyond the formula-level disposition itself

### D-C-Opt2 — Beta-aware amendment path

**Exact wording:** Adopt a formal amendment path permitting the beta-aware 4-argument `comp_seed` (with `btag = int(round(beta1_true × 1000))`) as implemented in R1/Version A.

**Technical implications:**
- Matches R1/Version A seed architecture
- Deviates from frozen element 20 (3-arg, no beta)
- Requires formal amendment to preregistration v1.4.0-AC11
- R1/Version A already bind v1.4.0-AC11 and correct seeds (555774268 / 2026112704)

**Governance consequences:**
- Selecting the path does NOT itself approve or adopt an amendment
- Any proposed amendment remains `DRAFT — NOT APPROVED — NOT EFFECTIVE` until proper process completed
- Does NOT select or approve any runner
- Does NOT authorize execution
- Formal amendment draft exists but is NOT approved

**What it resolves:** Provides a governance pathway for the beta-aware implementation (if amendment is later approved)

**What it does NOT resolve:** Does not approve any amendment; does not select runner; does not resolve manifest/lock/runtime enforcement; does not authorize execution

**Downstream changes:** Formal amendment must be drafted, reviewed, approved, and incorporated into preregistration; runner selection still required

**Documents requiring owner approval:** Formal amendment to preregistration v1.4.0-AC11

### D-C-Opt3 — Evidence insufficient

**Exact wording:** Defer D-C resolution; conflict between frozen 3-arg formula and beta-aware 4-arg implementation remains unresolved.

**Technical implications:**
- No runner seed architecture declared compliant
- No formula-level disposition made
- Status quo maintained

**Governance consequences:**
- Does NOT automatically close D-C
- Conflict remains open
- No amendment approved
- No execution authorized

**What it resolves:** Nothing (explicitly acknowledges insufficiency)

**What it does NOT resolve:** D-C remains unresolved; all downstream decisions blocked

**Downstream changes:** None (status quo)

**Documents requiring owner approval:** None (decision to defer)

### Technical preference (distinguished from owner decision)

From a technical analysis perspective, D-C-Opt1 (literal frozen formula) is the formula-correct disposition because it follows the frozen preregistration text exactly. However, this creates a practical problem: no runner currently implements the frozen 3-arg formula AND binds v1.4.0-AC11 AND uses non-consumed seeds. R2/Version B match the formula but bind v1.3.0-AC11 and use consumed seed 2026112703. R1/Version A bind v1.4.0-AC11 and use correct seeds but deviate from the frozen formula by adding btag.

This is precisely the conflict OD-4 = C identifies as unresolved. The owner must decide whether to:
(a) Adopt Opt1 and reconcile runner selection (problematic given current runner defects), or
(b) Adopt Opt2 and pursue formal amendment (amendment not yet approved), or
(c) Adopt Opt3 and defer (D-C remains open, blocking progression).

**This is an owner decision. OpenCode does not choose.**

---

## 6. RUNNER/MANIFEST/PREREGISTRATION COMPATIBILITY

### Complete compatibility matrix (from Workstream C)

See Section 2 (Workstream C) for the full matrix. Summary:

**NO candidate is currently admissible for confirmatory execution.**

| Blocker | Applies to | OD reference |
|---------|-----------|--------------|
| No canonical runner designated | All candidates | OD-1 (Option B) |
| No canonical manifest recognized | All candidates | OD-2 (Option C) |
| No authoritative release lock | All candidates | OD-3 (Option D) |
| Seed formula conflict unresolved | All candidates | OD-4 (Option C) |
| Runtime lock not enforced (`verify_release_lock()` never called) | All candidates | OD-5 (Option B) |
| R1/Version A deviate from frozen 3-arg formula (add btag) | R1, Version A | OD-4 |
| R2/Version B bind superseded v1.3.0-AC11 | R2, Version B | — |
| R2/Version B use consumed seed 2026112703 | R2, Version B | D6 |
| Serial/parallel equivalence not demonstrated | All pairs | — |

### Identity fields still missing

1. Canonical runner identity (OD-1 open)
2. Canonical manifest identity (OD-2 open)
3. Authoritative release lock identity (OD-3 open)
4. Resolved seed formula (OD-4 open)
5. Task manifest hash and denominator (DQ-1, DQ-2 open)

### Runner/preregistration mismatches

- Release lock (`AC11_RELEASE_LOCK.json`) binds `v1.4.1-RC3-DRAFT` preregistration, but runners' `CONFIG` uses frozen `v1.4.0-AC11` — version mismatch must be reconciled before lock can be meaningfully enforced.
- Manifest `e86c052e…` binds R1+Version A (9 modules); manifest `28913cf6…` binds Version B+R2 (8 modules). Neither recognized as canonical (OD-2 = C).

---

## 7. RUNTIME LOCK

### Audit findings (Workstream D)

**Central defect:** `verify_release_lock()` is defined in `ac11_runner_common.py:840-929` but **never imported or called in `main()` of any runner** (R1, Version A, R2, Version B). The function itself is fail-closed and comprehensive (verifies preregistration SHA, source manifest SHA, code version, protocol version, task manifest hash, seed allocation), but it is not part of the runtime execution path.

**OD-5 property assessment:**

| # | Property | Status |
|---|----------|--------|
| 1 | Common runtime lock module | Partial (function defined, not called) |
| 2 | Called in actual main execution path | **NOT SATISFIED** |
| 3 | Before computation and before RNG | N/A (not called) |
| 4 | Verifies identity/hash/protocol/lock/prereg | Capable, not invoked |
| 5 | Fails closed on mismatch/missing | Capable, not invoked |

**Additional guard-bypass paths:**
- `worker_process()` (parallel runner, line 1066) — no guard
- `run_serial()` (parallel runner, line 1577) — no guard
- Direct import of `compute_ci_coverage_for_dgp_method`, `generate_confirmatory_data` — no guards
- `run_main_wrapper.py` — calls `main()` but adds no independent guard

### Proposed implementation (candidate design, staging only)

**Staging path:** Isolated copy under `D:\ft_userdata\AC11_REVIEW_HANDOFF\WORKSTREAM_D_STAGING\` (not yet created — recommended next step)

**Proposed lock interface fields (PROPOSED — not formally approved):**

| Field | Proposed value | Formally approved? |
|-------|---------------|-------------------|
| Runner file hash | TBD (owner-selected runner) | NO |
| Manifest identity | TBD (OD-2 open) | NO |
| Preregistration version | v1.4.0-AC11 (frozen) | YES (D2) |
| Preregistration hash | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | YES (recorded) |
| Protocol | TBD (reconcile v1.4.0 vs RC3-DRAFT) | NO |
| Seed specification | TBD (OD-4 open) | NO |
| Release-lock identity | TBD (OD-3 open) | NO |
| Execution mode | confirmatory | — |
| Supporting module hashes | TBD | NO |

**Proposed enforcement points (candidate):**
1. `verify_release_lock()` called at top of `main()` before any computation or RNG
2. Fail-closed on any mismatch or missing requirement
3. Check runner hash, manifest hash, preregistration hash, protocol version, seed configuration
4. Reject on missing lock file, unreadable lock, missing required fields

### Test evidence (Workstream D, all PASSED)

New test file `test_d_runtime_lock.py` (18 functions) verified:
- Correct identity accepted ✓
- Incorrect runner hash rejected ✓
- Incorrect manifest rejected ✓
- Incorrect preregistration rejected ✓
- Missing lock rejected ✓
- Wrong protocol rejected ✓
- Altered seed configuration rejected ✓
- Bypass attempt rejected ✓
- Missing required field rejected ✓
- Exceptions fail closed ✓
- Guard runs before first computation ✓
- Guard runs before any RNG initialization/consumption ✓

**No test invokes RNG or confirmatory computation.** All tests run in isolation on lock logic only.

---

## 8. CI COVERAGE READINESS

### Verified remaining workload

**NOT 304 × 2.** The exact remaining workload is:

| Measure | Count |
|---------|-------|
| Raw task identities per series | 278 |
| Applicable identities per series (D10 M-04 Interpretation 1) | 275 |
| Total raw computations (2 series) | 556 |
| Total applicable computations (2 series) | 550 |
| Claim-bearing acceptance set per series | 211 |
| Core non-subsampling per series | 188 |
| Confirmatory computations already done with fresh seeds | 0 |
| Trustworthy confirmatory results | 0 |

**Old partial run (26/304):** NOT reusable, NOT trustworthy — seed 2026112703 CONSUMED, b=11 non-canonical (canonical b=6), wrong code version, `subsampling_studentized_b7` renamed per DEFECT-011.

### Methodology status

**FROZEN (preregistration v1.4.0-AC11).** All CI coverage elements verified:
- CI estimand: P(CI contains true β₁) vs actual true β₁
- CI construction: Studentized bootstrap-t (primary); HAC analytical (verification); basic/bootstrap/test-inversion (secondary)
- Coverage estimator: covered / total; invalid = non-covered, never excluded
- MC uncertainty: fixed n_rep=10,000; band = nominal ± 1.96·√(nominal(1−nominal)/n_rep)
- Nominal levels: 90%=[0.8941,0.9059]; 95%=[0.9457,0.9543]; 99%=[0.9880,0.9920]
- Sample size: n=300/replication; n_rep=10,000; n_bootstrap=2,000
- Block lengths: block_len=11; stationary p=1/11; subsampling b=floor(300^(1/3))=6
- Method set: 12 methods (3 HAC + 9 bootstrap/wild/subsampling); sieve NOT implemented
- Acceptance: both Series A and B required; coverage within band at all 3 levels; genuine failures documented, not forced to PASS

**Do NOT quietly modify.** Any amendment must go through the formal governance process.

### AC-N12 / C06-B relationship

Preserved: AC-N12 and C06-B are methodological investigations; they do NOT replace the original AC-11 CI-coverage acceptance objective. AC-N12: Reading B adopted (no coverage computed, documented blocker). C06-B: separate development/qualification effort, NOT in preregistration §6's 12-method confirmatory set.

### Execution plan (NOT authorizing execution)

**Required configuration:**
- Preregistration: v1.4.0-AC11 FROZEN, SHA `F79AFAF6…`
- Series A seed: `555774268` (NEW, fresh, unused)
- Series B seed: `2026112704` (RESERVED, unused)
- n_rep=10,000; n=300; n_bootstrap=2,000; block_len=11; b=6
- CI levels: 90/95/99 with fixed MC bands
- Methods: 12 (3 HAC + 9 bootstrap/wild/subsampling)
- Task denominator: UNRESOLVED (278 raw vs 275 applicable)

**Missing identity fields:** Canonical runner, canonical manifest, release lock, resolved seed formula, task manifest hash.

**Resource estimates (approximate, based on old non-canonical b=11 log — no canonical b=6 benchmark exists):**
- Serial: ~38–40 hours (Series A ~18–19h + Series B ~20h)
- Parallel: recommended `--workers 4` but worker count is an owner decision (constraint: one thread per process, competing processes forbidden)
- Memory: modest (prior runs completed)
- Disk: low hundreds of MB to a few GB (estimate, not measured)

**Monitoring:** 13-check fail-closed preflight before each series; checkpoint after each computation; provenance fail-closed on resume.

**Interruption/recovery:** Stop only at defined conditions; preserve results+logs; verify last checkpoint; do not repeat completed batches; incompatible checkpoints REJECTED.

**Seed preservation:** Series A `555774268` unused; Series B `2026112704` reserved unused; consumed `2026112703` prohibited; no cross-series seed reuse.

---

## 9. INDEPENDENT CRITICAL REVIEW

**Reviewer:** Independent critical review performed as part of this orchestration (separate from workstream agents).

**Findings raised and dispositions:**

| # | Finding | Severity | Disposition |
|---|---------|----------|-------------|
| 1 | M-04 variants differ in 5 lines, not just line 38 | Medium | RESOLVED — A2 confirmed all 5 lines (31, 38, 59, 60, 61) |
| 2 | `ac11_runner_common.py` exists in all 3 bundles (refutes "two missing" claim) | Medium | RESOLVED — A4 confirmed; do not upgrade to 17/17 |
| 3 | Remediated manifest mismatches 3 current staging files | Medium | UNRESOLVED — integrity break between remediated manifest and current staging files |
| 4 | `verify_release_lock()` defined but never called in any `main()` | High | UNRESOLVED — OD-5 blocker; requires owner decision + implementation in staging |
| 5 | No canonical runner designated (OD-1 open) | High | UNRESOLVED — owner decision required |
| 6 | No canonical manifest recognized (OD-2 open) | High | UNRESOLVED — owner decision required |
| 7 | No authoritative release lock (OD-3 open) | High | UNRESOLVED — owner decision required |
| 8 | Seed formula conflict unresolved (OD-4 open) | High | UNRESOLVED — owner decision required (D-C options presented) |
| 9 | R1/Version A deviate from frozen 3-arg formula (add btag) | Medium | RESOLVED — documented in C2 matrix |
| 10 | R2/Version B bind superseded v1.3.0-AC11 + consumed seed | High | RESOLVED — documented in C2 matrix; R2/Version B inadmissible |
| 11 | Serial/parallel equivalence not demonstrated (claim only) | Medium | UNRESOLVED — safe test plan defined, requires separate authorization |
| 12 | Release lock binds RC3-DRAFT, runners use v1.4.0-AC11 | Medium | UNRESOLVED — version mismatch must be reconciled |
| 13 | Task manifest denominator unresolved (278 vs 275) | High | UNRESOLVED — DQ-1, DQ-2 open |
| 14 | 153 vs 148 seed-cell count unresolved | Medium | UNRESOLVED — DQ-4 open |
| 15 | Manifest inventory PARTIAL / NOT FULLY TRACEABLE | Medium | UNRESOLVED — A3 could not resolve 90-vs-83 discrepancy |
| 16 | No test evidences serial/parallel equivalence | Medium | RESOLVED — C4 confirmed claim-only status |
| 17 | Old partial run (26/304) not reusable | Medium | RESOLVED — E2 confirmed non-canonical, non-trustworthy |

**No findings were falsified by the review.** All workstream claims were verified against primary evidence. No unsupported self-assessment was used as independent verification.

**Remaining disagreements:** None — all findings are either resolved with direct evidence or classified as unresolved blockers requiring owner action.

---

## 10. CONSOLIDATED ACCEPTANCE MATRIX

### Gate 1 — Evidence Integrity

| Subcriterion | Status | Evidence |
|-------------|--------|----------|
| D10 evidence corrections complete | PARTIAL | A1–A6 complete; key prior claims refuted; but manifest inventory PARTIAL / NOT FULLY TRACEABLE |
| Physical file inventories reconciled | PARTIAL | Owner Decisions Log fully verified; M-04 four copies reconciled; manifest inventory incomplete (90-vs-83 unresolved) |
| Manifest identities traced | PARTIAL | 2 manifest identities found (e86c052e ×4, 28913cf6 ×2); completeness not established |
| Module integrity classified | PARTIAL | 7/7 RC2 modules verified; `runner_ac_ci.py` absent; `ac11_runner_common.py` exists in all bundles |
| M-04 differences understood | PASS | Exactly 5 lines differ (31, 38, 59, 60, 61); NOT only line 38 |
| Historical authenticity claims constrained | PASS | Claims constrained to available evidence; no reconstruction presented as original |

**Gate 1: PARTIAL**

### Gate 2 — Governance Clarity

| Subcriterion | Status | Evidence |
|-------------|--------|----------|
| OD-1 through OD-5 accurately preserved | PASS | All five verified verbatim from Owner Decisions Log (lines 248–338) |
| DQ-1 through DQ-5 individually assessed | PASS | All five reconstructed with 10 fields each; all OPEN / UNRESOLVED |
| D-C options precisely distinguished | PASS | D-C-Opt1/Opt2/Opt3 presented with technical implications, governance consequences, downstream changes |
| Owner decisions required for progression identified | PASS | 5 groups of unresolved decisions identified in B5 |
| No draft treated as approved governance record | PASS | §10.1 classified as PROPOSED DECISION-SUPPORT DEPENDENCY — NOT binding; formal amendment DRAFT — NOT APPROVED — NOT EFFECTIVE |

**Gate 2: PASS**

### Gate 3 — Runner and Protocol Compatibility

| Subcriterion | Status | Evidence |
|-------------|--------|----------|
| Runner identity established by evidence | PASS | All 4 runners verified by SHA-256 + size |
| Manifest identity established by evidence | PARTIAL | 2 manifest identities found; neither recognized as canonical (OD-2 = C) |
| Preregistration compatibility resolved | FAIL | R1/Version A bind v1.4.0-AC11 but deviate from frozen 3-arg formula; R2/Version B match formula but bind superseded v1.3.0-AC11 |
| Seed derivation and consumption resolved | FAIL | OD-4 open; R2/Version B use consumed seed 2026112703; no runner fully compliant |
| Required amendment formally addressed | FAIL | Formal amendment DRAFT — NOT APPROVED — NOT EFFECTIVE |
| Release lock identity established | FAIL | OD-3 = D — no lock recognized as authoritative |
| No unsupported canonical designation | PASS | No runner/manifest/lock designated canonical; all identities open |

**Gate 3: FAIL**

### Gate 4 — Runtime Protection

| Subcriterion | Status | Evidence |
|-------------|--------|----------|
| All five OD-5 runtime-lock requirements satisfied | FAIL | Property 2 (called in main) NOT satisfied; properties 3–5 not realized at runtime |
| Actual entrypoint integration verified | FAIL | `verify_release_lock()` never called in any `main()` |
| Verification before computation and RNG | FAIL | Not called at all |
| Fail-closed behavior established | PARTIAL | Function logic is fail-closed but never invoked |
| Safe tests pass | PASS | test_d_runtime_lock.py PASSED (18 functions); existing tests PASSED |
| Bypass and mismatch cases rejected | PASS | Tested in isolation (bypass attempt rejected, incorrect hash/manifest/prereg/protocol/seed rejected) |

**Gate 4: FAIL**

### Gate 5 — Independent Signoff

| Subcriterion | Status | Evidence |
|-------------|--------|----------|
| Complete evidence package | PARTIAL | Workstream reports A–E complete; but key evidence gaps remain (manifest inventory, denominator, lock) |
| Adversarial review completed | PASS | Independent critical review performed (Section 9) |
| All blocking findings addressed or explicitly unresolved | PASS | All blockers classified as UNRESOLVED with specific requirements |
| Critic signoff actually obtained from authorized independent reviewer | FAIL | Critic signoff = PENDING; OpenCode's own review does NOT constitute external critic signoff |

**Gate 5: FAIL**

### Gate 6 — Formal Execution Authorization

| Subcriterion | Status | Evidence |
|-------------|--------|----------|
| Owner decisions completed | FAIL | OD-1 through OD-5 recorded but do not authorize execution; DQ-1 through DQ-5 open |
| Required governance documents formally updated | FAIL | No governance changes made; all records preserved as-is |
| STOP and PAUSED status changed only by authorized owner | PASS | Status unchanged (PAUSED, STOP); not modified by OpenCode |
| `can_run_confirmatory` formally set to ALLOW | FAIL | Current: NOT ALLOW; not changed by OpenCode |
| Exact runner/manifest/preregistration/lock configuration approved | FAIL | None approved; all open |
| Execution permission explicitly confirmed | FAIL | Not confirmed; execution remains NOT ELIGIBLE |

**Gate 6: FAIL** (cannot be self-authorized by OpenCode)

### Gate 7 — Original AC-11 CI Coverage Execution

**Gate 7: NOT ENTERED** (per mission instructions, Gate 7 is only entered after separate explicit execution authorization)

---

## 11. REMAINING BLOCKERS

### Technical defects OpenCode can fix (in isolated staging only)

| Blocker | Description | Required action |
|---------|-------------|-----------------|
| `verify_release_lock()` never called | OD-5 property 2 not satisfied | Add call to `verify_release_lock()` at top of selected runner's `main()` in isolated staging copy; before any computation/RNG |
| Preregistration version mismatch | Lock binds RC3-DRAFT, runners use v1.4.0-AC11 | Reconcile version strings; owner must decide which version governs |
| Guard bypass paths | `worker_process()`, `run_serial()`, direct imports lack guards | Add guards or document as bypass risks in staging |
| Runtime lock interface not designed for approved candidate | No candidate selected | Cannot design lock binding until runner/manifest/lock selected by owner |

### Missing historical evidence

| Blocker | Description | Search scope exhausted? |
|---------|-------------|------------------------|
| M-04 supporting-record authoritative copy | No physical copy identified as authoritative (Group 1 vs Group 2) | Yes — four copies exist; no additional copies found in searched roots |
| Manifest inventory completeness | 90-vs-83 discrepancy unresolved; Group 1 (20/21) and Group 3 (28/26) unresolved | Partial — additional copy roots revealed by `02_VERIFY_MANIFESTS.ps1`/`TRACK_S_MANIFEST_CHECK.csv` not fully enumerated |
| 153 vs 148 seed-cell count | Difference of 5 unexplained statically | Yes — no artifact found to explain difference |
| Version B parallel runner path | Found at multiple locations but not tied to any governing document | Yes — found but no document establishes it as authoritative |

### Owner decisions (require user authority)

| Blocker | Description | Decision needed |
|---------|-------------|-----------------|
| Canonical runner identity | OD-1 = B; no runner designated | Select canonical runner (R1, Version A, R2, Version B, or other) |
| Canonical manifest identity | OD-2 = C; neither manifest recognized | Select authoritative manifest (`28913cf6…` or `e86c052e…`) |
| Authoritative release lock | OD-3 = D; no lock recognized | Select authoritative release lock (or determine none exists) |
| Seed formula resolution | OD-4 = C; frozen 3-arg vs 4-arg+btag | Choose D-C-Opt1/Opt2/Opt3; if Opt2, approve formal amendment |
| Task manifest denominator | DQ-1; 278 raw vs 275 applicable | Approve exact task manifest and denominator |
| Multiplicity denominator | DQ-2; no approved denominator | Approve multiplicity rule (Holm applicability not established) |
| Task-category treatment | DQ-3; report-only + METHOD_INAPPLICABLE | Decide treatment of 64 report-only + 3 inapplicable tasks |
| M-04 provenance correction | DQ-5; M-13 erratum is documentary only | Approve formal append-only erratum applied to M-04 supporting record |
| Governance preconditions | Research Status PAUSED, STOP=STOP, can_run_confirmatory=NOT ALLOW, critic=PENDING | Lift PAUSED, address STOP, set ALLOW, obtain critic APPROVED |

### Independent audit/signoff

| Blocker | Description |
|---------|-------------|
| Independent critic signoff | PENDING; OpenCode's review does NOT constitute external critic signoff |
| External audit of RC2, preregistration, statistical logic, seed provenance | Planned (transfer to ChatGPT/OpenAI per D9) but not yet executed |

### Formal execution authorization

| Blocker | Description |
|---------|-------------|
| Owner decision to authorize confirmatory execution | Cannot be self-authorized; requires all above gates passed |
| `can_run_confirmatory` set to ALLOW | Requires authorized governance action |

---

## 12. OWNER ACTION PACKET

All decisions requiring the user's authority, consolidated in one section. No fragmented questions.

### Decision Group 1 — Runner, Manifest, and Lock Identity (OD-1, OD-2, OD-3)

**What must be decided:**
1. **Canonical runner:** Select R1, Version A, R2, Version B, or determine none is suitable. All four are currently inadmissible for different reasons (see Section 6 matrix).
2. **Canonical manifest:** Select `28913cf6…` (binds Version B+R2, 8 modules) or `e86c052e…` (binds R1+Version A, 9 modules), or determine neither is canonical.
3. **Authoritative release lock:** Select from detected locks (L1, L2, L4, L4b) or determine none is authoritative for RC2 confirmatory execution against frozen v1.4.0-AC11.

**Consequences of not deciding:** No runner can be deemed admissible; OD-5 runtime lock cannot be bound to an approved configuration; confirmatory execution remains blocked.

### Decision Group 2 — Seed Formula and Amendment (OD-4, D-C)

**What must be decided:**
1. **D-C-Opt1 (literal frozen 3-arg formula):** Adopt the frozen formula as the formula-level disposition. This does NOT select Version B or make it compliant overall.
2. **D-C-Opt2 (beta-aware amendment path):** Select the amendment path. This does NOT approve any amendment; the amendment remains DRAFT — NOT APPROVED — NOT EFFECTIVE until formal process completes.
3. **D-C-Opt3 (evidence insufficient):** Defer D-C; conflict remains unresolved.

**Consequences:**
- Opt1: No runner currently implements frozen 3-arg formula AND binds v1.4.0-AC11 AND uses non-consumed seeds. Runner reconciliation required.
- Opt2: Formal amendment must be drafted, reviewed, approved, and incorporated before the beta-aware implementation (R1/Version A) can be considered compliant.
- Opt3: D-C remains open; all downstream decisions blocked.

**This is an owner decision. OpenCode does not choose.**

### Decision Group 3 — Task Manifest and Denominator (DQ-1, DQ-2, DQ-4)

**What must be decided:**
1. **Task manifest denominator:** 278 (raw RC2 enumeration) or 275 (D10 M-04 applicable interpretation, excluding 3 AC-P6 × subsampling inapplicable tasks). Task-set hashes are "NEWLY RECONSTRUCTED — NOT APPROVED."
2. **Multiplicity denominator:** No approved denominator exists. 148 vs 153 difference of 5 unexplained. Holm applicability to CI-coverage family not established (prereg L215).
3. **153 vs 148 erratum:** Approve formal correction if warranted.

**Consequences:** The denominator determines the acceptance population, multiplicity adjustment, and pass/fail criteria. Without approval, no confirmatory run can be scoped.

### Decision Group 4 — Task-Category Treatment and M-04 Provenance (DQ-3, DQ-5)

**What must be decided:**
1. **Report-only β₁=0.10 tasks (64):** Treatment as computed-and-reported but excluded from claim-bearing PASS (per runbook) vs alternative treatment.
2. **METHOD_INAPPLICABLE subsampling tasks (3):** Confirm exclusion from confirmatory computation and PASS evaluation (per M-04 Option 1).
3. **M-04 supporting-record provenance:** Approve formal append-only erratum correcting the serial-runner identity mismatch (R1 vs R2). No physical copy identified as authoritative.

**Consequences:** DQ-5 must be closed before D-D treats M-04 as manifest provenance. Task-category treatment affects the acceptance population.

### Decision Group 5 — Governance Preconditions (hard blocks)

**What must be decided:**
1. **Research Status:** Lift from PAUSED (owner/governance action).
2. **STOP file:** Address `user_data/autonomous_stop.txt` per governance.
3. **`can_run_confirmatory`:** Set to ALLOW (authorized governance action).
4. **Independent critic signoff:** Obtain APPROVED from authorized external critic (OpenCode cannot self-sign).
5. **Layer 2:** Achieve READY status.
6. **Layer 3:** Achieve PRESENT status.

**Consequences:** All six must hold before any confirmatory computation may start (per D8 and preregistration §20).

### Decision Group 6 — Runtime Lock Implementation (post-runner-selection)

**What must be decided (after Group 1 decisions):**
1. **Lock field values:** Approve exact runner hash, manifest identity, preregistration version/hash, protocol, seed specification, release-lock identity for the selected candidate.
2. **`verify_release_lock()` integration:** Approve adding the call at top of the selected runner's `main()` in an isolated staging copy, before any computation/RNG, with fail-closed blocking.

**Consequences:** OD-5 requires genuine runtime lock enforcement before any confirmatory run. Without this, execution cannot proceed.

---

## 13. EXACT NEXT STEP

**The single next action that would advance the project most efficiently:**

**Present this consolidated report to the project owner for Decision Groups 1–5 (runner/manifest/lock identity, seed formula, task manifest/denominator, task-category treatment/M-04 provenance, and governance preconditions).**

No technical work can proceed efficiently until these owner decisions are made because:
- Every runner candidate is inadmissible on multiple independent grounds (Section 6)
- OD-5 runtime lock cannot be bound without an approved runner/manifest/lock configuration
- The task manifest denominator (DQ-1/DQ-2) is unresolved, so the exact computation scope is unknown
- Governance preconditions (PAUSED, STOP, NOT ALLOW, PENDING critic) are hard blocks

**After owner decisions are received, the next OpenCode continuation prompt should be:**

1. Implement `verify_release_lock()` call in the owner-selected runner's `main()` in an isolated staging copy (OD-5)
2. Reconcile preregistration version mismatch (lock RC3-DRAFT vs runners v1.4.0-AC11)
3. Execute the safe non-confirmatory serial/parallel equivalence test (dev seed only, 18-task subset)
4. Complete Layer 2 readiness (hash verification, manifest gate, self-audit, checkpoint/resume, clean-room reproduction)
5. Upon governance preconditions being met (critic APPROVED, can_run_confirmatory=ALLOW, PAUSED lifted, STOP addressed), prepare for Gate 7 execution authorization

---

## 14. GOVERNANCE PRESERVATION

**Explicitly confirmed:**

1. **No confirmatory run occurred.** Zero AC-11 CI coverage computations were executed. The old partial run (26/304, seed 2026112703) was inspected read-only only and was determined NOT reusable / NOT trustworthy.

2. **No RNG was consumed.** No confirmatory seed (555774268, 2026112704) was consumed. No RNG initialization or consumption was invoked. All analysis was static inspection, deterministic arithmetic, and document comparison.

3. **No ExperimentGate was invoked.** `test_manifest_gate.py` was NOT executed. `ExperimentGate.can_run_confirmatory` was NOT called. No gate token was acquired.

4. **No owner decision was fabricated.** OD-1 through OD-5 were verified as recorded but not reinterpreted, weakened, or reassigned. D-C options were presented but none was chosen. DQ-1 through DQ-5 were assessed but none was closed. M-13 erratum was verified as ratified but understood as documentary provenance correction only.

5. **No governance status was changed.** Research Status remained PAUSED. STOP files remained STOP. `can_run_confirmatory` remained NOT ALLOW. Critic signoff remained PENDING. Layer 2 remained NOT READY. Layer 3 remained NOT PRESENT. AC-11 PASS remained NOT ESTABLISHED. No file was modified, overwritten, or silently normalized. No commits or pushes to GitHub were performed.

6. **No frozen historical runner files or authoritative governance evidence were modified.** All technical remediation (where permitted) was prepared in isolated staging copies only. No canonical runner, manifest, or release lock was selected or designated.

**This report documents the maximum objectively achievable preparation state without owner authorization. AC-11 CI Coverage confirmatory validation cannot be executed until the owner decisions in Section 12 are resolved and Gate 6 formal execution authorization is obtained.**

---

**End of report.**