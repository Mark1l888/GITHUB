# AC-11 Owner Decision D10 — Draft for Owner Review

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Draft date:** Fri Dec 04 2026  
**Status:** `DRAFT — NOT AN OWNER DECISION`  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state at time of drafting:** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; AC-11 PASS `NOT ESTABLISHED`.  
**Method:** Read-only inspection, deterministic parsing, counting, serialization, hashing, and consistency checks. No code executed, no Gate invoked, no simulations/RNG/confirmatory workloads, no modifications to any artifact.

---

## 1. Status and purpose

This document is a **draft only**. It is not an entry in the authoritative Owner Decisions Log. It does not create, amend, or append any D1–D9 decision. It does not create a D10 entry in the log. No owner decision is made or implied by this document.

Purpose: to prepare a rigorous, evidence-linked draft of the outstanding AC-11 Owner Decision D10 so that the project owner can review and make explicit decisions without repeating the previous forensic investigation. The draft distinguishes:

1. Decisions already made in D1–D9.
2. Facts established by the local forensic audit and independent Bash audit.
3. Deterministic consequences of applying the frozen v1.4.0 preregistration.
4. New decisions that still require explicit owner approval.
5. Technical and governance blockers that cannot be resolved by D10 alone.

---

## 2. Executive conclusion

### Bottom line

The project owner **can** make an informed D10 decision on **Layer 1 (task approval)** now — all candidate task sets (278 raw, 275 protocol-applicable, 211 non-report-only applicable, 188 core) are reconstructed from the RC2 `DGP_SIZE_VALID_CI` source map, reproducible, and hashed.

However, the owner **cannot** yet make a *fully informed* D10 decision across all three decision layers:

| Layer | Status | Blocking issue |
|-------|--------|----------------|
| Layer 1 — Protocol and task approval | READY for decision | Owner must approve one exact manifest + serialization/order/hash |
| Layer 2 — Implementation readiness | NOT READY | RC2 runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (V1_3_0), not frozen v1.4.0; V1_3_0 file absent locally; runner applies no beta1=0.10 or subsampling filters; 153 vs 148 seed-provenance discrepancy unresolved; beta-level seed reuse (common random numbers) requires owner decision (Option A vs Option B) |
| Layer 3 — Governance and execution authorization | BLOCKED | STOP PRESENT, PAUSED, `can_run_confirmatory` NOT ALLOW, critic signoff not APPROVED |

**No run may be started while STOP/PAUSED/NOT ALLOW remains in effect, regardless of D10 outcome.**

### Key numbers

| Set | Count | Meaning | Hash (new, unreconstructed serialization) |
|-----|-------|---------|-------------------------------------------|
| 278 raw RC2 source-map entries | 278 | All tasks in `DGP_SIZE_VALID_CI` | `C5F7BD833D0C38ABDFB443399282FEE87F2EE06800F11DA5CFD797C96FAB05E2` |
| 275 protocol-applicable entries | 275 | 278 minus 3 AC-P6 × subsampling | `F3696979FF83D99BFA52392EAF1C7989C832FBB51B4558A7385DBF1B05BDCC2B` |
| 64 report-only entries | 64 | 65 beta1=0.10 minus 1 AC-P6 × subsampling at 0.10 | `BDD425D83941721FD0C40B7A9DE1EB524D4383CAEA4ECCC1C70A8CCAECBAFA0D` |
| 211 non-report-only applicable entries | 211 | 275 minus 64 | `C788633760497FE96E52DB89B55E09604B8FBCA05DFD0492F2BDA368FF3A073E` |
| 23 applicable subsampling entries | 23 | Within 211 set | `8DAD5BE1C2BD8004B2B519C7E376510E9DC9B875DD90CE2BD630046AF0A65D1A` |
| 188 core HAC/bootstrap/wild entries | 188 | 211 minus 23 | `3D4268386379D963A1299080B5F7228E6776CDFB5D7C20C8F19FADAAFC0E0AB3` |
| 3 inapplicable AC-P6 × subsampling entries | 3 | Excluded per prereg §3.7 | `8BCF0D20DE6F54937242E64DDA7882FEEE27A2240E88ECF752053529B67169DA` |

Arithmetic check: 64 + 23 + 188 = 275 ✓

### Key unresolved issue

**153 versus 148 is UNRESOLVED — PRE-EXECUTION BLOCKER.** D6 records 153 compute cells per series. **148 unique DGP×method pairs IS independently reproducible** from the canonical RC2 source map (`DGP_SIZE_VALID_CI` in `run_ac11_confirmatory.py` lines 237–550): 83 pairs from 11 negative DGPs + 65 pairs from 8 positive DGPs = 148. Canonical `comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0)` accepts `beta1_true` via `btag`, yielding 278 distinct computation seeds per series (one per task identity); 148 is the unique pair count, not the computation-seed count. `dev_tasks.py` yields 18 pairs but is explicitly a development subset, not the confirmatory compute list. However, D6's 153 count cannot be reconstructed — no itemized 153-cell enumeration exists in any local artifact. **The Stage 18 `serial:126/parallel:153` interpretation as compute counts is CONTRADICTED** (not merely unverified): independent primary-source verification shows `serial:126` and `parallel:153` are source line numbers where the consumed seed literal `"confirm_A": 2026112703` appears in `run_ac11_confirmatory.py` line 126 and `run_ac11_confirmatory_parallel.py` line 153 at pinned commit `fb1ff3a4`. The Stage 18 file was first committed 2026-12-03, after D6's "153 compute cells" wording already appeared in git (2026-11-29, commit `5ed1f89`). No historical source version inspected produced 153 as a task or pair count. The two counts represent different units of analysis and are not directly comparable.

---

## 3. Verified D1–D9 decisions and their exact scope

The authoritative Owner Decisions Log (four copies; LF-normalized SHA-256 `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595`, git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`) contains exactly D1–D9. No D10, no OD-A…OD-F, no D-prime exists in the log.

### Authoritative log copies

| Copy | Path | Size | Line endings | Raw SHA-256 | Normalized SHA-256 |
|------|------|------|-------------|-------------|-------------------|
| C1/C4 | `...\wt_stage20\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` and `...\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_OWNER_DECISIONS_LOG.md` | 14,559 | CRLF | `29ED178CAFF260DF1DDFE5C6DF023F4E5226E9C10DA063749DE72A2F7575A8AC` | `ba3b96ba…` |
| C2/C3 | `...\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\docs\…` and `...\tmp_ac11_verify_final_20261202_004626\01_GOVERNANCE_PREREGISTRATION\AC11_OWNER_DECISIONS_LOG.md` | 14,354 | LF | `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` | `ba3b96ba…` |

Authoritative/tracked copy per STAGE18 §E2 line 55 and STAGE20 §3 P4 line 80: **C3** (LF content, blob `337bae45…`).

### D1–D9 summaries with issue-resolution flags

Issue key: I1=normative task denominator · I2=beta1=0.10 report-only/acceptance · I3=subsampling exec/report/blocker · I4=AC-P6 × subsampling · I5=153 vs 148 reconciliation · I6=exact approved manifest & hash · I7=source compat. w/ frozen v1.4.0 prereg.

| Decision | Summary (one line) | I1 | I2 | I3 | I4 | I5 | I6 | I7 |
|----------|-------------------|----|----|----|----|----|----|----|
| D1 (canonical code RC2) | Designates RC2 as sole canonical code; all 8 files byte-identical to pinned commit `fb1ff3a4` | NO | NO | NO | NO | NO | YES | YES |
| D2 (preregistration v1.4.0) | Adopts v1.4.0-AC11 as frozen prospective preregistration | NO | NO | NO | NO | NO | NO | YES |
| D3 (AC-N12 Reading B) | AC-N12/AC-P10 = documented blocker; no CI coverage computed | NO | NO | NO | NO | NO | NO | NO |
| D4 (12-method set) | 12-method set authoritative; subsampling_studentized b=6 in; b=7 rejected | NO | NO | YES* | NO | NO | NO | NO |
| D5 (documented blockers) | Subsampling family cannot be met at n=300; honest FAIL not forced PASS | NO | NO | YES* | NO | NO | NO | NO |
| D6 (seed allocation; 153 cells) | Series A seed 555774268; Series B 2026112704; 153 compute cells each | NO | NO | NO | NO | NO | NO | NO |
| D7 (SHA-256 manifest+prereg) | Records prereg SHA-256 + code manifest hash before computation | NO | NO | NO | NO | NO | YES | YES |
| D8 (conditional authorization) | Permits execution only after ALL preconditions satisfied; conditional | NO | NO | NO | NO | NO | NO | NO |
| D9 (critic signoff) | Requires independent critic signoff = APPROVED | NO | NO | NO | NO | NO | NO | NO |

\*D4 resolves I3 for execution scope; D5 resolves I3 for reporting/blocker treatment. Together D4+D5 fully resolve I3.

### Unresolved by any D1–D9 wording (verified by exact text scan)

- **I1 (normative task denominator):** "denominator" never appears; D6 states 153 cells/series but defines no normative denominator.
- **I2 (beta1=0.10 report-only/acceptance treatment):** "beta1" and "0.10" never appear in the log.
- **I4 (AC-P6 × subsampling applicability):** "AC-P6" never appears in the log.
- **I5 (153 vs 148 reconciliation):** D6 states 153 cells (line 117); "148" never appears; no reconciliation wording exists.

**Mandatory interpretation:** D1–D9 do **not** approve the 278-, 213-, 211-, or 188-task manifest. D1–D9 do **not** resolve the task denominator. D1–D9 do **not** grant execution authorization.

---

## 4. Frozen v1.4.0 normative requirements

### Source document

File: `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\preregistration_identity\AC11_PREREGISTRATION_V1_4_0_AC11.md` (P5, the RC2 canonical-baseline carrier)

All five local copies are identical after CRLF→LF normalization:
- LF-normalized SHA-256: `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`
- CRLF package-form raw SHA-256 (cross-reference only): `0914CD53B682AC253317A4A3B6F9A59F3354AE8DB7AE6658A58BD23F08AA4E29`

The strings `213` and `278` occur **zero times** in the preregistration (all 377 lines scanned). The preregistration defines **42 DGP×effect cells** and **12 CI methods**, but defines **no task count, no task manifest, and no approved 213- or 278-task list**.

### §2 — Fixed design (lines 51–76)

| Element | Line | Fixed value | Relevance to D10 |
|---------|------|-------------|------------------|
| Full DGP list | §2 L55 | 12 negative AC-N1…N12 (β₁=0) + 10 positive AC-P1…P10 × {0.10, 0.20, 0.40} = 42 DGP×effect cells | Source map has 35 cells with methods; AC-N12/P9/P10 excluded per D3/§17/§18 |
| β₁=0.10 exploratory | §2 L59 | β₁=0.10 **exploratory (report only)** | Governs I2: 64 applicable beta1=0.10 tasks are report-only, excluded from PASS |
| CI methods (12) | §2 L60 | HAC (3) + bootstrap/wild/bootstrap/subsampling (9); sieve NOT implemented | Governs method families for §6 acceptance |
| Subsampling block length | §2 L62 | b = floor(300^(1/3)) = 6; results reported honestly per DGP×level | Governs subsampling reporting |
| Seeds | §2 L68 | confirm_A = 555774268 (NEW, fresh); confirm_B = 2026112704 (RESERVED); 2026112703 CONSUMED | Matches D6 |

### §3.7 — Method applicability (lines 110–126)

The subsampling method row (line 125):
> `subsampling_studentized | Studentized subsampling (b=6) | 90/95/99 | Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300`

AC-P6 delegates to `dgp_AC_N8_heavy_tails` (heavy-tail, df=5) per `dgp_ac.py`. AC-P6 inherits AC-N8's heavy-tail structure.

The RC2 map contains three AC-P6 × subsampling entries:
| # | Task identity | Source line | beta1 | Report-only? |
|---|---------------|-------------|-------|--------------|
| 1 | `AC-P6|positive|beta1=0.1|subsampling_studentized` | `run_ac11_confirmatory.py` line 469 | 0.10 | YES |
| 2 | `AC-P6|positive|beta1=0.2|subsampling_studentized` | `run_ac11_confirmatory.py` line 478 | 0.20 | NO |
| 3 | `AC-P6|positive|beta1=0.4|subsampling_studentized` | `run_ac11_confirmatory.py` line 487 | 0.40 | NO |

These entries must be evaluated against the explicit §3.7 applicability rule. They are **not** ordinary computable CI tasks merely because they appear in the source map. See Section 7.

### §5.2 — Subsampling blocker (lines 154–158)

> Subsampling at n=300 cannot achieve consistent coverage across all DGPs. No single b achieves coverage within MC CI at all three levels across all DGPs; on AC-N6, AC-N8, AC-N12 no b works at any level (tested b=4–30). b=6 (= floor(300^(1/3))) is the theoretically justified default, but subsampling works only on simple DGPs (IID, AR, hetero-only) with DGP-appropriate b (8–15).
>
> **Action:** b=6 fixed as default. Subsampling results reported honestly per DGP×level. The subsampling method-family requirement (≥1 passing method×DGP at all 3 levels) **CANNOT BE MET** at n=300 — documented blocker, not forced to PASS.

### §6 — Method-family requirements (line 175)

> Method family requirement: HAC AND bootstrap AND wild-bootstrap must each have ≥1 passing method×DGP combination. Subsampling family: CANNOT BE MET at n=300 (documented blocker).

### §13 — Task identity (line 262)

> Task identity is the canonical 4-tuple (dgp_id, kind, beta1_true, method_name) — not a simplified 2-/3-tuple.

### §16 — PASS/FAIL/BLOCKED/COMPLETED conditions (lines 285–309)

AC-11 COMPLETED requires (among others): HAC AND bootstrap AND wild-bootstrap each ≥1 passing method×DGP; genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS; both Confirmatory A and B computed.

### §20 — Governance preconditions (lines 362–374)

All preconditions currently unmet: Research Status NOT lifted from PAUSED; `autonomous_stop.txt` NOT addressed (STOP); `can_run_confirmatory` NOT DONE; critic signoff PENDING.

---

## 5. Exact task inventory reconciliation

### Source map location

`DGP_SIZE_VALID_CI` dictionary literal in `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\run_ac11_confirmatory.py`, lines 237–550. Source SHA-256: `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC`.

Parsing method: deterministic AST parsing via `ast.parse()` + `ast.literal_eval()` (source not executed). Task identity fields: `(dgp_id, kind, beta1_true, method_name)`. Canonical identity string: `f"{dgp_id}|{kind}|beta1={beta1_true}|{method_name}"`.

Sample size: `n = 300` (global CONFIG constant, not per-task).

### Raw counts verified

| beta1 | Count |
|-------|-------|
| 0.00 | 83 |
| 0.10 | 65 |
| 0.20 | 65 |
| 0.40 | 65 |
| **Total** | **278** |

Source map covers AC-N1 through AC-N11 (beta1=0.0, 11 DGPs) and AC-P1 through AC-P8 (beta1=0.1/0.2/0.4, 8 DGPs × 3 = 24 cells). AC-N12, AC-P9, AC-P10 are excluded from the compute list:
- AC-N12: Reading B (D3), all methods SIZE_INVALID or METHOD_INAPPLICABLE, no coverage computed
- AC-P9: regime-switching, descriptive only (§2 L72, §17)
- AC-P10: maps to AC-N12, all methods SIZE_INVALID or METHOD_INAPPLICABLE

Total cells with methods: 11 + 24 = 35 (of 42 defined in prereg §2).

### Subsampling tasks in source map (33 total)

| beta1 | Count | DGPs |
|-------|-------|------|
| 0.00 | 9 | AC-N1, N2, N3, N4, N5, N7, N9, N10, N11 |
| 0.10 | 8 | AC-P1 through P8 |
| 0.20 | 8 | AC-P1 through P8 |
| 0.40 | 8 | AC-P1 through P8 |
| **Total** | **33** | |

Note: AC-N6 and AC-N8 have no subsampling entries in the map (consistent with §3.7 exclusion for heavy-tail DGPs at n=300).

---

## 6. Four task-set layers and their hashes

### Layer definitions

| Layer | Count | Definition |
|-------|-------|------------|
| L0 — Raw source-map inventory | 278 | All tasks present in `DGP_SIZE_VALID_CI` |
| L1 — Protocol-applicable execution/reporting | 275 | L0 minus 3 AC-P6 × subsampling entries (inapplicable per §3.7) |
| L2 — Report-only workload | 64 | L1 tasks with beta1=0.10 (65 minus 1 AC-P6 subsampling at 0.10) |
| L3 — Non-report-only applicable | 211 | L1 minus L2 (275 − 64) |
| L4 — Applicable subsampling (blocker-reporting) | 23 | Subsampling tasks within L3 |
| L5 — Core acceptance-evaluable | 188 | L3 minus L4 (211 − 23) = HAC + bootstrap/wild-bootstrap only |

Arithmetic: 64 + 23 + 188 = 275 ✓

### Classification dimensions (mutually interpretable)

A task may carry multiple classifications. The dimensions are:

| Dimension | Meaning |
|-----------|---------|
| `protocol_applicable` | Task is not one of the 3 excluded AC-P6 × subsampling entries |
| `report_only` | Task has beta1=0.10 and is protocol_applicable |
| `subsampling_applicable` | Task is subsampling, protocol_applicable, and NOT beta1=0.10 |
| `acceptance_evaluable` | Task is protocol_applicable, NOT beta1=0.10, and NOT subsampling |
| `inapplicable` | Task is one of the 3 AC-P6 × subsampling entries |

### Task inventory CSV

File: `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_TASK_INVENTORY.csv`  
Columns: `task_id,dgp,kind,beta1,method,method_family,is_beta010,is_subsampling,protocol_applicable,report_only,subsampling_applicable,acceptance_evaluable,inapplicable,inapplicable_reason,source_file,source_line`  
278 data rows + header.

### Task sets JSON

File: `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_TASK_SETS.json`  
Contains task_identities arrays for each layer, sorted lexicographically.

### Task set hashes JSON

File: `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_TASK_SET_HASHes.json`  
(Note: existing file, mixed-case name preserved.)

### Hash serialization specification (deterministic, reproducible)

| Property | Specification |
|----------|---------------|
| Identity format | `f"{dgp_id}|{kind}|beta1={beta1_true}|{method_name}"` |
| Sort order | Lexicographic ascending (Unicode code-point order), equivalent to Python `sorted()` |
| Join separator | LF (`\n`) between identities |
| Trailing newline | Yes — one final `\n` after the last identity |
| Character encoding | UTF-8 without BOM |
| Algorithm | SHA-256 |
| Output format | Uppercase hexadecimal (64 chars) |
| Line ending | LF only |

### Computed hashes (NEWLY RECONSTRUCTED — NOT APPROVED)

| Set | Count | SHA-256 (uppercase hex) | Status |
|-----|-------|-------------------------|--------|
| 278 raw | 278 | `C5F7BD833D0C38ABDFB443399282FEE87F2EE06800F11DA5CFD797C96FAB05E2` | NEWLY RECONSTRUCTED FORENSIC HASH |
| 275 protocol-applicable | 275 | `F3696979FF83D99BFA52392EAF1C7989C832FBB51B4558A7385DBF1B05BDCC2B` | NEWLY RECONSTRUCTED FORENSIC HASH |
| 64 report-only | 64 | `BDD425D83941721FD0C40B7A9DE1EB524D4383CAEA4ECCC1C70A8CCAECBAFA0D` | NEWLY RECONSTRUCTED FORENSIC HASH |
| 211 non-report-only applicable | 211 | `C788633760497FE96E52DB89B55E09604B8FBCA05DFD0492F2BDA368FF3A073E` | NEWLY RECONSTRUCTED FORENSIC HASH |
| 23 applicable subsampling | 23 | `8DAD5BE1C2BD8004B2B519C7E376510E9DC9B875DD90CE2BD630046AF0A65D1A` | NEWLY RECONSTRUCTED FORENSIC HASH |
| 188 core acceptance-evaluable | 188 | `3D4268386379D963A1299080B5F7228E6776CDFB5D7C20C8F19FADAAFC0E0AB3` | NEWLY RECONSTRUCTED FORENSIC HASH |
| 3 inapplicable AC-P6 × subsampling | 3 | `8BCF0D20DE6F54937242E64DDA7882FEEE27A2240E88ECF752053529B67169DA` | NEWLY RECONSTRUCTED FORENSIC HASH |

### Previous forensic hashes (from TRACK_T_SHA256_DIGESTS.txt)

| Set | Count | SHA-256 | Source |
|-----|-------|---------|--------|
| Full source map | 278 | `181B9090D9E65B9D0DC277AAA87E117178810F0259368CDF0EDDDFBC062D8DA9` | Previous forensic report |
| Non-report-only (no beta1=0.10) | 213 | `1764400A9A9255165DE370945ECCBB1509A31DC4EC5CC9F3063F67878BD773A8` | Previous forensic report |
| Core acceptance-evaluable | 188 | `E9F87CF9FAFA3D6D25FBBA48510485D19C8A2F432BD32C3878DC6525BD237F94` | Previous forensic report |
| CSV file bytes | 278 rows + header | `5E566945C2BFECD64FEBFD51BBF1442AB7426C724B77F9DE7E040AF4917B7E80` | Previous forensic report |

**Limitation:** The previous hashes cannot be reproduced in this environment because the original Python serialization script (`parse_dgp_map.py`) is not executable here (no Python interpreter available). The previous serialization used the same documented rule (sort with `sorted()`, join with `\n`, append final `\n`, UTF-8 no BOM, SHA-256 uppercase), but the exact byte-level behavior cannot be verified without the original runtime. The new hashes above use an explicitly defined, documented serialization that another auditor can reproduce.

Neither the previous nor the new hashes are "approved" — they are forensic reconstructions only.

---

## 7. AC-P6 × subsampling applicability

### The three entries

| # | Task identity | Source line | beta1 | Report-only? | §3.7 status |
|---|---------------|-------------|-------|--------------|-------------|
| 1 | `AC-P6|positive|beta1=0.1|subsampling_studentized` | `run_ac11_confirmatory.py` line 469 | 0.10 | YES | Inapplicable per §3.7 |
| 2 | `AC-P6|positive|beta1=0.2|subsampling_studentized` | `run_ac11_confirmatory.py` line 478 | 0.20 | NO | Inapplicable per §3.7 |
| 3 | `AC-P6|positive|beta1=0.4|subsampling_studentized` | `run_ac11_confirmatory.py` line 487 | 0.40 | NO | Inapplicable per §3.7 |

### Why inapplicable

1. AC-P6 delegates to `dgp_AC_N8_heavy_tails` per `dgp_ac.py` (confirmed in forensic report Section 3).
2. Preregistration §3.7 (line 125): subsampling is "Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300."
3. AC-N8 is designated heavy-tails (df=5) in §3.7. AC-P6 inherits this heavy-tail structure.
4. Therefore, per the explicit §3.7 rule, subsampling is not valid for AC-P6 at n=300.
5. No documentation in local evidence explains why AC-P6 subsampling appears in the source map. No source comment, no preregistration carve-out, no stage report justifies the inclusion.
6. This is an **unresolved specification issue**, not a confirmed coding error or intentional diagnostic.
7. **F5 adjudication:** §3.7 explicitly names AC-N6/N8/N12, not AC-P6. The extension of §3.7's exclusion to AC-P6 (which delegates to `dgp_AC_N8_heavy_tails`) is **owner inference**, not an explicit preregistration clause. The exclusion is reasoned (AC-P6 inherits AC-N8's heavy-tail structure) but not explicitly stated in the preregistration.

### Effect on report-only count

The AC-P6 × subsampling entry at beta1=0.10 (line 469) is one of the 65 beta1=0.10 tasks. Because it is inapplicable per §3.7, it is excluded from the report-only count:
- 65 beta1=0.10 tasks − 1 (AC-P6 subsampling at 0.10) = **64 report-only tasks**

### Owner-selected classification (M-04: Option 1)

The project owner has selected **Option 1** from `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` (Interpretation 1). All three entries are classified:

> `METHOD_INAPPLICABLE`

and excluded from computation, reporting, and PASS evaluation.

This is an **owner-approved applicability interpretation extending §3.7**, not an explicit preregistration clause. Frozen §3.7 explicitly names AC-N6, AC-N8, AC-N12 but does not explicitly name AC-P6. AC-P6 delegates to `dgp_AC_N8_heavy_tails` and inherits AC-N8's heavy-tail structure; the extension of §3.7's subsampling exclusion to AC-P6 by structural inheritance is the technical basis for the owner's interpretation.

The denominator 275 (278 − 3 AC-P6 × subsampling) depends on this owner interpretation and is **not** undisputed protocol-defined. The three identities remain in the raw inventory (278); none is deleted, hidden, or erased. Working applicable task-set count under M-04: 275, pending final manifest approval.

---

## 8. 153-versus-148 reconciliation

### Status: UNRESOLVED — PRE-EXECUTION BLOCKER

### Finding: 148 IS independently reproducible

The figure of **148 unique DGP×method pairs IS independently reproducible** from the canonical RC2 source map (`DGP_SIZE_VALID_CI` in `run_ac11_confirmatory.py` lines 237–550, source SHA-256 `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC`, pinned commit `fb1ff3a4`):

| Metric | Value |
|--------|-------|
| Raw task identities (DGP × beta × method, 4-tuples) | 278 |
| Unique (dgp_id, kind, beta1) keys | 35 |
| Unique DGP identifiers | 19 (11 negative + 8 positive) |
| Unique beta/effect values | 4 (0.0, 0.10, 0.20, 0.40) |
| **Unique DGP × method pairs (ignoring beta)** | **148** |
| Unique DGP × beta × method tuples | 278 |
| Unique method names | 12 |

Breakdown:
- **Negative DGPs: 83 pairs** (AC-N1 through AC-N11, beta1=0.0 only)
- **Positive DGPs: 65 pairs** (AC-P1 through AC-P8, same method set across all 3 beta levels)
- **Total: 83 + 65 = 148** ✓

Independent Bash audit (commit `a3f27cf`) corroborates: serial and parallel maps are byte-for-byte equal as parsed Python literals; 278 raw tasks → 148 pairs; collapse 278→148 is exactly the 65 positive-control pairs each appearing at 3 effect levels {0.10, 0.20, 0.40}: 195 positive tasks → 65 pairs; 130 duplicates.

Supporting files:
- `AC11_D10_148_PAIRS.csv` — Complete enumeration of all 148 unique (dgp_id, method_name) pairs (local serialization: `dgp_id,kind,beta1,method`)
- `AC11_D10_148_PAIRS.json` — Same data in JSON format
- `AC11_D10_35_KEYS.json` — All 35 unique (dgp_id, kind, beta1) source-map keys
- `AC11_D10_BASH_AUDIT_INTEGRATION.md` — Full integration of the independent Bash audit

### Finding: 153 cannot be reconstructed

**Owner Decisions Log, D6 line 117:**
> "New Series A seed: **555774268**, generated via OS cryptographic randomness … with derive_dgp_seed / comp_seed independence verified between Series A and Series B (**153 compute cells each**; cross-series value spaces fully disjoint)."

Corroborating references:
- STAGE18 (B_protocols_governance), BLK-02 line 346: "v1.3.0 pins, `2026112703` in serial:126/parallel:153"
- STAGE20 (B_protocols_governance), P13 line 89: "Seed inventory … cross-series independence (**153 cells**)"
- PART7D_EVIDENCE_CONSISTENCY_REPORT.md, line 54: "RUNP:153 and RUNS:126"

D6 states "153 compute cells each" but provides **no itemized list, no breakdown, and no derivation table**. No 153-item enumeration exists in any local artifact, in any repository version, or in any committed `.py` or `.json` file.

### Stage 18 `serial:126 / parallel:153` — CONTRADICTED as compute counts

Independent primary-source verification (Bash audit commit `a3f27cf`, read directly at pinned commit `fb1ff3a4`) establishes:

- **`serial:126`** is the line number in `run_ac11_confirmatory.py` containing `"confirm_A": 2026112703,`
- **`parallel:153`** is the line number in `run_ac11_confirmatory_parallel.py` containing `"confirm_A": 2026112703,`
- These are **source line numbers**, not execution counts.
- Four other documents in the same package use the same line-number reading (Stage 13, Stage 16, Stage 17, Part 7D ledger).
- The Stage 18 file was first committed 2026-12-03 (commit `ec75197`), **after** "153 compute cells" already appeared in git (2026-11-29, commit `5ed1f89`). Chronologically, Stage 18 cannot be the source of D6's 153.

**Verdicts:**
- "Stage 18 `serial:126 / parallel:153` are compute counts (126 serial, 153 parallel)": **CONTRADICTED**.
- "153 is a confirmed v1.3.0 parallel-execution count": **CONTRADICTED**. No v1.3.0 confirmatory execution is documented; the only executed series is Series A under v1.1.1-AC11 (26/304 computations), and 304 is the staging map, not 153.
- "153 is the same quantity described later in D6": **CONTRADICTED / not supportable** (different unit: source line number vs compute-cell count; Stage 18 post-dates D6).
- That the parallel-runner line number happens to equal D6's 153 is a numerical coincidence with no textual link.

### What the previous local audit proposed (preserved for history)

The previous local D10 investigation proposed that Stage 18 `serial:126/parallel:153` might explain D6's 153 compute cells as a v1.3.0 parallel-execution count carried forward into v1.4.0 documentation. This hypothesis is recorded here for historical traceability but is **contradicted** by independent primary-source verification.

### What remains UNRESOLVED

**The actual origin of D6's 153 count remains unresolved.**

**Missing evidence precisely identified:** The script, console output, or itemized enumeration from the 2026-11-29 D6 seed-verification process that produced the figure "153 compute cells each." No such artifact exists in any local evidence file, in any repository version, or in any committed file. D6 line 117 states the count but provides no definition, no breakdown, no derivation table, and no link to a manifest, source version, code hash, or enumeration.

### What must NOT be done

1. **Do not invent a 153-to-148 transformation.** The two sets cannot be compared because `D6_153_SET` cannot be reconstructed (no itemized list exists).
2. **Do not silently edit D6.** The Owner Decisions Log is append-only; D6 remains verbatim and unchanged.
3. **Do not describe 153 as inherited from v1.3.0.** The only v1.3.0-labelled code (RC2) yields 148, not 153, and Stage 18 post-dates D6.
4. **Do not claim 148 and 153 are two known versions of the same workload.** They represent different units of analysis and may originate from different source versions; the relationship is unknown.
5. **Do not claim D6 is entirely false.** D6's seed constants (555774268 / 2026112704) are reproducible; its cross-series disjointness *conclusion* is independently verified. Only its *count* (153) is unsupported.

### Correct treatment

A proposed new owner decision / erratum (e.g., D10) that:
- Preserves D6 historically (unchanged, append-only);
- Annotates D6's count of 153 as "unsupported, origin unverified, no artifact";
- Supersedes D6's unsupported count for the canonical RC2 seed identity scheme (148 unique `(dgp_id, method_name)` pairs per series);
- Records that D6's disjointness *conclusion* survives (verified independently for all 148 identities) even though its *count* does not.

### Comparison

| Property | 148 (RC2, verified) | 153 (D6, unsupported) |
|----------|---------------------|-----------------------|
| Count | 148 | 153 |
| Reproducible from source? | **YES** | **NO** |
| Unit of analysis | Unique DGP × method pairs (seed identities) | "Compute cells per series" (undefined) |
| Source | v1.4.0 RC2 `DGP_SIZE_VALID_CI` | D6 line 117 (prose only) |
| comp_seed compatible? | Yes (148 unique values per series) | No (comp_seed yields 148, not 153) |
| Enumeration exists? | Yes | **No** |
| Origin | Canonical RC2 source map | **Unknown / unresolved** |
| Stage 18 link | None (line numbers only) | Contradicted |

**The two counts are NOT directly comparable.** They represent different units of analysis and may originate from different source versions.

### Impact

- **Seed provenance:** D6's 153 figure is documented but its relationship to the actual RC2 task inventory (278 tasks, 35 cells with methods) is not independently verified. comp_seed produces 148 unique values per series, not 153.
- **Layer 1 task-set approval:** NOT affected. Task sets (278/275/211/188/64/23/3) are independently verified from source.
- **Layer 2 implementation readiness:** BLOCKED. Seed-provenance and comp_seed mapping cannot be verified until 153 is explained. Additionally, beta-level seed reuse (Section 8.5) requires an owner decision.
- **Layer 3 governance:** Independently blocked by STOP/PAUSED/NOT ALLOW.

---

## 8.5. The 148 / 117 / 278 distinction

These four concepts must be kept separate throughout all D10 documentation. 148 is **not** "148 independent statistical experiments."

| Concept | Count | Definition | Consumed by RNG? |
|---|---:|---|---|
| Raw task identities (4-tuples: `dgp_id, kind, beta1, method`) | **278** | All entries in `DGP_SIZE_VALID_CI` (canonical RC2, pinned commit `fb1ff3a4`) | N/A (task count, not seed count) |
| Unique `(dgp_id, method_name)` seed identities | **148** | Distinct `comp_seed` arguments per series (83 negative + 65 positive) | Defined for all 148 |
| HAC pairs with no RNG consumption | **31** | `hac_fixed_lag`, `hac_andrews`, `hac_prewhiten` pairs — `comp_seed` value is computed and logged but never passed to `default_rng` | **No** |
| RNG-consumed seed identities | **117** | 148 − 31 = identities whose `comp_seed` value initializes a bootstrap `default_rng` | **Yes** |
| Resampling task invocations | **221** | All non-HAC task identities (278 − 57 HAC tasks) | Reuse 117 distinct seeds |
| HAC task identities | **57** | 18 negative HAC tasks (1 level) + 39 positive HAC tasks (3 levels) | N/A (no RNG) |
| Distinct DGP data seeds per series | **19** | `derive_dgp_seed(base_seed, dgp_tag)` — one per DGP (AC-N1…N11, AC-P1…P8) | Data-generation RNG |

**Verification against canonical RC2 call paths:**
- The 3 HAC branches in `compute_ci_coverage_for_dgp_method` contain no seed/RNG reference
- The 9 resampling methods pass `comp_seed(...)` into `np.random.default_rng(int(seed))`
- Serial and parallel runners use identical `comp_seed` and `derive_dgp_seed` implementations
- Serial-runner frequency of data generation per task was not established by the Bash audit; this limitation is preserved

**Redundancy detail:** 221 resampling task invocations reuse 117 distinct seed values. The 65 positive resampling pairs each appear at 3 beta levels with the same seed (195 tasks → 65 seed values; 130 additional initializations beyond the first for each of the 65 identities). Negative resampling pairs appear at 1 level each (65 tasks → 65 distinct seeds).

**Caution:** 148 distinct seed identities is a deterministic seed-allocation property. It is **not** 148 independently validated statistical experiments; cells in one DGP share one data set, and for positive controls the three effect levels share both bootstrap seed and data noise (Section 8.6).

---

## 8.6. Beta-level common-random-number (CRN) issue — owner decision recorded (Option A selected)

### Owner decision: Option A selected

The project owner has selected **Option A: retain canonical RC2 common random numbers** for the original AC-11 per-cell CI coverage objective. This decision is recorded in the proposed D10 owner decision entry (`AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md`). Option B is **not selected**. No seed derivation changes are authorized unless later evidence establishes that they are necessary.

### Established property of canonical RC2

`comp_seed(series_seed, dgp_id, method_name)` **does not accept `beta1`**. Its signature is:

```python
def comp_seed(series_seed, dgp_id, method_name):
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag) % (2**31 - 1)
```

Consequently, for the 65 positive `(dgp_id, method_name)` pairs:

- **beta1 = 0.10, 0.20, and 0.40 receive the same bootstrap seed** (65 pairs × 3 levels = 195 tasks → 65 distinct bootstrap seed values; 130 additional task-level assignments beyond the first).
- `derive_dgp_seed(base_seed, dgp_tag)` also has no beta input, so the DGP data seed is shared across effect levels.
- Positive DGP wrappers forward the seed unchanged to the corresponding negative-DGP generator, so the three effect levels use the same underlying random draws; the outcome `y` differs only by the beta1 effect term.

**Result:** The three positive effect levels are strongly dependent (common random numbers + shared data noise), not three independent checks. They must not be counted as independent evidence in multiplicity or inferential claims.

### What the documents say

- **Frozen v1.4.0-AC11** (preregistration, LF-normalized SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`): Element 20 (line 74) defines `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2^31−1)`, "independent per (series, DGP, method)" — no beta term. Line 262 says task identity is the canonical 4-tuple including beta1. The preregistration **never states** whether effect levels share or must not share a seed. Seed reuse across beta is **UNSPECIFIED** by frozen v1.4.0.
- **Non-frozen later drafts** (v1.4.1 RC1 draft, RC3 draft): characterize the omission of `beta1_true` as a defect ("positive-control variants share bootstrap streams") and propose adding `btag = round(beta1 * 1000)`. These drafts have **no normative force** over frozen v1.4.0 and must not be treated as normative.

### What the owner accepts under Option A

- All three effect levels of each positive pair share the same bootstrap seed.
- All three effect levels share the same DGP data seed (via `derive_dgp_seed`).
- The three effect levels are dependent, not independent evidence.
- The three effect levels must NOT be counted as independent evidence in multiplicity or inferential claims.

### What is required

- **Formal preregistration amendment/addendum to v1.4.0-AC11** that: (a) records CRN acceptance as intentional, (b) states the three positive effect levels are dependent (not independent evidence), (c) does not assert any preregistered multiplicity rule (neither 65 nor 195 — §10 states multiplicity policy applicability to AC-11 CI-coverage acceptance "is not established and is not silently imported"), and (d) confirms COMPLETED criteria are evaluated per-cell with Series A and Series B as independent series. Without this codification, Option A is an undocumented interpretation of a silent protocol (§19 prohibits silent changes; §20 requires governance preconditions).
- Documentation and analysis-plan changes to preserve and disclose this interpretation.
- **No code changes to `comp_seed` required.**
- **No regeneration of source manifest required** (unless other changes are made).
- The amendment draft is at `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` — `DRAFT — NOT APPROVED — NOT EFFECTIVE`. It has not been adopted merely by being prepared.

### Methodological note (recommendation, not an owner decision)

If per-effect-level independence were ever intended (it is not under Option A), changing only `comp_seed` would be insufficient. `derive_dgp_seed` and the DGP data-generation path also share seeds across beta levels. The data seed would also need to be made effect-level-specific, or the shared-data-noise dependence would need to be explicitly accepted and documented. Under Option A, this dependence is accepted and documented.

Option A is now the owner-selected design. Layer 2 can proceed only after the formal amendment is adopted and the remaining Layer 1–3 preconditions are resolved. No execution is authorized.

---

## 9. Candidate D10 decision matrix

All recommendations below are **recommendations**, not existing owner decisions. No decision is made on behalf of the owner.

| # | Decision area | Verified state | Evidence | Choices for owner | Recommended (labeled) | Blocks |
|---|--------------|---------------|----------|-------------------|----------------------|--------|
| D10-I1 | Normative task denominator and workload | 278 raw tasks verified; prereg defines 42 cells × 12 methods, NO task count; no D1–D9 entry defines denominator | TRACK_T §2–3 (`run_ac11_confirmatory.py` lines 237–550); TRACK_P §2 (zero "213"/"278") | (a) Approve 278 as full workload <br> (b) Approve 213 as claim-bearing workload <br> (c) Approve layered: 275 applicable / 211 claim-bearing / 188 core | **Recommend layered (c)** — 275 total applicable execution/reporting, 211 claim-bearing, 188 core acceptance-evaluable; 64 report-only excluded from PASS | Blocks manifest approval until owner chooses |
| D10-I2 | beta1=0.10 treatment | 65 beta1=0.10 tasks exist; prereg §2 L59 designates exploratory/report-only; no D1–D9 entry addresses beta1=0.10 | TRACK_P §2 L59; TRACK_G (I2=NO for all D1–D9) | (a) Execute + report all 65, exclude from PASS <br> (b) Report only, no execution <br> (c) Execute + report + include in PASS | **Recommend (a)** — execute and report all 64 applicable (minus 1 inapplicable AC-P6) for transparency, exclude from claim-bearing PASS | Blocks PASS denominator definition |
| D10-I3 | Subsampling execution/report/blocker | 25 subsampling tasks in non-beta1=0.10 set; prereg §5.2 L154–158 / §6 L175: family CANNOT BE MET, documented blocker, honest reporting; D5 accepts blocker | TRACK_T §3; TRACK_P §2 (§5.2, §6); TRACK_G (D4, D5) | (a) Execute + report all applicable subsampling as blockers <br> (b) Document blocker from prereg + existing evidence; no recomputation <br> (c) Execute claim-bearing subsampling (beta1=0.2/0.4), treat beta1=0.10 subsampling as report-only | **Recommend (c)** — respects report-only designation while documenting claim-bearing blocker | Blocks subsampling reporting approach |
| D10-I4 | AC-P6 × subsampling | 3 entries present in source map; §3.7 excludes subsampling for AC-N8 (which AC-P6 delegates to); no documentation explains inclusion | TRACK_T §2 (lines 469/478/487); TRACK_P §2 (§3.7 L112–125); `dgp_ac.py` | (a) Treat as unresolved specification issue; exclude from PASS pending clarification <br> (b) Treat as intentional diagnostic; execute + report as blockers <br> (c) Treat as invalid entries; remove from source map | **Recommend (a)** — document discrepancy, exclude from PASS, owner clarifies | Blocks task map integrity decision |
| D10-I5 | 153 vs 148 reconciliation | 153 = cells/series per D6 line 117 (prose only, no enumeration); 148 IS independently reproducible from RC2 source map (83 negative + 65 positive DGP×method pairs); 278 = raw task identities. Stage 18 `serial:126/parallel:153` are **source line numbers** (consumed-seed literal `2026112703`), **CONTRADICTED** as compute counts; Stage 18 (2026-12-03) post-dates D6 (2026-11-29); no historical source version yields 153. 153 origin unresolved — missing 2026-11-29 D6 seed-verification script/console output. | Bash audit commit `a3f27cf` (primary report + 10 artifacts); D6 line 117; `run_ac11_confirmatory.py` lines 223–231, 237–550; `run_ac11_confirmatory_parallel.py` line 153; git `5ed1f89` (2026-11-29, first "153 compute cells"); Stage 18 `ec75197` (2026-12-03) | (a) Accept D6's 153 as historical documentation only; declare derivation unverified; adopt 148 as RC2 seed identity count <br> (b) Require production of 153-cell enumeration or documented explanation before accepting seed-provenance statement <br> (c) Treat 153 as unsupported; supersede via new D10 erratum without editing append-only D6 | **Recommend (c)** — preserve D6 verbatim (append-only), annotate count as unsupported/origin unresolved, supersede for RC2 seed identity scheme with 148; record missing evidence precisely | **PRE-EXECUTION BLOCKER** — blocks Layer 2 (seed provenance and beta-level CRN decision); does NOT block Layer 1 task-set approval |
| D10-I6 | Exact task manifest approval | No 213/278 manifest in prereg; Release Locks (278) are RC3-draft not v1.4.0; Candidate Manifest (213) is CANDIDATE/NOT APPROVED, task_hash serialization undetermined | TRACK_P §2 (zero "213"/"278"); §3 (RL1/RL2/RL3); §4 (candidate manifest, task_hash UNKNOWN) | (a) Approve Candidate Manifest (213) as-is <br> (b) Approve new 213/275 manifest with defined serialization (sorted identity strings, join '\n', sha256) <br> (c) Approve 278 manifest with defined serialization | **Recommend (b)** — approve 213-task manifest with defined serialization, bound to prereg LF hash `F79AFAF…5EA2E`; record candidate `task_hash`=`a94edd78…` as cross-reference only | Blocks manifest approval until owner chooses exact set + serialization |
| D10-I7 | Implementation readiness / source compatibility | Runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (V1_3_0, serial line 1154 / parallel line 1902), not v1.4.0; V1_3_0 file absent; runner applies no beta1=0.10 or subsampling filters; serial/parallel builders semantically identical | TRACK S §5; TRACK_T §2; `run_ac11_confirmatory.py` line 1154; `run_ac11_confirmatory_parallel.py` line 1902 | (a) Change runner prereg reference to v1.4.0; add filters; recover V1_3_0 for hash verification <br> (b) Keep runner as-is; document mismatch <br> (c) Regenerate release lock for v1.4.0 + approve new manifest | **Recommend (a)** — change prereg reference to frozen v1.4.0-AC11, add report-only/subsampling filters per approved manifest, recover V1_3_0, regenerate release lock | Blocks Layer 2 readiness; blocks code changes until owner approves |
| D10-I8 | Governance authorization vs task approval | STOP PRESENT, PAUSED, `can_run_confirmatory` NOT ALLOW, critic signoff PENDING; no D10 in log; D8 conditional only | TRACK_G §1–4; TRACK_P §2 (§20 L369–376) | (a) Resolve Layer 3 first (lift PAUSED, address STOP, set can_run_confirmatory=ALLOW, critic APPROVED), then Layer 1 <br> (b) Approve Layer 1 manifest while Layer 3 remains blocked (no execution yet) <br> (c) Bundle Layer 1 + Layer 3 approval together | **Recommend (b)** — approve Layer 1 task manifest now (D10 scope), explicitly noting Layer 3 remains blocked; no execution until Layer 3 resolved | Blocks all execution regardless of D10 |

---

## 10. Three independent readiness layers

### Layer 1 — Protocol and task approval

| Item | Status | Evidence |
|------|--------|----------|
| Normative task set | NOT YET APPROVED | Candidate sets reconstructed (278/275/211/188) but no owner-approved manifest |
| Report-only tasks | NOT YET APPROVED | 64 applicable beta1=0.10 tasks identified; owner must confirm treatment |
| Blocker-reporting tasks | NOT YET APPROVED | 23 applicable subsampling tasks identified; owner must confirm reporting approach |
| Inapplicable combinations | NOT YET APPROVED | 3 AC-P6 × subsampling tasks identified; owner must confirm exclusion |
| Exact approved manifest and hash | NOT YET APPROVED | New hashes computed but not approved by owner |

**Layer 1 can be decided by the owner now.** All evidence is available. The owner must select one exact task set, define its serialization/order/hash, and approve it.

### Layer 2 — Implementation readiness

| Item | Status | Evidence |
|------|--------|----------|
| Preregistration identity used by runner | NOT COMPATIBLE | Runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (V1_3_0), not frozen v1.4.0 (`run_ac11_confirmatory.py` line 1154, `run_ac11_confirmatory_parallel.py` line 1902) |
| Serial and parallel task-construction equivalence | VERIFIED | Both builders iterate full `DGP_SIZE_VALID_CI` map, skip only AC-P9, filter by method membership; semantically identical confirmatory inventories (TRACK S §2) |
| Correct applicability/report-only classifications | NOT IMPLEMENTED | Runner applies no beta1=0.10 filter and no subsampling filter; would compute all 278 tasks including report-only and subsampling |
| Source manifest and version identity | VERIFIED for RC2 | All 8 R1 files byte-identical to pinned commit `fb1ff3a4`; code manifest hash `28913cf6…` (D1) |
| 153 versus 148 reconciliation | UNRESOLVED | PRE-EXECUTION BLOCKER (Section 8) |
| Beta-level seed reuse (CRN) | UNSPECIFIED | Owner decision required: Option A (retain CRN) vs Option B (per-task seeds) — Section 8.6 |
| Deterministic provenance and resume behavior | PARTIAL | Checkpoint fail-closed validation implemented (lines 139–164) but prereg hash mismatch (V1_3_0 vs V1_4_0) would cause resume REJECT |

**Layer 2 is NOT READY.** Specific source-code changes are required before the runner genuinely implements any approved task set under v1.4.0. Owner must choose between recovering V1_3_0 preregistration or repointing runner to V1_4_0 (distinct choices, not silently made).

### Layer 3 — Governance and execution authorization

| Item | Status | Required | Evidence |
|------|--------|----------|----------|
| STOP resolution | BLOCKED | STOP must be addressed per governance | `user_data/autonomous_stop.txt` contains "STOP" |
| Research Status transition from PAUSED | BLOCKED | Must be lifted from PAUSED | Project governance; prereg §20 L366 |
| `can_run_confirmatory = ALLOW` | BLOCKED | Must be ALLOW | Currently NOT ALLOW; prereg §20 L368 |
| Valid Registry state | NOT VERIFIED | No Registry action permitted in this task | D8 conditional only |
| Verified Gate identity and behavior | NOT VERIFIED | Gate module not invoked in this task | No Gate execution permitted |
| Independent critic signoff | PENDING | Must be APPROVED | D9; prereg §20 L369 |

**Layer 3 is NOT AUTHORIZED.** No D10 decision may be interpreted as permission to run. STOP/PAUSED/NOT ALLOW remain in force.

**No single overall PASS is written** — this would mask blockers at Layer 2 and Layer 3.

---

## 11. Recommended owner decision wording (PROPOSED — not adopted)

The following wording is provided for the owner's consideration. It is **proposed only** and carries no authority until explicitly adopted by the owner.

### Proposed D10-I1 — Task denominator

> The owner approves a layered task structure for AC-11 confirmatory Series A and Series B:
> - **275 protocol-applicable tasks per series** as the total eligible execution/reporting inventory (278 raw RC2 source-map entries minus 3 AC-P6 × subsampling entries inapplicable per preregistration §3.7).
> - **64 report-only tasks** (beta1=0.10, excluding the 1 inapplicable AC-P6 × subsampling entry) to be executed and reported but excluded from claim-bearing PASS evaluation, consistent with preregistration §2 L59.
> - **211 non-report-only applicable tasks** (275 − 64) as the claim-bearing workload.
> - **23 applicable subsampling tasks** within the 211 set, to be executed and reported as documented blockers per preregistration §5.2, not forced to meet the family-level PASS criterion.
> - **188 core HAC/bootstrap/wild tasks** (211 − 23) as the core acceptance-evaluable set for preregistration §6 method-family requirements.
> - **3 AC-P6 × subsampling entries** classified `METHOD_INAPPLICABLE`, excluded from computation, reporting, and PASS evaluation.

### Proposed D10-I2 — beta1=0.10

> The owner confirms that the 64 applicable beta1=0.10 tasks remain report-only (exploratory) per preregistration §2 L59 and are excluded from claim-bearing PASS evaluation. The owner confirms their execution and reporting treatment as specified above.

### Proposed D10-I3 — Subsampling

> The owner confirms D5's accepted family-level blocker: the subsampling family cannot meet its requirement at n=300 and is documented, not forced to PASS. The owner confirms that 23 applicable subsampling tasks (within the 211 set) are reported honestly per DGP × confidence level per §5.2. The 3 inapplicable AC-P6 × subsampling tasks are excluded.

### Proposed D10-I4 — AC-P6 × subsampling (OWNER-SELECTED: Option 1, METHOD_INAPPLICABLE)

> The project owner has selected **Option 1** from `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` (Interpretation 1). The owner classifies all three AC-P6 × subsampling entries (beta1=0.10/0.20/0.40) as `METHOD_INAPPLICABLE`, per an owner-approved applicability interpretation extending frozen §3.7 to AC-P6 via AC-N8 delegation (`dgp_AC_P6_heavy_tails` delegates to `dgp_AC_N8_heavy_tails`), and excludes them from computation, reporting, and PASS evaluation.
>
> **Normative qualification:** Frozen §3.7 explicitly names AC-N6, AC-N8, AC-N12 but does not explicitly name AC-P6. The extension to AC-P6 is owner inference from structural inheritance, not a verbatim frozen-preregistration clause. The denominator 275 (278 − 3) depends on this owner interpretation and is not undisputed protocol-defined.
>
> **Raw inventory preserved:** All three identities remain in the raw source inventory (278); none is deleted, hidden, or erased. Working applicable task-set count under M-04: 275, pending final manifest approval. Manifest approval remains pending; no execution authorized.

### Proposed D10-I5 — 153 vs 148

> The owner acknowledges D6's documentation of 153 compute cells per series (line 117). The owner confirms that 148 unique DGP×method pairs are independently reproducible from the canonical RC2 source map (83 negative + 65 positive), and that 278 is the raw task-identity count. The owner declares that the derivation of 153 cannot be reconstructed from any local artifact, repository version, or committed file — no 153-item cell enumeration exists. The Stage 18 `serial:126/parallel:153` interpretation as compute counts is CONTRADICTED: independent primary-source verification shows these are source line numbers where `"confirm_A": 2026112703` appears (`run_ac11_confirmatory.py` line 126, `run_ac11_confirmatory_parallel.py` line 153 at commit `fb1ff3a4`), and Stage 18 (2026-12-03) post-dates D6's 153 wording (2026-11-29). comp_seed(series_seed, dgp_id, method_name) produces 148 unique values per series from the v1.4.0 map, not 153. The actual origin of D6's 153 remains UNRESOLVED; the missing evidence is precisely the script, console output, or itemized enumeration from the 2026-11-29 D6 seed-verification process. The owner does not assert a 153-to-148 transformation (the sets cannot be compared), does not silently edit append-only D6, and does not describe 153 as inherited from v1.3.0. D6's disjointness conclusion survives independent verification for all 148 identities; only its count is unsupported. This remains UNRESOLVED — PRE-EXECUTION BLOCKER for Layer 2 (seed provenance). The owner requires either (a) production of the 153-cell enumeration, or (b) a documented explanation of why 153 differs from 148, before accepting the seed-provenance statement. D6 is preserved verbatim as historical context and superseded for the RC2 seed identity scheme by this proposed erratum.

### Proposed D10-I6 — Exact task manifest

> The owner approves one exact task manifest for AC-11 confirmatory execution, specifying:
> - Task set: 211 non-report-only applicable tasks (or 275 total applicable including report-only, as the owner chooses)
> - Serialization: identity strings `f"{dgp_id}|{kind}|beta1={beta1_true}|{method_name}"`, sorted lexicographically, joined with LF, trailing LF, UTF-8 without BOM
> - Hash: SHA-256 uppercase hex, computed per the above serialization
> - Preregistration binding: v1.4.0-AC11 LF-normalized SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`
>
> The owner does **not** interpret D7 as approval of any particular task manifest. D7 records hash provenance only.

### Proposed D10-I7 — Implementation readiness

> The owner approves changing the RC2 runner's preregistration reference from `AC11_PREREGISTRATION_V1_3_0_AC11.md` to `AC11_PREREGISTRATION_V1_4_0_AC11.md`, adding beta1=0.10 report-only filtering and subsampling applicability filtering per the approved manifest, and regenerating the release lock bound to v1.4.0-AC11. The owner directs recovery of the V1_3_0 preregistration file for hash verification. No source files are modified in this D10 decision; changes are authorized for future implementation.

### Proposed D10-I8 — Governance separation

> The owner confirms that Layer 1 (task approval) is separate from Layer 3 (Gate/Registry authorization). D8 is conditional only; D9 remains pending; STOP/PAUSED/NOT ALLOW remain in force. No D10 decision is interpreted as permission to execute any confirmatory, diagnostic, or Monte Carlo run.

### Proposed D10-I9 — Beta-level seed identity (common random numbers) — Option A selected

> The owner records that canonical RC2 `comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0)` accepts `beta1_true` via `btag = round(beta1_true × 1000)`, so all three positive effect levels (0.10, 0.20, 0.40) of each of the 65 `(dgp_id, method_name)` pairs receive **distinct** bootstrap seeds (195 tasks → 195 distinct bootstrap seed values; no shared-bootstrap assignments). The DGP data seed `derive_dgp_seed(base_seed, dgp_tag)` has no beta input, so data noise is shared across effect levels — dependence arises via shared DGP data noise, not via a shared bootstrap stream. Frozen v1.4.0-AC11 does not specify whether effect-level seed sharing is intentional or a defect; later non-frozen drafts calling it a defect have no normative force.
>
> **Option A is selected.** The owner retains canonical RC2 common random numbers:
> - Keep `(series_seed, dgp_id, method_name)` as the seed identity (148 identities per series).
> - Explicitly accept common random numbers across positive beta levels.
> - The three positive effect levels are dependent (not independent evidence) and must not be counted as independent evidence in multiplicity or inferential claims.
> - Neither 65 nor 195 (nor any other number) is adopted as a multiplicity denominator; frozen §10 does not establish one.
> - COMPLETED criteria are evaluated per-cell with Series A and Series B as independent series.
> - No code changes to `comp_seed`, `derive_dgp_seed`, or RC2 runners are authorized.
> - **Requires a formal preregistration amendment/addendum to v1.4.0-AC11** that: (a) records CRN acceptance as intentional, (b) states the three positive effect levels are dependent (not independent evidence), (c) does not assert any preregistered multiplicity rule (neither 65 nor 195), and (d) confirms COMPLETED criteria are evaluated per-cell with Series A and Series B as independent series.
> - Option B is not selected. No seed derivation changes are authorized unless later evidence establishes necessity.
> - The amendment draft is at `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` — `DRAFT — NOT APPROVED — NOT EFFECTIVE`. It has not been adopted merely by being prepared.

---

## 12. Unresolved issues and pre-execution blockers

### Blocker B1: 153 vs 148 — UNRESOLVED — PRE-EXECUTION BLOCKER

D6 records 153 compute cells per series. **148 unique DGP×method pairs IS independently reproducible** from the canonical RC2 source map (83 negative + 65 positive). However, D6's 153 count cannot be reconstructed — no 153-item cell enumeration exists in any local artifact, repository version, or committed file. The Stage 18 `serial:126/parallel:153` interpretation as compute counts is **CONTRADICTED**: these are source line numbers where `"confirm_A": 2026112703` appears (`run_ac11_confirmatory.py` line 126, `run_ac11_confirmatory_parallel.py` line 153 at commit `fb1ff3a4`), and Stage 18 (2026-12-03) post-dates D6's 153 wording (2026-11-29). comp_seed produces 148 unique values per series, not 153. Cannot confirm seed provenance until 153 is explained. **Owner action required.** Blocks Layer 2 (seed provenance and beta-level CRN decision); does NOT block Layer 1 task-set approval.

### Blocker B2: Runner preregistration mismatch — Layer 2 NOT READY

RC2 runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (V1_3_0), not frozen v1.4.0. V1_3_0 file absent locally (hash/content unverifiable). Runner applies no beta1=0.10 or subsampling filters. **Owner must choose: recover V1_3_0 or repoint runner to V1_4_0.**

### Blocker B3: Governance authorization — Layer 3 BLOCKED

STOP PRESENT, PAUSED, `can_run_confirmatory` NOT ALLOW, critic signoff PENDING. No confirmatory execution authorized. **Owner must resolve via governance process (outside D10 scope).**

### Blocker B4: AC-P6 × subsampling — RESOLVED by owner decision M-04 (Option 1)

§3.7 excludes subsampling for AC-N8 heavy-tail DGPs; AC-P6 delegates to AC-N8 generator yet includes subsampling at all 3 beta levels. The owner has classified all three AC-P6 × subsampling entries as `METHOD_INAPPLICABLE` under an owner-approved applicability interpretation extending §3.7 to AC-P6 via AC-N8 delegation. The extension to AC-P6 is owner inference, not an explicit preregistration clause (§3.7 names AC-N6/N8/N12 only). The three identities remain in the raw inventory (278); they are excluded from confirmatory computation and PASS evaluation. Working applicable task-set count: 275, pending final manifest approval.

### Blocker B5: Candidate manifest task_hash undetermined

Candidate Task Manifest `task_hash`=`a94edd78…` serialization/order undetermined; not reproduced by any tested serialization. Cannot verify candidate manifest integrity binding. **Owner must define exact serialization or approve new manifest.**

### Issue I6: No owner-approved task manifest

No 213/278/275/211/188 manifest is approved anywhere in local evidence. D1–D9 do not define a normative denominator. **Owner must approve one exact manifest + serialization/order/hash.**

---

## 13. Exact evidence references and hashes

### Primary forensic report

- `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_FORENSIC_REPORT.md` — complete local forensic report

### Supporting forensic files (all under `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`)

| File | Description |
|------|-------------|
| `TRACK_T_TASK_INVENTORY.csv` | 278-row task inventory from source map |
| `TRACK_T_TASK_INVENTORY.md` | Task inventory markdown with per-DGP tables |
| `TRACK_T_SHA256_DIGESTS.txt` | Previous forensic SHA-256 digests (278/213/188/CSV) |
| `TRACK_G_DECISIONS.md` | D1–D9 decision analysis and 153 vs 148 reconstruction |
| `TRACK_P_PREREG_MANIFESTS.md` | Preregistration identity and manifest verification |
| `TRACK_S_SOURCE_IDENTITY.md` | RC2 source identity (all 8 files, 5 roots) |
| `parse_dgp_map.py` | Deterministic AST parsing script (not executable here — no Python) |

### Candidate output files (created by this draft)

| File | Description |
|------|-------------|
| `AC11_D10_TASK_INVENTORY.csv` | Full task inventory with classification columns (protocol_applicable, report_only, subsampling_applicable, acceptance_evaluable, inapplicable) |
| `AC11_D10_TASK_SETS.json` | Task identity arrays for each layer (278/275/211/188/64/23/3) |
| `AC11_D10_TASK_SET_HASHes.json` | SHA-256 hashes with full serialization specification (existing file, mixed-case name preserved) |
| `AC11_D10_148_PAIRS.csv` | Complete enumeration of 148 unique (dgp_id, method_name) pairs from RC2 source map |
| `AC11_D10_148_PAIRS.json` | Same data in JSON format |
| `AC11_D10_35_KEYS.json` | All 35 unique (dgp_id, kind, beta1) source-map keys |
| `AC11_D10_153_VS_148_SETS.json` | Set definitions and comparison metadata for 153 vs 148 reconciliation |
| `AC11_D10_153_VS_148_HASHes.json` | SHA-256 hashes for 148-pair set (153 set not computable) |
| `AC11_D10_153_VS_148_RECONCILIATION.md` | Full reconciliation report for 153 vs 148 discrepancy |
| `AC11_D10_OWNER_DECISION_DRAFT.md` | This draft document |

### Authoritative project documents

| Document | Path | Identity |
|----------|------|----------|
| Owner Decisions Log (authoritative LF copy) | `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\01_GOVERNANCE_PREREGISTRATION\AC11_OWNER_DECISIONS_LOG.md` | SHA-256 `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595`; git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf` |
| Frozen preregistration v1.4.0-AC11 (RC2 canonical carrier) | `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\preregistration_identity\AC11_PREREGISTRATION_V1_4_0_AC11.md` | LF-normalized SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| RC2 source map (`DGP_SIZE_VALID_CI`) | `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\run_ac11_confirmatory.py` lines 237–550 | SHA-256 `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` |
| Candidate Task Manifest | `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\05_REMEDIATION_CANDIDATE\manifests\AC11_CANDIDATE_TASK_MANIFEST.json` | SHA-256 `2EDE3582715C9D5D74E0A5831BBFAC600A497D6C4F67D26DAC363166013368D8`; task_hash `a94edd78…` (serialization undetermined) |
| RC2 pinned commit | `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` | All 8 R1 files byte-identical |
| Part 7D report commit | `724efe5a9ebf5d53340e9eef0714a15d6e1bae08` | Referenced in forensic report |
| Forensic package final commit | `dd9672caa659304135187134065c7b94f75919ca` | Referenced in forensic report |

### Seed allocation (D6)

| Seed | Purpose | Status |
|------|---------|--------|
| 555774268 | Confirmatory Series A | NEW, fresh, unused |
| 2026112704 | Confirmatory Series B | RESERVED, UNUSED |
| 2026112703 | Prior Series A | CONSUMED; re-use prohibited |
| 153 | Compute cells per series (D6 line 117) | Documented; relationship to task inventory UNRESOLVED |

---

## 14. Explicit statement: no run or Gate authorization is granted

**This draft grants no authorization of any kind.**

1. No `ExperimentGate` invocation is authorized or performed.
2. No confirmatory, diagnostic, development, or Monte Carlo run is authorized or performed.
3. No RNG-consuming workload is authorized or performed.
4. No statistical validation or CI-coverage computation is authorized or performed.
5. No STOP file, governance state, authorization flag, registry, preregistration file, source code, task manifest in canonical location, or project configuration is modified by this draft.
6. Nothing is committed or pushed to GitHub.
7. D1–D9 are not overwritten or appended.
8. No authoritative D10 entry is created.
9. AC-11 PASS remains `NOT ESTABLISHED`.
10. Research Status remains `PAUSED`; STOP remains `PRESENT`; `can_run_confirmatory` remains `NOT ALLOW`.

**No execution may begin until Layer 3 (STOP/PAUSED/can_run_confirmatory/critic signoff) is resolved by the authorized owner through the governance process, independent of this D10 draft.**

---

## Changelog — D10 implementation package (Sat Dec 05 2026)

| Section | Change | Reason |
|---------|--------|--------|
| §8.6 | Rewrote from "owner decision required (Option A vs B open)" to "owner decision recorded (Option A selected)"; added explicit statements: CRN intentional, three positive beta levels dependent, neither 65 nor 195 as multiplicity denominator, formal amendment required but not adopted, no code changes authorized | Reflects owner-approved Option A direction |
| Proposed D10-I9 | Replaced open Option A / Option B presentation with "Option A selected"; added all required explicit statements (CRN intentional, dependence, no multiplicity denominator, amendment required but not adopted, Option B not selected) | Reflects owner-approved Option A direction |
| §14 | Unchanged — no execution authorization granted | Governance restrictions preserved |
| §7 / Proposed D10-I4 / Blocker B4 | Updated M-04 from "owner decision still required" to owner-selected Option 1 (`METHOD_INAPPLICABLE`); AC-P6 × subsampling excluded from computation/reporting/PASS; §3.7 extension flagged as owner inference, not explicit clause; raw inventory preserved at 278; working applicable set 275 pending manifest approval | Reflects owner-selected M-04 direction |

**Documents NOT modified by this change:** `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` (independent auditor's external position), `AC11_D10_FINAL_CLOSURE_AUDIT.md` (final closure audit — preserved as historical record).

**End of draft.** This document records the owner-approved Option A direction but remains `DRAFT — NOT AN OWNER DECISION`. The formal amendment at `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` is `DRAFT — NOT APPROVED — NOT EFFECTIVE`. No execution prompt, no Layer 3 authorization, and no governance mutation is created or implied.