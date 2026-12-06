# AC-11 Targeted Local Forensic Verification — Report for Owner Decision D10

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Report date:** Fri Dec 04 2026  
**Auditor role:** Independent forensic auditor (read-only)  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state at time of audit:** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; AC-11 PASS `NOT ESTABLISHED`.  
**Method:** Static inspection, deterministic parsing, hashing, and task-manifest reconstruction only. No code executed, no Gate invoked, no simulations/RNG/confirmatory workloads, no modifications to any artifact.

---

## 1. Executive conclusion

### What is locally verified (direct observations + deterministic derivations)

| # | Fact | Evidence |
|---|------|----------|
| V1 | All eight RC2 source files located in local copies; canonical generation identified | `TRACK_S_SOURCE_IDENTITY.md` (01_FILE_INVENTORY.md); 5 candidate roots checked |
| V2 | R1 (`...02_RC2_CANONICAL_BASELINE\extracted_baseline\code\`) is the canonical RC2 baseline, **byte-identical** to pinned commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` for all 8 files | TRACK S §1.1–1.8; Git SHA-1 object addressing / tree API |
| V3 | R3/R4 (`...rc2_canonical_code\`) are CRLF re-encodes of R1: same content, different raw SHA-256, **identical after CRLF→LF normalization**; not byte-identical | TRACK S table (e.g. ac11_runner_common.py raw `DF4CA44C…` LF vs `87995326…` CRLF, norm = `DF4CA44C…`) |
| V4 | R2 (`...NONCANONICAL_HISTORICAL\code\`) diverges in content for 4 of 8 files; filenames alone are unreliable evidence of identity | TRACK S raw-hash comparison |
| V5 | Full source-map task set reconstructed deterministically from `DGP_SIZE_VALID_CI` in `run_ac11_confirmatory.py` lines 237–550: **278 tasks** (beta1=0.0 → 83; 0.10 → 65; 0.20 → 65; 0.40 → 65) | TRACK_T_TASK_INVENTORY.csv + TRACK_T_TASK_INVENTORY.md §2–3 |
| V6 | Excluding all beta1=0.10 tasks: **213 tasks**; excluding subsampling tasks too: **188 tasks** | TRACK_T_TASK_INVENTORY.md §3 |
| V7 | 188-set family composition: wild_dependent_blockwild=138, HAC=44, ordinary_bootstrap=6 (subsampling=0 by definition) | TRACK_T_TASK_INVENTORY.md §3 (per-DGP table lines 167–190) |
| V8 | SHA-256 digests computed for all three sets with a reproducible canonical serialization | TRACK_T_SHA256_DIGESTS.txt |
| V9 | Frozen v1.4.0-AC11 preregistration identity verified: all 5 local copies identical after LF normalization; LF hash = `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | TRACK_P_PREREG_MANIFESTS.md §1 |
| V10 | Handoff claim verified in full: canonical LF hash prefix `F79AFAF`, suffix `5EA2E`; CRLF package-form raw hash = `0914CD53B682AC253317A4A3B6F9A59F3354AE8DB7AE6658A58BD23F08AA4E29` | TRACK_P §1.1–1.2 |
| V11 | Preregistration contains **no** "213" or "278" — zero occurrences; it defines 42 DGP×effect cells × 12 methods, NO explicit approved task manifest | TRACK_P §2 (byte-level scan, 0 hits) |
| V12 | All 3 Release Locks are `v1.4.1-rc3` / `v1.4.1-RC3-DRAFT`, task_count=278, bound to RC3-draft preregistration — **NOT** canonical v1.4.0 locks | TRACK_P §3 (RL1/RL2/RL3 table) |
| V13 | Candidate Task Manifest: 213 task_keys, status `CANDIDATE - NOT APPROVED, NOT CANONICAL`, task_hash=`a94edd78…` (serialization undetermined), binds prereg hash `F79AFAF…5EA2E` | TRACK_P §4 |
| V14 | Owner Decisions Log (authoritative LF copy) contains exactly D1–D9; **no D10, no OD-A…OD-F, no D-prime** | TRACK_G_DECISIONS.md §1–4 |
| V15 | D1–D9 resolve I3 (subsampling exec/report/blocker, via D4+D5), I6 (manifest+hash), I7 (source compat); **I1, I2, I4, I5 unresolved** | TRACK_G matrix §2 |
| V16 | `153` = compute cells per series (D6 line 117); `148` is **not reproducible locally** — not found as a standalone count anywhere searched | TRACK_G §3 |

### What remains unresolved

| # | Unresolved item | Layer | Why it matters for D10 |
|---|-----------------|-------|------------------------|
| U1 | No owner-approved task manifest (278 or 213 or 188) exists anywhere in local evidence | Layer 1 | D10 cannot close without approving one exact manifest + serialization/order/hash |
| U2 | RC2 runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (V1_3_0), not the frozen v1.4.0 preregistration | Layer 2 | Runner is not genuinely compatible with frozen v1.4.0 until source is changed |
| U3 | The RC2 V1_3_0 preregistration file is **absent locally** — its hash/content cannot be verified | Layer 2 | Cannot confirm what V1_3_0 contains or whether runner hashing matches it |
| U4 | RC2 task builders iterate the full `DGP_SIZE_VALID_CI` map with **no beta1=0.10 exclusion** and **no subsampling exclusion** | Layer 2 | Runner would compute all 278 tasks including report-only and subsampling, contradicting any approved 213/188 set |
| U5 | `148` figure not reproducible locally; `153` (D6) vs `148` discrepancy not reconciled | Layer 1 | Denominator ambiguity (cells vs. unique DGP×method pairs) |
| U6 | AC-P6 × subsampling applicability is an unresolved specification issue (prereg §3.7 excludes subsampling for AC-N8 heavy-tail DGP, but AC-P6 delegates to the same heavy-tail generator yet includes subsampling at all 3 beta levels) | Layer 1/2 | 3 task identities (AC-P6 subsampling at 0.10/0.20/0.40) have unclear acceptance status |
| U7 | Governance remains PAUSED/STOP/NOT ALLOW — no confirmatory execution authorized | Layer 3 | No run may start regardless of D10 outcome |

### Bottom-line answer to the mandated question

**The project owner CAN make an informed D10 decision on Layer 1 (task approval) now** — all three candidate task sets (278/213/188) are verified, reproducible, and hashed; the preregistration identity, release locks, candidate manifest, and D1–D9 coverage are established. The evidence supports choosing among 278 / 213 / 188 and specifying serialization/order/hash.

**However, the owner cannot yet make a *fully informed* D10 decision across all three decision layers**, because:

1. **Layer 2 (implementation readiness):** The RC2 runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (V1_3_0), not the frozen v1.4.0 preregistration; the V1_3_0 preregistration file is absent locally so its hash/content cannot be verified; and the runner task builders apply no filters for beta1=0.10 or subsampling. Specific source-code changes are required before the runner genuinely implements any approved task set under v1.4.0. (Matrix row 8.)
2. **Layer 3 (Gate authorization):** STOP is PRESENT, PAUSED is active, `can_run_confirmatory` is NOT ALLOW. No confirmatory execution is authorized regardless of D10. (Matrix row 9 / Section 9.)

**No run should be started while governance remains STOP/PAUSED/NOT ALLOW.**

---

## 2. Local source identity table — all eight RC2 files

Five candidate roots were checked. R1 is the canonical baseline. Raw SHA-256 computed with `Get-FileHash -Algorithm SHA256`; EOL convention determined by byte-wise counting of `0x0D0A` (CRLF) vs bare `0x0A` (LF); Norm SHA-256 = SHA-256 after CRLF→LF byte normalization. CRLF/LF variants are **not** called byte-identical.

| File | Root | Full path | Bytes | LastWriteTime | Raw SHA-256 | CRLF | Bare LF | Norm SHA-256 | Convention | Generation |
|------|------|-----------|-------|---------------|-------------|------|---------|--------------|------------|------------|
| ac11_runner_common.py | R1 | `...\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\ac11_runner_common.py` | 26,901 | 2026-11-29 17:26:42 | `DF4CA44CD03B13CDF6060959B3F0616971725BA29FA855F1E1EDBB9716197DA2` | 0 | 635 | `DF4CA44C…` | LF-only | Canonical RC2 baseline (byte-identical to pinned commit fb1ff3a4) |
| dev_tasks.py | R1 | `...\dev_tasks.py` | 4,386 | 2026-11-29 18:35:44 | `0088CE796F4B4F25E054A6F2A92EE63CFA922B7AAA3405ABDE47EE3DD2E56A47` | 0 | 79 | `0088CE79…` | LF-only | Canonical RC2 baseline (byte-identical to pinned commit) |
| dgp_ac.py | R1 | `...\dgp_ac.py` | 16,036 | 2026-11-29 18:32:00 | `DD2AA58C279E5A5FB6C7F8C85F8513361A8F642C3D3B473340B47698D0644E82` | 0 | 399 | `DD2AA58C…` | LF-only | Canonical RC2 baseline |
| run_ac11_confirmatory.py | R1 | `...\run_ac11_confirmatory.py` | 53,474 | 2026-11-29 18:42:24 | `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` | 0 | 1,214 | `F9601335…` | LF-only | Canonical RC2 baseline |
| run_ac11_confirmatory_parallel.py | R1 | `...\run_ac11_confirmatory_parallel.py` | 100,918 | 2026-11-29 18:55:14 | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | 0 | 2,207 | `88E1D4F4…` | LF-only | Canonical RC2 baseline |
| run_main_wrapper.py | R1 | `...\run_main_wrapper.py` | 307 | 2026-11-27 16:08:54 | `52D234BE034C2B639C5CDF941F3E6058B0A6C2C5DC17AEB04E6B8D22872C8345` | 0 | 6 | `52D234BE…` | LF-only | Canonical RC2 baseline |
| stats_ac.py | R1 | `...\stats_ac.py` | 69,666 | (see TRACK_S) | `F0491342…` | 0 | — | `F0491342…` | LF-only | Canonical RC2 baseline |
| stats_ac_ci.py | R1 | `...\stats_ac_ci.py` | 56,108 | (see TRACK_S) | `C2840C37…` | 0 | — | `C2840C37…` | LF-only | Canonical RC2 baseline |

**R3/R4** (`...D_code_technical\rc2_canonical_code\`): CRLF-only re-encodes of R1 — different raw SHA-256, **identical after CRLF→LF normalization** (e.g. ac11_runner_common.py raw `87995326…` CRLF → norm `DF4CA44C…` = R1). Not byte-identical to R1; semantically identical content.

**R2** (`...NONCANONICAL_HISTORICAL\code\`): diverges in content for 4 of 8 files (runner_common, serial runner, parallel runner, stats_ac_ci — materially larger); byte-identical for the other 4. Filenames alone are unreliable evidence of identity.

**R5** (audit_handoff top level): no source files at top level; nested evidence copies exist under `EVIDENCE_FILES\` (e.g. `run_ac11_confirmatory.canonical_candidate.py` = 65,320 bytes, raw SHA-256 `DDB5E58C…` — different content from all roots; `run_ac11_confirmatory.T1.py` = byte-identical to R1 serial runner).

**Source identity conclusion:** R1 is the authoritative canonical RC2 baseline, verified byte-identical to pinned commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` via Git SHA-1 object addressing (tree API HTTP 200; blob-content API 403 rate-limited). R3/R4 are EOL variants of R1. R2 is a divergent historical generation. Local source matches pinned RC2 for R1; R2/R3/R4 show discrepancies that must be reported explicitly.

### Preregistration reference in runner code (Layer 2 gap)

- Serial runner `run_ac11_confirmatory.py` line 1154 and parallel runner `run_ac11_confirmatory_parallel.py` line 1902: `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` — **V1_3_0, not V1_4_0**.
- Hashed as raw SHA-256 of file bytes via `source_content_hash_preregistration()` → `_file_content_hash` (parallel lines 318–331, 198); fail-closed `FileNotFoundError` → resume REJECT.
- The file `AC11_PREREGISTRATION_V1_3_0_AC11.md` is **absent from all 5 roots**; its hash/content cannot be verified locally.
- The CI manifest instead carries `AC11_PREREGISTRATION_V1_4_0_AC11.md` (verified present, hash-matched) — **version mismatch V1_3_0 vs V1_4_0**.

### Task-list construction logic in serial and parallel runners

Both builders iterate the **full `DGP_SIZE_VALID_CI` map** (`size_valid_map.items()`), skip only **AC-P9**, filter by method membership — **no beta1=0.10 exclusion**, **no subsampling exclusion**. AC-N12 and AC-P10 have no map entries ("coverage is NOT computed"). Serial and parallel builders produce **semantically identical confirmatory inventories**: same `expected_keys = set(compute_list)`, same `task_manifest_hash = sha256(json.dumps(sorted([task_key_str(k) for k in expected_keys])))`.

---

## 3. Exact task inventory — 278 / 213 / 188

### Authoritative map location

`DGP_SIZE_VALID_CI` dictionary literal is defined in:
- **Primary:** `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\run_ac11_confirmatory.py`, lines **237–550**, keyed by `(dgp_id, kind, beta1_true)` tuples mapping to lists of size-valid CI method names.
- Note: `dev_tasks.py` contains only `DEV_TASKS` (18 development-staging entries) and `DEV_EXPECTED_MANIFEST` — **not** `DGP_SIZE_VALID_CI`. `ac11_runner_common.py` only contains `build_full_compute_list()` which consumes the map as a parameter (lines 118–132); it does not define it.
- Source SHA-256: `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC`.

### Parsing method

Deterministic AST parsing via `ast.parse()` + `ast.literal_eval()` on the `DGP_SIZE_VALID_CI` assignment node. Source was **not executed**. Line numbers extracted by regex matching key-tuple lines. Task identity fields (per `ac11_runner_common.py` line 49): `TASK_IDENTITY_FIELDS = ("dgp_id", "kind", "beta1_true", "method_name")`. Canonical identity string: `f"{dgp_id}|{kind}|beta1={beta1_true}|{method_name}"` (per `task_key_str`, lines 69–72).

### Subsampling methods (exact source constant)

From `run_ac11_confirmatory.py` CONFIG line 139: `"subsampling_studentized"` is the sole subsampling method in `ci_methods`. Classification uses exact set membership `{"subsampling_studentized"}`, **not** name guessing.

### Method family classification (per preregistration §3.7)

| Family | Methods |
|--------|---------|
| wild_dependent_blockwild | wild_bootstrap_studentized_rademacher, wild_bootstrap_studentized_mammen, dependent_wild_bootstrap_studentized_rademacher, dependent_wild_bootstrap_studentized_mammen, block_wild_bootstrap_studentized_rademacher, block_wild_bootstrap_studentized_mammen |
| ordinary_bootstrap | block_bootstrap_studentized, stationary_bootstrap_studentized |
| HAC | hac_fixed_lag, hac_andrews, hac_prewhiten |
| subsampling | subsampling_studentized |

### Full set (278 tasks)

Machine-readable CSV: `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\TRACK_T_TASK_INVENTORY.csv` (278 rows + header). Columns: `task_id,dgp,beta1,method,method_family,is_beta010,is_subsampling,in_213,in_188,source_file,source_line`. Sample size `n = 300` (CONFIG line 118) — global constant, not encoded per-task.

| beta1 | Count |
|-------|-------|
| 0.0   | 83 |
| 0.1   | 65 |
| 0.2   | 65 |
| 0.4   | 65 |
| **Total** | **278** |

### Derived sets

**Set (i) — Full source map: 278 tasks** (matches expected — VERIFIED)
- Per-beta: 0.0 → 83, 0.10 → 65, 0.20 → 65, 0.40 → 65

**Set (ii) — Full map minus ALL beta1=0.10 tasks: 213 tasks** (matches expected — VERIFIED)
- Composition: beta1=0.0 (83) + beta1=0.2 (65) + beta1=0.4 (65) = 213
- Per-family: wild_dependent_blockwild=138, HAC=44, ordinary_bootstrap=6, subsampling=25

**Set (iii) — Set (ii) minus subsampling tasks: 188 tasks** (matches expected — VERIFIED)
- 213 − 25 (subsampling tasks in set ii) = 188

| Family | Count | Methods included |
|--------|-------|------------------|
| wild_dependent_blockwild | 138 | wild/rademacher, wild/mammen, dep-wild/rademacher, dep-wild/mammen, block-wild/rademacher, block-wild/mammen |
| HAC | 44 | hac_fixed_lag, hac_andrews, hac_prewhiten |
| ordinary_bootstrap | 6 | block_bootstrap_studentized, stationary_bootstrap_studentized |
| subsampling | 0 | (excluded by definition of set iii) |
| **Total** | **188** | |

### Reproducible SHA-256 digests

**Canonical serialization rule** (reproducible by another auditor):
1. Extract task identity strings: `f"{dgp_id}|{kind}|beta1={beta1_true}|{method_name}"` for each task.
2. Sort with Python `sorted()` (Unicode code-point order).
3. Join with `'\n'`, append a final `'\n'`.
4. Encode UTF-8 with no BOM.
5. Compute SHA-256; report uppercase hex.

| Set | Count | SHA-256 (uppercase hex) |
|-----|-------|-------------------------|
| Full source map | 278 | `181B9090D9E65B9D0DC277AAA87E117178810F0259368CDF0EDDDFBC062D8DA9` |
| Non-report-only (no beta1=0.10) | 213 | `1764400A9A9255165DE370945ECCBB1509A31DC4EC5CC9F3063F67878BD773A8` |
| Core acceptance-evaluable (no beta1=0.10, no subsampling) | 188 | `E9F87CF9FAFA3D6D25FBBA48510485D19C8A2F432BD32C3878DC6525BD237F94` |
| CSV file bytes (`TRACK_T_TASK_INVENTORY.csv`) | 278 rows + header | `5E566945C2BFECD64FEBFD51BBF1442AB7426C724B77F9DE7E040AF4917B7E80` |

Reproduction script: `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\parse_dgp_map.py` (deterministic AST parsing; does not execute source).

### AC-P6 × subsampling entries (3 tasks)

| # | Task identity | Source line | beta1 | Report-only? | Claim-bearing? |
|---|---------------|-------------|-------|--------------|----------------|
| 1 | `AC-P6|positive|beta1=0.1|subsampling_studentized` | `run_ac11_confirmatory.py` line 469 | 0.10 | YES | NO |
| 2 | `AC-P6|positive|beta1=0.2|subsampling_studentized` | `run_ac11_confirmatory.py` line 478 | 0.20 | NO | YES |
| 3 | `AC-P6|positive|beta1=0.4|subsampling_studentized` | `run_ac11_confirmatory.py` line 487 | 0.40 | NO | YES |

### DGP definitions relevant to AC-P6

From `dgp_ac.py` and preregistration: AC-P6 delegates to `dgp_AC_N8_heavy_tails` (identical heavy-tail structure to AC-N8). AC-N8 is designated heavy-tails (df=5) in preregistration §3.7 (lines 112–125), where subsampling is excluded for AC-N8 at n=300 ("subsampling simple structures only, NOT AC-N6/N8/N12 at n=300"). AC-P6 inherits this heavy-tail structure yet includes subsampling at all three beta levels (0.10/0.20/0.40). See Section 4 (Applicability analysis) for full analysis.

---

## 4. Applicability analysis — AC-P6 × subsampling

### Exact three task identities

As listed in Section 3: AC-P6 subsampling at beta1=0.10 (line 469), 0.20 (line 478), 0.40 (line 487). All three appear in `DGP_SIZE_VALID_CI` with the same 11 methods including `subsampling_studentized`. Two (0.20, 0.40) are in the 213-task candidate set; one (0.10) is report-only.

### DGP definitions and properties

AC-P6 is a positive-control DGP that delegates to `dgp_AC_N8_heavy_tails` (heavy-tail, df=5). Per preregistration §3.7 (lines 112–125 of `AC11_PREREGISTRATION_V1_4_0_AC11.md`): wild-bootstrap covers heavy tails; subsampling applies to simple structures only and is explicitly **NOT** valid for AC-N6/N8/N12 at n=300 ("no single b achieves coverage within MC CI at all three levels across all DGPs"). AC-P6 shares AC-N8's heavy-tail structure yet the source map includes subsampling for AC-P6 at all three beta levels.

### Preregistration method-applicability statements (exact, with line numbers)

File: `D:\ft_userdata\AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04\EVIDENCE_FILES\ci_coverage\AC11_PREREGISTRATION_V1_4_0_AC11.md` (CRLF package form, normalized hash `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`):

- **§2 (L55):** 42 DGP×effect cells (12 negative AC-N1…N12 β₁=0 + 10 positive AC-P1…P10 × {0.10, 0.20, 0.40}).
- **§2 (L59):** β₁=0.10 **exploratory (report only)**.
- **§2 (L60):** 12 CI methods — HAC (3: hac_fixed_lag, hac_andrews, hac_prewhiten) + bootstrap/wild/bootstrap/subsampling (9 listed); sieve NOT implemented.
- **§2 (L62):** subsampling b = floor(300^(1/3)) = 6; results reported honestly per DGP×level.
- **§3.7 (L112–125):** applicability by DGP structure — wild-bootstrap covers heavy tails; subsampling simple structures only, NOT AC-N6/N8/N12 at n=300.
- **§5.2 (L154–158):** no single b achieves coverage within MC CI at all three levels across all DGPs at n=300 (AC-N6/N8/N12: no b at any level, tested b=4–30); **CANNOT BE MET**, documented blocker, not forced to PASS; honest per-DGP-level reporting.
- **§5.3 (L160–162):** AC-N12/AC-P10 all SIZE_INVALID or METHOD_INAPPLICABLE; no CI coverage computed.
- **§6 (L175):** HAC AND bootstrap AND wild-bootstrap each ≥1 passing method×DGP; subsampling family CANNOT BE MET at n=300.
- **§13 (L262):** task identity = canonical 4-tuple (dgp_id, kind, beta1_true, method_name).
- **§16 (L285–309):** PASS/FAIL/BLOCKED/COMPLETED conditions incl. SHA-256 fixation before confirmatory, honest blocker reporting.
- **§20 (L369–376):** all confirmatory preconditions unmet (can_run_confirmatory NOT DONE, critic PENDING, PAUSED, STOP).

### Interpretation: unresolved specification issue

The evidence supports **unresolved specification issue**, not "invalid entry" or "intentional diagnostic":

- **Against "invalid entry":** AC-P6 subsampling tasks are explicitly present in `DGP_SIZE_VALID_CI` (lines 469/478/487) and match the preregistration's cell structure (AC-P6 × {0.10, 0.20, 0.40} × subsampling is a defined cell). The preregistration does not name AC-P6 specifically for subsampling exclusion; it names AC-N8.
- **Against "intentional diagnostic":** No documentation anywhere in local evidence explains why AC-P6 (heavy-tail, delegates to AC-N8 generator) includes subsampling while AC-N8 is excluded. No comment in source, no preregistration carve-out, no stage report justifies the inclusion.
- **For "unresolved specification issue":** The preregistration's §3.7 rule (subsampling NOT valid for heavy-tail DGPs like AC-N8 at n=300) conflicts with the source map's inclusion of AC-P6 subsampling at all three beta levels. AC-P6 inherits AC-N8's heavy-tail structure (`dgp_AC_N8_heavy_tails`). The discrepancy between preregistration applicability and source-map inclusion is undocumented. This is a specification gap, not a coding error, and the owner must decide whether AC-P6 subsampling is report-only, a documented blocker, or excluded.

This conclusion is **interpretation**, labeled as such, based on exact source and preregistration evidence cited above.

---

## 5. 153 versus 148 reconciliation

### Where 153 appears

**Owner Decisions Log (all four copies), D6 line 117:**
> "New Series A seed: **555774268**, generated via OS cryptographic randomness … with derive_dgp_seed / comp_seed independence verified between Series A and Series B (**153 compute cells each**; cross-series value spaces fully disjoint)."

So **153 = number of compute cells per confirmatory series** (Series A and Series B each), per D6. Corroborated in stage-report provenance:
- `AC11_STAGE18…` (B_protocols_governance), BLK-02 line 346: "v1.3.0 pins, `2026112703` in serial:126/parallel:153"
- `AC11_STAGE20…` (B_protocols_governance), P13 line 89: "Seed inventory … cross-series independence (**153 cells**)"
- `AC11_PART7D_EVIDENCE_CONSISTENCY_REPORT.md`, line 54: "RUNP:153 and RUNS:126"; line 393: origin of the '153 cells' figure

### Where 148 is derived — searched targeted locations

The handoff lead claims "RC2 source map yields 148 unique DGP×method pairs." Searched all targeted locations for standalone count "148":
- Four Owner Decisions Log copies (C1–C4): **148 count = 0**
- `dev_tasks.py` (RC2 source map): **148 count = 0**
- STAGE18/STAGE19/STAGE20 under `B_protocols_governance\`: **148 count = 0**
- Forensic reports dir: STAGE18=0, PART7D=0, STAGE15=2, STAGE16=2, STAGE17=5 — but every "148" match is a substring of a **line number / line-range reference** ("1148", "145-146", "133-148", "148-169"), never a standalone count. **No standalone "148" count anywhere.**

### Deterministic static parse of `dev_tasks.py`

File: `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\dev_tasks.py`. Docstring (lines 1–10): "Development task subset for AC-11 parallel benchmark (staging-only) … These tasks are used ONLY for the development benchmark (seed 2026112701). They are NOT confirmatory tasks and NOT a substitute for the full AC-11 compute list."

Static parse of `DEV_TASKS` list (tuple regex, no code execution, no RNG):
- Total task tuples found: **18**
- Unique full tuples: **18** (all distinct)
- **Unique DGP × method pairs: 18**

**dev_tasks.py yields 18 unique DGP×method pairs, not 148.** Moreover the file itself states it is a development benchmark subset, explicitly NOT the confirmatory compute list.

### What each number counts

| Figure | What it counts (per local text) | Source | Reproducible locally? |
|--------|--------------------------------|--------|----------------------|
| 153 | Compute cells per confirmatory series (Series A and Series B each); "cross-series value spaces fully disjoint" | Owner Decisions Log D6 line 117 | **YES** |
| 148 | Claimed "unique DGP×method pairs" from RC2 source map | Handoff lead only; **not found** as a count in any targeted location | **NO** — absent everywhere searched |
| 18 | Unique DGP×method pairs actually present in `dev_tasks.py` | Deterministic static parse of `dev_tasks.py` | **YES** (=18, but dev subset only, not confirmatory) |

### Reconciliation status: NOT reconciled

D6 establishes 153 (cells/series) but never mentions 148, and no decision entry reconciles the two. The two figures likely count different things at different provenance (cells = DGP×kind×beta×method compute units per series vs. unique DGP×method pairs), possibly across different protocol/seed versions (v1.3.0 consumed seed serial:126/parallel:153 vs. new Series A 555774268). Because 148 is not locally reproducible, no equivalence can be asserted or denied; the discrepancy remains open and must not be papered over. (Consistent with D5: honest reporting, not forcing agreement.)

---

## 6. Frozen preregistration and manifest provenance

### Preregistration identity — all five copies located and hashed

| Copy | Path | Raw SHA-256 | EOL | Size | LF-normalized SHA-256 |
|------|------|-------------|-----|------|----------------------|
| P1 (CRLF package) | `D:\ft_userdata\AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04\EVIDENCE_FILES\ci_coverage\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `0914CD53B682AC253317A4A3B6F9A59F3354AE8DB7AE6658A58BD23F08AA4E29` | 376 CRLF / 0 bare LF | 27,350 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| P2 (CRLF) | `D:\ft_userdata\wt_stage20\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `0914CD53B682AC253317A4A3B6F9A59F3354AE8DB7AE6658A58BD23F08AA4E29` | CRLF | 27,350 | `F79AFAF…5EA2E` |
| P3 (LF) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | 0 CRLF / 376 bare LF | 26,974 | `F79AFAF…5EA2E` |
| P4 (LF) | `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\01_GOVERNANCE_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF…5EA2E` | LF | 26,974 | `F79AFAF…5EA2E` |
| P5 (LF) | `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\preregistration_identity\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF…5EA2E` | LF | 26,974 | `F79AFAF…5EA2E` |

- **Identity after normalization:** ALL FIVE copies identical (one unique normalized hash).
- **Handoff claim VERIFIED in full:** canonical LF hash `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` — prefix `F79AFAF` ✓, suffix `5EA2E` ✓, full 64-hex SHA-256 confirmed.
- **Canonical copy:** The LF-normalized text is canonical; provenance = SHA-256 fixation sidecars and Stage 14/16 reports record `F79AFAF…5EA2E` as the frozen v1.4.0-AC11 hash; `.gitattributes` `text=auto` / `core.autocrlf=true` indicates Git blob convention = LF. The `02_RC2_CANONICAL_BASELINE\preregistration_identity\` copy (P5) is the explicitly named RC2 canonical-baseline carrier.
- **Recommendation (INFERRED):** Bind the future approved manifest by the **LF-normalized (canonical text) SHA-256** `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`, because (i) this is the value recorded in the SHA-256 fixation sidecars and Stage 14/16 as the v1.4.0-AC11 frozen hash; (ii) it matches the project's LF-blob/git-manifest convention; (iii) all five local copies converge to it. Record the CRLF package-form raw hash `0914CD53B682AC253317A4A3B6F9A59F3354AE8DB7AE6658A58BD23F08AA4E29` only as a package-rendering cross-reference. Do NOT bind by raw CRLF bytes (EOL rendering differs across checkouts while the normative text is identical).

### Preregistration content — no 213/278 manifest defined

The strings `213` and `278` occur **zero times** in the preregistration (all 377 lines scanned; `Select-String` hits = 0 for both). The preregistration defines **42 DGP×effect cells** (§2 L55) and **12 CI methods** (§2 L60). It defines **NO task count, no task manifest, and no approved 213- or 278-task list**. The 278/213 counts appear only in:
- Release Locks (`task_count = 278`)
- Candidate Task Manifest (`task_count = 213`)
- Stage 14 errata E (reported, external to the prereg)

### Distinction: tasks that exist vs. must be executed vs. must be reported vs. count toward PASS vs. document a blocker

| Category | Basis | Examples |
|----------|-------|----------|
| Tasks that exist in source | `DGP_SIZE_VALID_CI` map (278 tasks) | All 278 |
| Tasks that must be executed (for PASS) | Prereg §6: HAC AND bootstrap AND wild-bootstrap each ≥1 passing method×DGP | HAC/bootstrap/wild-bootstrap on size-valid DGPs |
| Tasks that must be reported | Prereg §2 L59: β₁=0.10 exploratory (report only); §5.2 honest per-DGP-level reporting | 65 beta1=0.10 tasks |
| Tasks that count toward PASS | Prereg §6 / D5: honest FAIL not forced to PASS; blocker not forced to PASS | Size-valid non-report-only non-subsampling (188 core) |
| Tasks that document a known blocker | Prereg §5.2 L154–158 / §6 L175: subsampling family CANNOT BE MET at n=300; D3 Reading B: AC-N12/AC-P10 SIZE_INVALID | 25 subsampling tasks + AC-N12/AC-P10 |

### Release Lock provenance — all three are v1.4.1-rc3 / v1.4.1-RC3-DRAFT, NOT canonical v1.4.0

| Lock | Path | Raw SHA-256 | code_version | lock_version | protocol_version | task_count | task_manifest_hash | Preregistration binding |
|------|------|-------------|--------------|--------------|------------------|------------|--------------------|------------------------|
| RL1 | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\AC11_RELEASE_LOCK.json` | `B73E32A0B5586E62EEA4A1FDDD0E9053AD30B6E649406ABD42C809A18C5D30C4` | v1.4.1-rc3 | v1.4.1-rc3 | v1.4.1-RC3-DRAFT | 278 | `37ac882e13b560541702f59674bafc776795293e5055cda2ce7f3d4763889033` | `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` sha `01b9982a…` |
| RL2 | `D:\ft_userdata\wt_stage20\01_PREREGISTRATION\AC11_RELEASE_LOCK.json` | `EA3582A81598327C868B57EE51383AF2E5A692A3CD97883A5DEE51836DFD546C` | v1.4.1-rc3 | v1.4.1-rc3 | v1.4.1-RC3-DRAFT | 278 | `37ac882e…` | `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` sha `92ce9ada…` |
| RL3 | `D:\ft_userdata\AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04\EVIDENCE_FILES\ci_coverage\AC11_RELEASE_LOCK.json` | `EA3582A8…` | v1.4.1-rc3 | v1.4.1-rc3 | v1.4.1-RC3-DRAFT | 278 | `37ac882e…` | same as RL2 |

- **Handoff claim VERIFIED:** the 278-task Release Lock is a **v1.4.1-rc3 / v1.4.1-RC3-DRAFT** artifact (all three copies), bound to the RC3-draft preregistration (`AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md`), **NOT** a canonical v1.4.0 lock. It does not bind the frozen v1.4.0-AC11 preregistration hash `F79AFAF…5EA2E` (that hash is recorded only externally in the SHA-256 fixation sidecars). Stage 16 blocker BLK-09: "Release Lock binds to RC3 draft, not v1.4.0-AC11/RC2 … lock must be regenerated after remediation."

### Candidate Task Manifest provenance

| Field | Value |
|-------|-------|
| Path | `D:\ft_userdata\AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04\EVIDENCE_FILES\ci_coverage\AC11_CANDIDATE_TASK_MANIFEST.json` (and identical copy at `...05_REMEDIATION_CANDIDATE\manifests\AC11_CANDIDATE_TASK_MANIFEST.json`) |
| Size / SHA-256 | 51,065 bytes / `2EDE3582715C9D5D74E0A5831BBFAC600A497D6C4F67D26DAC363166013368D8` |
| `status` | `CANDIDATE - NOT APPROVED, NOT CANONICAL` (exact string verified) |
| `task_count` | 213 (actual `tasks` array length = 213, all `task_key` entries unique, 0 duplicates) |
| `task_hash` | `a94edd789e3bc871df4631d04d5948ccafec0dd6ae4433f6e546ac3ecf9f0944` |
| `preregistration_sha256` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (binds frozen v1.4.0-AC11 LF hash) |
| `preregistration_version` | `v1.4.0-AC11` |
| `code_version` | `v1.3.0-AC11-rc2` / `release_candidate_version`: `rc2` |
| `remediation_date` | `2026-12-01` |
| `notes` | `Candidate task manifest — claim-bearing tasks only (beta1=0.10 excluded)` |
| `report_only_effect_sizes` | [0.1] |
| `claim_bearing_effect_sizes` | [0.2, 0.4] |
| `seed_confirm_A` | 555774268; `seed_confirm_B` | 2026112704; `seed_consumed_prohibited` | [2026112703] |
| `n` | 300; `n_rep` | 10,000; `n_bootstrap` | 2,000; `subsample_b` | 6; `block_len` | 11 |

- **`task_hash` serialization/order/hash:** declared value `a94edd78…` recorded in manifest. It was **not reproduced** by any tested serialization (compact/sorted/default/indent-2 JSON of `tasks`; task-key lists joined with newline/empty; raw `tasks` array substring; whole-object sorted compact; whole-file raw = `2EDE3582…`). The declared byte-serialization/order that produces `task_hash` is **UNDETERMINED from local bytes (UNKNOWN)** — report the declared value only; do not treat it as verified binding.
- **Important distinction:** candidate manifest `task_hash` (`a94edd78…`) ≠ Release Lock `task_manifest_hash` (`37ac882e…`, bound to 278 tasks). Different artifacts, different versions, different counts.

---

## 7. D1–D9 decision coverage

### Authoritative Owner Decisions Log

Four candidate paths located; two distinct contents (each duplicated byte-identically), differing only in CRLF vs LF line endings (normalized-identical, raw SHA-256 differs):

| Copy | Path | Size | Line endings | Raw SHA-256 |
|------|------|------|-------------|-------------|
| C1/C4 (CRLF) | `wt_stage20\04_GOVERNANCE\…` and `…\B_protocols_governance\…` | 14,559 | CRLF (205 CRLF pairs) | `29ED178CAFF260DF1DDFE5C6DF023F4E5226E9C10DA063749DE72A2F7575A8AC` |
| C2/C3 (LF) | `research_staging\…_rc3\docs\…` and `tmp_ac11_verify_final_20261202_004626\01_GOVERNANCE_PREREGISTRATION\…` | 14,354 | LF | `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` |

**Authoritative / tracked log** (per STAGE18 §E2 line 55 and STAGE20 §3 P4 line 80): git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf` paired with file SHA-256 `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` — i.e. the LF content. Operative path `01_PREREGISTRATION/AC11_OWNER_DECISIONS_LOG.md`. Locally corresponds to **C3: `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\01_GOVERNANCE_PREREGISTRATION\AC11_OWNER_DECISIONS_LOG.md`** (14,354 bytes, LF). C2 is byte-identical. C1/C4 are CRLF variants (normalized-identical, not byte-identical). No material textual difference between groups.

### D1–D9 summaries with issue-resolution flags

Issue key: I1=normative task denominator · I2=beta1=0.10 report-only/acceptance · I3=subsampling exec/report/blocker · I4=AC-P6 × subsampling · I5=153 vs 148 reconciliation · I6=exact approved manifest & hash · I7=source compat. w/ frozen v1.4.0 preregistration.

| Decision | One-line summary | I1 | I2 | I3 | I4 | I5 | I6 | I7 |
|----------|-----------------|----|----|----|----|----|----|----|
| D1 (canonical code RC2) | Designates RC2 as sole canonical code; RC2 byte-identical to RC1; manifest/ZIP hashes recorded | NO | NO | NO | NO | NO | **YES** | **YES** |
| D2 (preregistration v1.4.0) | Adopts v1.4.0-AC11 as frozen prospective preregistration | NO | NO | NO | NO | NO | NO | **YES** |
| D3 (AC-N12 Reading B) | AC-N12/AC-P10 = documented blocker, no coverage computed | NO | NO | NO | NO | NO | NO | NO |
| D4 (12-method set) | 12-method set authoritative; subsampling_studentized b=6 in; b=7 rejected | NO | NO | **YES*** | NO | NO | NO | NO |
| D5 (documented blockers) | Subsampling family cannot be met at n=300; honest FAIL not forced PASS | NO | NO | **YES*** | NO | NO | NO | NO |
| D6 (seed allocation; 153 cells) | Series A seed 555774268; Series B 2026112704; 153 compute cells each | NO | NO | NO | NO | NO | NO | NO |
| D7 (SHA-256 manifest+prereg) | Records prereg SHA-256 + code manifest hash before computation | NO | NO | NO | NO | NO | **YES** | **YES** |
| D8 (conditional authorization) | Permits execution only after all preconditions satisfied; conditional | NO | NO | NO | NO | NO | NO | NO |
| D9 (critic signoff) | Requires independent critic signoff = APPROVED | NO | NO | NO | NO | NO | NO | NO |

\*D4 resolves I3 for execution scope; D5 resolves I3 for reporting/blocker treatment. Together D4+D5 fully resolve I3.

### Compact matrix: D1–D9 × I1–I7

| Decision | I1 | I2 | I3 | I4 | I5 | I6 | I7 |
|----------|----|----|----|----|----|----|----|
| D1 | NO | NO | NO | NO | NO | YES | YES |
| D2 | NO | NO | NO | NO | NO | NO | YES |
| D3 | NO | NO | NO | NO | NO | NO | NO |
| D4 | NO | NO | YES* | NO | NO | NO | NO |
| D5 | NO | NO | YES* | NO | NO | NO | NO |
| D6 | NO | NO | NO | NO | NO | NO | NO |
| D7 | NO | NO | NO | NO | NO | YES | YES |
| D8 | NO | NO | NO | NO | NO | NO | NO |
| D9 | NO | NO | NO | NO | NO | NO | NO |

### Unresolved by any D1–D9 wording (verified by exact text scan)

- **I1 (normative task denominator):** "denominator" never appears; D6 states a count (153 cells/series) but defines no normative denominator.
- **I2 (beta1=0.10 report-only/acceptance treatment):** "beta1" and "0.10" never appear in the log.
- **I4 (AC-P6 × subsampling applicability):** "AC-P6" never appears in the log.
- **I5 (153 vs 148 reconciliation):** D6 states 153 cells (line 117); "148" never appears; no reconciliation wording exists.

### Decision identifiers beyond D1–D9

**No D10, no OD-A…OD-F, no D-prime exists in the Owner Decisions Log.** Exact keyword counts: D10=0, "OD-"=0, "D3-prime"/"D-prime"/"prime"=0. The log contains exactly D1–D9 (lines 19–183) plus governance summary table (lines 186–201).

Identifiers that exist **only outside the log** (proposals, not adopted decisions):
- **D10–D13:** appear only in `AC11_OWNER_DECISION_REQUEST.md` ("Предложения, не решения" = proposals, not decisions; STAGE20 §3 P17 line 93). STAGE20 line 312 frames "D10-D12 … proposal/decision request … Owner Decisions Log D1–D9?" as an open question.
- **OD-A…OD-F:** appear only in `AC11_STAGE18…` §10 ("Corrected owner decision docket OD-A through OD-F"). STAGE18 line 463: "No owner decision OD-A:OD-F made or recorded; no existing decision amended; no addendum to D7." STAGE20 L6 classifies OD-A…OD-F as auditor recommendations, not authorization.
- **D1'–D9' (D-prime):** appear only in `AC11_OWNER_DECISION_MEMO_D3_PRIME.md` (separate critic-remediation memo for v1.4.1-RC1, designates RC1 as canonical — a different track). Not in the D1–D9 log.

---

## 8. D10 owner decision matrix

**Labeling:** All recommendations below are **recommendations**, not existing owner decisions. No decision is made on behalf of the owner. No run should be started while governance remains STOP/PAUSED/NOT ALLOW.

| # | Unresolved owner decision | Verified facts | Evidence path & precise source location | What remains unresolved | Concrete owner choices | Consequence of each choice | Recommendation (labeled) |
|---|---------------------------|----------------|----------------------------------------|------------------------|------------------------|---------------------------|--------------------------|
| 1 | Whether 278 tasks per series represent the full execution/reporting workload | Source map has 278 tasks (83 β₁=0.0 + 65 β₁=0.10 + 65 β₁=0.20 + 65 β₁=0.40). Prereg defines 42 cells × 12 methods, NO 278-task manifest. | TRACK_T §2–3 (`run_ac11_confirmatory.py` lines 237–550); TRACK_P §2 (zero occurrences of "278" in prereg) | Owner must choose which set (278/213/188) is the normative denominator for execution/reporting/PASS | (a) Approve 278 as full workload (execute + report all, including report-only) <br> (b) Approve 213 as claim-bearing workload (execute + report non-report-only; report-only reported but excluded from PASS) <br> (c) Approve 188 as core acceptance set only | (a) Largest workload; report-only tasks executed and counted (may dilute PASS) <br> (b) Aligns with prereg β₁=0.10 report-only; claim-bearing PASS on 213 <br> (c) Smallest PASS-evaluable set; subsampling and report-only handled separately | Recommend **213 as the claim-bearing denominator** (278 full execution/reporting, 213 claim-bearing PASS, 188 core acceptance-evaluable), because prereg §2 L59 designates β₁=0.10 report-only and §6 requires HAC+bootstrap+wild-bootstrap PASS |
| 2 | Whether 65 β₁=0.10 tasks should be executed and reported, while remaining excluded from claim-bearing PASS evaluation | β₁=0.10 = exploratory/report-only (prereg §2 L59). 65 tasks exist in source map. No D1–D9 entry addresses β₁=0.10 treatment (I2 unresolved). | TRACK_P §2 (§2 L59); TRACK_G matrix (I2=NO for all D1–D9) | Owner must decide execution + reporting + acceptance treatment for the 65 β₁=0.10 tasks | (a) Execute + report all 65, exclude from PASS <br> (b) Report only (no execution), exclude from PASS <br> (c) Execute + report + include in PASS | (a) Full transparency; computational cost for 65 tasks <br> (b) Lower cost; relies on prereg statement without recomputation <br> (c) Contradicts prereg §2 L59 (report-only); would inflate PASS denominator | Recommend **(a)** — execute and report all 65 for transparency, exclude from claim-bearing PASS (consistent with prereg report-only designation) |
| 3 | Whether 25 claim-bearing subsampling tasks should be executed and reported as blockers, or whether existing evidence documents the limitation without recomputation | 25 subsampling tasks exist in set (ii) (all β₁=0.2/0.4, none at β₁=0.10 since subsampling at β₁=0.10 is report-only). Prereg §5.2 L154–158 / §6 L175: subsampling family CANNOT BE MET at n=300, documented blocker, honest reporting. D5: honest FAIL not forced PASS. No D1–D9 entry resolves whether recomputation is required (I3 reporting/blocker resolved by D5, but execution decision open). | TRACK_T §3 (25 subsampling in set ii); TRACK_P §2 (§5.2 L154–158, §6 L175); TRACK_G (D4, D5) | Owner must decide whether to recompute 25 subsampling tasks or document blocker from existing evidence | (a) Execute + report all 25 as blockers (FAIL documented) <br> (b) Document blocker from prereg + existing evidence; no recomputation <br> (c) Execute only claim-bearing subsampling (β₁=0.2/0.4), exclude β₁=0.10 subsampling (report-only) | (a) Highest evidence; recomputes what prereg says cannot be met <br> (b) Lowest cost; relies on documented blocker <br> (c) Middle ground; aligns with report-only β₁=0.10 | Recommend **(c)** — execute and report β₁=0.2/0.4 subsampling as blockers (claim-bearing), treat β₁=0.10 subsampling as report-only; this respects prereg report-only designation while documenting claim-bearing blocker |
| 4 | Whether the 188-task HAC/bootstrap/wild set is the intended core acceptance-evaluable set | 188 = 213 − 25 subsampling. Family composition: wild_dependent_blockwild=138, HAC=44, ordinary_bootstrap=6. Prereg §6: HAC AND bootstrap AND wild-bootstrap each ≥1 passing method×DGP. No D1–D9 entry designates 188 as acceptance set (I1 unresolved). | TRACK_T §3 (188 composition, per-DGP table); TRACK_P §2 (§6 L175); TRACK_G (I1=NO) | Owner must approve 188 (or another set) as the core acceptance-evaluable denominator | (a) Approve 188 as core acceptance set <br> (b) Approve 213 as acceptance set (includes subsampling blockers) <br> (c) Approve 278 as acceptance set | (a) Cleanest PASS-evaluable set; subsampling documented separately <br> (b) Includes blockers in PASS denominator (may prevent PASS) <br> (c) Includes report-only tasks (contradicts prereg) | Recommend **(a)** — 188 as core acceptance-evaluable set, because prereg §6 requires HAC+bootstrap+wild-bootstrap PASS and subsampling is a documented blocker (not PASS-evaluable) |
| 5 | The three AC-P6 × subsampling entries and their applicability | 3 entries: β₁=0.10 (report-only, line 469), β₁=0.20 (line 478), β₁=0.40 (line 487). AC-P6 delegates to `dgp_AC_N8_heavy_tails` (heavy-tail, df=5). Prereg §3.7 excludes subsampling for AC-N8 at n=300 but does not name AC-P6. No documentation explains the inclusion. | TRACK_T §2 (lines 469/478/487); TRACK_P §2 (§3.7 L112–125); `dgp_ac.py` | Owner must decide whether AC-P6 subsampling is invalid entry, intentional diagnostic, or unresolved spec issue | (a) Treat as unresolved specification issue; document; exclude from PASS pending clarification <br> (b) Treat as intentional diagnostic; execute + report as blockers <br> (c) Treat as invalid entries; remove from task map | (a) Conservative; documents gap without deciding <br> (b) Accepts inclusion as designed; treats as claim-bearing blockers <br> (c) Removes 3 tasks from source map; requires source change | Recommend **(a)** — treat as unresolved specification issue, document the discrepancy between prereg §3.7 (subsampling not valid for heavy-tail AC-N8) and source map inclusion of AC-P6 subsampling, exclude from PASS pending owner clarification |
| 6 | The 153 versus 148 discrepancy | 153 = compute cells per series (D6 line 117). 148 not reproducible locally (not found anywhere searched). dev_tasks.py yields 18 unique DGP×method pairs (dev subset only). | TRACK_G §3 (D6 line 117; search results for "148" = 0; dev_tasks.py parse = 18 pairs) | Owner must decide whether to reconcile 153 vs 148, and what each counts | (a) Accept 153 as cells/series; declare 148 unresolved/unverified <br> (b) Treat 148 as documentation error; ignore <br> (c) Require source of 148 before proceeding | (a) Honest; documents open discrepancy <br> (b) Risks papering over a real inconsistency <br> (c) Delays D10 pending artifact recovery | Recommend **(a)** — accept 153 as cells/series per D6; declare 148 not reproducible from local evidence; do not force agreement |
| 7 | Approval of one exact task manifest, including serialization, ordering, and hash | No 213/278 manifest in prereg (zero occurrences). Release Locks (278 tasks) are RC3-draft, not v1.4.0. Candidate Manifest (213 tasks) is CANDIDATE/NOT APPROVED, task_hash serialization undetermined. | TRACK_P §2 (zero "213"/"278"); §3 (RL1/RL2/RL3); §4 (candidate manifest details, task_hash UNKNOWN) | Owner must approve one exact manifest with serialization/order/hash | (a) Approve Candidate Manifest (213) as-is <br> (b) Approve new 213 manifest with defined serialization (sorted identity strings, join '\n', sha256) <br> (c) Approve 278 manifest (full source map) with defined serialization | (a) Fastest but task_hash unverified <br> (b) Reproducible; aligns with prereg v1.4.0 LF hash <br> (c) Includes report-only tasks in PASS denominator | Recommend **(b)** — approve a 213-task manifest with explicitly defined serialization (sorted `f"{dgp_id}|{kind}|beta1={beta1_true}|{method_name}"`, join '\n', sha256), bound to prereg LF hash `F79AFAF…5EA2E`; record candidate `task_hash`=`a94edd78…` as cross-reference only |
| 8 | Required source-code changes to make runner genuinely compatible with frozen v1.4.0 preregistration | Runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (V1_3_0, serial line 1154 / parallel line 1902), not v1.4.0. V1_3_0 file absent locally. Task builders apply no beta1=0.10 or subsampling filters. Serial and parallel builders semantically identical. | TRACK S §5 (prereg reference, task construction); TRACK_T §2 (DGP_SIZE_VALID_CI lines 237–550; no filters) | Owner must approve source changes and verify V1_3_0 preregistration content | (a) Change runner prereg reference to v1.4.0 AC11; add beta1=0.10 filter (report-only) and subsampling filter; verify V1_3_0 hash <br> (b) Keep runner as-is; document mismatch <br> (c) Regenerate release lock for v1.4.0 + approve new manifest | (a) Full compatibility; requires V1_3_0 file recovery for hash verification <br> (b) Continues version mismatch; PASS claims on wrong prereg <br> (c) Aligns lock with prereg; prerequisite for manifest binding | Recommend **(a)** — change prereg reference to frozen v1.4.0-AC11, add report-only/subsampling filters per approved manifest, recover V1_3_0 preregistration for hash verification, regenerate release lock bound to v1.4.0 LF hash |
| 9 | Separation between compute-set approval and Gate/Registry authorization | Layer 1 (task approval): unresolved (no approved manifest). Layer 2 (implementation): runner not v1.4.0-compatible. Layer 3 (Gate): STOP PRESENT, PAUSED, can_run_confirmatory NOT ALLOW; no D10 in log; critic signoff not APPROVED (D9). | TRACK_G §1–4 (governance table lines 186–201; D8/D9); TRACK_P §5 (prereg §20 L369–376 preconditions unmet) | Owner must resolve STOP/PAUSED, can_run_confirmatory, critic signoff before any execution | (a) Resolve Layer 3 first (lift PAUSED, address STOP, set can_run_confirmatory=ALLOW, critic APPROVED), then Layer 1 <br> (b) Approve Layer 1 manifest while Layer 3 remains blocked (no execution yet) <br> (c) Bundle Layer 1 + Layer 3 approval together | (a) Correct sequencing; no execution until authorized <br> (b) Prepares task set but cannot execute <br> (c) Efficient but conflates independent layers | Recommend **(b)** — approve Layer 1 task manifest now (D10 scope), while explicitly noting Layer 3 (Gate/Registry) remains blocked; no execution until Layer 3 resolved by authorized owner |

---

## 9. Governance status and prohibited next actions

### Current governance state (verified, not modified)

| Setting | Value | Source |
|---------|-------|--------|
| Research Status | `PAUSED` | Project governance (STATE file); prereg §20 L369–376 |
| STOP file | `PRESENT` | `user_data/autonomous_stop.txt` contains "STOP" |
| `can_run_confirmatory` | `NOT ALLOW` | Project governance |
| AC-11 PASS | `NOT ESTABLISHED` | No confirmatory computation exists |
| Owner Decisions Log | D1–D9 only; no D10 | TRACK_G §1–4 |

### Prohibited next actions (per governance restrictions)

1. **Do not invoke `ExperimentGate`.** No Gate execution permitted.
2. **Do not launch confirmatory or diagnostic simulation runs.** Series A seed 555774268 (D6 line 117) and Series B seed 2026112704 (reserved, unused) must not be used.
3. **Do not run Monte Carlo, RNG-consuming, coverage, or statistical validation workloads.**
4. **Do not change governance files, STOP files, registries, preregistration documents, manifests, source files, or project configuration.** All findings are read-only.
5. **Do not remove or bypass any existing restrictions.**
6. **Do not commit, push, or modify the repository.**
7. **Do not execute the candidate RC1 ZIP** (`AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1.zip`, hash `E1E56BC936A49985DDBF03027E7C33A263DAF663153DA0CED30D6E27E3492029`, found but hash mismatch — no binary copied into package).
8. **Do not start any run while STOP/PAUSED/NOT ALLOW remains in effect**, regardless of D10 outcome.

---

## 10. Evidence limitations

| # | Limitation | Explanation | Impact on D10 |
|---|-----------|-------------|---------------|
| L1 | RC2 V1_3_0 preregistration file absent locally | Runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` but file not found in any of 5 roots; hash/content unverifiable | Layer 2 gap — cannot confirm runner hashing against V1_3_0 |
| L2 | `148` figure not reproducible | Not found as standalone count anywhere searched; dev_tasks.py yields 18 pairs (dev subset only) | 153 vs 148 cannot be reconciled locally |
| L3 | Candidate manifest `task_hash` serialization undetermined | Declared `a94edd78…` not reproduced by any tested serialization | Cannot verify candidate manifest integrity binding |
| L4 | `dev_tasks.py` is a dev subset, not confirmatory | Explicitly states "NOT confirmatory tasks and NOT a substitute for the full AC-11 compute list" | True confirmatory cell count / unique DGP×method pair count not independently derivable from dev_tasks.py |
| L5 | Network comparison limited | raw.githubusercontent.com HTTP 404 for 3 path guesses; Git blob API 403 rate-limited; one file confirmed by raw text fetch | Full pinned-commit byte comparison partially rate-limited (R1 confirmed via tree API + raw fetch) |
| L6 | All issue-resolution judgments based on explicit D1–D9 wording | Absence of mention recorded as NO, not inferred | Some I1/I2/I4/I5 items may be resolved in documents outside D1–D9 (e.g. AC11_OWNER_DECISION_REQUEST.md proposals) |
| L7 | Read-only forensic only; no code executed | No Gate, no runner, no simulations, no RNG | Cannot validate runtime behavior; all conclusions static |

### Artifacts that could not be verified and why

- `AC11_PREREGISTRATION_V1_3_0_AC11.md` — absent from all local roots; referenced by runner code; hash/content unknown.
- Full confirmatory task inventory source — `dev_tasks.py` is a dev subset (18 pairs); the true confirmatory compute list (which would define the exact cell count) was not located among targeted locations.
- The RC1 ZIP binary — hash mismatch found; no binary copied into package; not executed; expected hash requires original ZIP through authorized channel.
- Live Gate runtime / `sys.modules` — no active runtime existed; cannot verify actual Gate verdict.
- `148` as a standalone count — absent everywhere searched.

---

## Final determination

**Can the project owner now make a fully informed D10 decision based on the available evidence, or is another specific artifact/factual check still required?**

**Answer: Partially — the owner can make an informed D10 decision on Layer 1 (task approval) now, but cannot make a *fully informed* decision across all three layers until one specific gap is closed.**

**Layer 1 (task approval) — READY:** All evidence needed to choose among 278 / 213 / 188 is verified: task sets reconstructed from source, reproducible SHA-256 digests computed, preregistration identity confirmed, release locks and candidate manifest characterized, D1–D9 coverage mapped. The owner can approve one exact manifest with serialization/order/hash (matrix row 7).

**Layer 2 (implementation readiness) — NOT READY:** The RC2 runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (V1_3_0), not the frozen v1.4.0 preregistration; the V1_3_0 preregistration file is absent locally so its hash/content cannot be verified; and the runner task builders apply no beta1=0.10 or subsampling filters. **Specific missing artifact/factual check:** the `AC11_PREREGISTRATION_V1_3_0_AC11.md` file (or its hash/content) must be recovered or the runner source must be changed to reference v1.4.0-AC11 (already verified present, hash `F79AFAF…5EA2E`). Until this is resolved, the runner does not genuinely implement any approved task set under v1.4.0.

**Layer 3 (Gate authorization) — BLOCKED:** STOP PRESENT, PAUSED, `can_run_confirmatory` NOT ALLOW, no D10 in Owner Decisions Log, critic signoff not APPROVED. No execution authorized regardless of D10.

**Therefore:** The owner may proceed with D10 Layer 1 approval now. For a *fully informed* D10 across all layers, the following specific item is still required: **recovery or verification of the `AC11_PREREGISTRATION_V1_3_0_AC11.md` file content/hash (or a documented decision to repoint the runner to the verified v1.4.0-AC11 preregistration)** — this is the one concrete factual gap in Layer 2 that prevents the runner from being declared compatible with the frozen preregistration. No run may start until Layer 3 (STOP/PAUSED/can_run_confirmatory/critic signoff) is resolved by the authorized owner.

---

**End of report.** All file paths, SHA-256 hashes, line numbers, and evidence locations are stated above. Track deliverables: `TRACK_S_SOURCE_IDENTITY.md`, `TRACK_T_TASK_INVENTORY.csv/.md`, `TRACK_T_SHA256_DIGESTS.txt`, `TRACK_P_PREREG_MANIFESTS.md`, `TRACK_G_DECISIONS.md` — all under `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`.
