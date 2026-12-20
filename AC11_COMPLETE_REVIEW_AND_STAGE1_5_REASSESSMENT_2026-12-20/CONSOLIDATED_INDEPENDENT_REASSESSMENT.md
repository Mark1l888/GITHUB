# Consolidated Independent Reassessment

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Repository:** `https://github.com/Mark1l888/GITHUB`  
**Stage 1.5 branch:** `ac11-stage1-statistical-remediation-2026-12-19`  
**Stage 1.5 final commit:** `777f89005b00453673fa4af6bf0b40a06c42770a`  
**Remote `main`:** `bb46c427b92d36a261d03281cb3f78c845c523b3` (unchanged)  
**Date:** 2026-12-20  
**Mode:** Strictly read-only static analysis, deterministic calculation, and Git object verification. No confirmatory computation, no protected-seed access, no governance modification.

---

## Table of Contents

1. [Executive Summary and Combined Verdicts](#1-executive-summary-and-combined-verdicts)
2. [Artifact Discovery and Reconciliation](#2-artifact-discovery-and-reconciliation)
3. [Independent Audit of the Consolidated Owner Decision Brief (Part II)](#3-independent-audit-of-the-consolidated-owner-decision-brief)
4. [Stage 1.5 Publication Integrity Reconstruction (Part III)](#4-stage-15-publication-integrity-reconstruction)
5. [Stage 1.5 Statistical NO-GO Independent Reassessment](#5-stage-15-statistical-no-go-independent-reassessment)
6. [Independent Statistical Calculation Reconstruction (Part IV)](#6-independent-statistical-calculation-reconstruction)
7. [Marginal vs Joint Power Analysis](#7-marginal-vs-joint-power-analysis)
8. [Consolidated Findings Register](#8-consolidated-findings-register)
9. [Separate Verdicts](#9-separate-verdicts)
10. [Owner Decisions Remaining](#10-owner-decisions-remaining)
11. [Validation State](#11-validation-state)
12. [Forbidden Computations Confirmed Not Performed](#12-forbidden-computations-confirmed-not-performed)

---

## 1. Executive Summary and Combined Verdicts

This reassessment independently examines all AC-11 evidence from primary sources. The previous independent critic's output is treated as an input to examine, not an authority to defend.

### Dimension verdicts

| Dimension | Verdict | Basis |
|-----------|---------|-------|
| Git identity & publication integrity | **PASS (VERIFIED)** | Remote HEAD `777f890...`, parent chain, `main` SHA `bb46c427...`, 2-file final diff, 51/51 `SHA256SUMS.txt` blob & working-tree digests, frozen preregistration SHA `f79afaf...` exact match on raw Git bytes. |
| Source provenance | **PASS (WITH DOCUMENTED LIMITATIONS)** | All 8 `corrected_candidate/` modules byte-identical to Stage 8 V2; manifests match bytes and `_manifest_hash`; `dev_tasks.py` and runner entry unpinned by frozen verifier (honestly documented); `task_manifest_hash` honestly `NOT CERTIFIABLE`; external gate/registry/STOP state UNVERIFIED. |
| Engineering remediation | **PASS (VERIFIED)** | C06-B I01 helper bug fixed (ratio 1.25980685, not ×26); `disposition_source` fixed on all 278 records; `guardrails.py` hardened and diagnostic-only (not wired into frozen runner); 72/72 unique deterministic tests pass (duplicate `test_C04` removed). |
| Statistical methodology & evidence | **BLOCKED — NO-GO FOR VALIDATION CLAIM** | Proven defects remain in frozen statistical methods (Andrews, prewhitening, block-wild, DWB null path, N11 pooling, C06-B dev-only); fixed MC band is non-rejection only, not equivalence. |
| Frozen-protocol conformance | **PASS (NON-MODIFICATION VERIFIED)** | Frozen preregistration SHA-256 unchanged; frozen V2 mirror and historical Validation A/B JSONs unchanged; `stop_invalid_fraction_max` gap accurately documented as unenforced. |
| Governance authorization | **NOT GRANTED (BLOCKED)** | Release Lock is a prospective draft; GOV-DQ1–DQ3 and CLAIM-D1–D4 remain OPEN; external gate/registry/STOP state UNVERIFIED. |
| Confirmatory execution readiness | **PROHIBITED / NOT READY** | Research Status PAUSED, STOP unchanged, confirmatory execution PROHIBITED, no protected seeds consumed. |
| Readiness for owner decisions & prospective protocol | **PASS TO OWNER-DECISION STAGE** | All technical/evidence prerequisites honestly isolated and independently reproducible. |

### Overall verdict

**OWNER REVIEW AFTER SPECIFIC CORRECTIONS.** The Stage 1.5 package is integrity-verified and internally reconciled. No critical or high-severity engineering/evidence defect blocks the owner-decision stage. All remaining blockers are properly isolated as owner decisions (CLAIM-D1–D4, GOV-DQ1–DQ3), prospective protocol corrections, external governance verification (UNVERIFIED), or restricted computations requiring fresh authorization.

**Critical distinction:** A publication-integrity PASS is never a statistical PASS. Statistical sign-off remains BLOCKED.

---

## 2. Artifact Discovery and Reconciliation

### 2.1 Consolidated Owner Decision Brief

| Attribute | Value |
|-----------|-------|
| File | `AC11_CONSOLIDATED_OWNER_DECISION_VALIDATION_PROTOCOL_BRIEF.md` |
| Path | `D:\ft_userdata\AC11_CONSOLIDATED_OWNER_DECISION_VALIDATION_PROTOCOL_BRIEF.md` |
| Size | 60,215 bytes |
| SHA-256 | `F2CE2D19A68F6543CAC9FD902A7F056DC9AC844306920D0B61D7B591074C899A` |
| Last write | 2026-12-20 15:07:44 |
| Contents | 12 parts (Part I–XII) covering CLAIM-D1–D4, GOV-DQ1–DQ5, OD-1–OD-5, prospective protocol, owner decisions, execution state, final recommendations |

A dossier version also exists: `AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` (75,233 bytes, SHA `71B0CD9B...`). The brief at the expected path is the authoritative working document.

### 2.2 Stage 1.5 Publication Verification and Statistical NO-GO Reassessment Material

The exact title phrase **"Stage 1.5 Publication Verification and Statistical NO-GO Reassessment"** does **not** appear verbatim in any searchable local text file. The Stage 1.5 package's governing report is titled:

- **`STAGE1_5_REMEDIATION_REPORT.md`** — "AC-11 Stage 1.5 — Independent Re-Audit Corrections and Evidence Hardening"
- Package: `AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/`
- Audited commit: `d412faadd6c7626db6833ecffa02302dbce6fc5f`
- Final commit: `777f89005b00453673fa4af6bf0b40a06c42770a`

The report explicitly states: "NOT a new statistical validation, NOT a new statistical method, NOT confirmatory execution." Its final status: "STAGE 1.5 TECHNICAL / EVIDENCE REMEDIATION COMPLETE — STATISTICAL SIGN-OFF BLOCKED."

All 51 package files are preserved byte-for-byte in `SOURCE_EVIDENCE/stage1_5_package/`.

### 2.3 Previous Independent Critic Material

Two independent critic reports were located:

| Report | Scope | Verdict | Date | Path |
|--------|-------|---------|------|------|
| `AC11_CI_COVERAGE_INDEPENDENT_CRITIC_20261215.md` | AC-11 CI Coverage Validation vs primary evidence | **FAIL — NO-GO UPHELD** | 2026-12-15 | `SOURCE_EVIDENCE/critic_material/` |
| `AC11_INDEPENDENT_CRITIC_VERDICT_20261215.md` | AC-11 Governance State (cryptographic) | **PASS** (governance state only) | 2026-12-15 | `SOURCE_EVIDENCE/critic_material/` |

The exact phrase **"PASS TO OWNER-DECISION STAGE"** does **not** appear verbatim in any local text file. It may exist only within ZIP archives (contents listed but not extracted) or as a paraphrased title. The CI-coverage critic's verdict is FAIL/NO-GO UPHELD, not PASS. The governance critic's PASS is limited to cryptographic/governance-state properties and explicitly states it is **not** external critic signoff (D9 pending).

Additional critic material located:
- External critic report reconciliation: `AC11_EXTERNAL_CRITIC_REPORT_RECONCILIATION.md` (forensic audit report, 63,901 bytes, 495 lines, 21 contradiction register entries)
- Critic review package with CR-01–CR-10 criteria (unfilled verdict checkboxes)
- Critic ZIP packages: `AC11_CRITIC_PACKAGE_SIGNED_VERIFIED_20261215.zip`, `AC11_INDEPENDENT_CRITIC_HANDOFF.zip`, `AC11_D9_CRITIC_PACKAGE.zip`, etc.

### 2.4 Git Repository State (Independently Verified)

| Ref | SHA |
|-----|-----|
| Remote `origin/ac11-stage1-statistical-remediation-2026-12-19` | `777f89005b00453673fa4af6bf0b40a06c42770a` |
| Local HEAD (same branch) | `777f89005b00453673fa4af6bf0b40a06c42770a` |
| Direct parent of HEAD | `6b5467567c2d9293ab923d84d48157918ebdae0a` |
| Remote `origin/main` | `bb46c427b92d36a261d03281cb3f78c845c523b3` |
| Local `main` | `dcc14ec130bbbb6d464397819ac23065277c63d1` (diverged, 4 commits behind remote) |

The local `main` was **not** used as the publication base (per Part XVII requirements).

---

## 3. Independent Audit of the Consolidated Owner Decision Brief (Part II)

The full 12-part brief was read line-by-line. Every important claim was traced to primary evidence.

### 3.1 CLAIM-D1–D4 Verification

| Claim | Owner-Confirmed Substance | Brief Correctly Preserves? | Finding |
|-------|---------------------------|---------------------------|---------|
| CLAIM-D1 | Claim mode = inferential validity (not descriptive-only) | **Yes** | Formal wording matches; new preregistration required before any inferential claim. |
| CLAIM-D2 | Undercoverage stricter than overcoverage; α=0.05 family-level; β=0.10 (power 90%); multiplicity addressed; δ90/δ95/δ99 NOT selected | **Yes** | Margins explicitly not selected; analytical framework supplied, not a final choice. |
| CLAIM-D3 | Limited, explicitly predefined DGP domain; no retrospective outcome-based exclusions | **Yes** | Inclusion/exclusion table in Part VI; exclusions on structural/statistical grounds only. |
| CLAIM-D4 | `∀ f : P_Af ∩ P_Bf ≠ ∅` same witness in both series; fail-closed on conflict; no tie-breaking/pooling; β variants not independent without justification | **Yes** | Formalized in Part IV; duplicate β variants treated as replicates. |

**No formalization goes beyond the owner's actual approval.** The brief correctly distinguishes owner-confirmed decisions from open items.

### 3.2 GOV-DQ1 — Task Manifest

The brief reconstructs:
- 278 raw identities ✓ (reproducible from `DGP_SIZE_VALID_CI`)
- 275 historical working identities (278 − 3 D10-inapplicable) ✓
- 211 pending tasks ✓
- 188 proposed APPLICABLE ✓ (not owner-approved)
- 64 REPORT_ONLY ✓ (β=0.10 positive controls)
- 23 BLOCKER_REPORTING ✓ (not in `DISPOSITION_VALUES`)
- 3 METHOD_INAPPLICABLE ✓ (AC-P6 × subsampling_studentized, M-04 Option 1)
- 148 unique `(dgp_id, method_name)` pairs ✓ (independently reproducible)
- 153 legacy compute-cells ✗ (cannot be reproduced; unverified legacy)

**F-19 (verified):** `canonical_task_manifest_hash()` requires key `beta1_true`, but shipped manifest uses `beta1`. Structural hash rejects the actual artifact (fail-closed). Semantic hash `941143d60a8b9c12bfed84e8c0fa59a596747c069d8e2cea1183a84d67942b62` is reproducible and matches the frozen Release Lock.

**The five layers are correctly distinguished:** raw identity / owner-approved applicability / acceptance-evidence-unit registry / manifest content hash / canonical semantic identity hash.

**Status:** OPEN. `task_manifest_hash = NOT CERTIFIABLE` until owner approval of exact bytes.

### 3.3 GOV-DQ2 — Multiplicity Denominator

The brief correctly reconstructs the hypothesis/evidence family:
- One inferential claim = family-completion claim (same witness passes in both Series A and Series B at all 3 levels)
- 3 family claims (HAC, bootstrap, wild-bootstrap)
- Existential rule within family induces look-elsewhere effect
- A/B series NOT double-counted (same-witness replication)
- Confidence levels are joint endpoint per cell
- Duplicate β variants not independent witnesses

**Two multiplicity options correctly presented:** replication-adjusted (`α_cell = √(α_family / E_f)`) and conservative Bonferroni (`α_family / E_f`).

**Denominator is conditional** on GOV-DQ1 and CLAIM-D3 — correctly not mechanically selected. Recommended basis: 148 unique pairs distributed across 3 families.

**Illustrative table:** E_f=49 → N≈22,863; E_f=148 → N≈25,616; E_f=188 → N≈26,678; E_f=275 → N≈24,380* / 27,898. All ≫ 10,000.

### 3.4 GOV-DQ3 — REPORT_ONLY and METHOD_INAPPLICABLE

Correctly verified:
- REPORT_ONLY (64): exploratory, not acceptance-bearing, descriptive-only
- METHOD_INAPPLICABLE (3): genuinely inapplicable by protocol, excluded from confirmatory computation
- BLOCKER_REPORTING (23): proposed, not in `DISPOSITION_VALUES`, non-authorizing

**No REPORT_ONLY or METHOD_INAPPLICABLE task counts as passing evidence.** ✓

### 3.5 GOV-DQ4 — 148 vs 153

**148 is verified:** unique `(dgp_id, method_name)` pairs ignoring β = 83 negative + 65 positive = 148. The 278→148 collapse = 3 β-levels of 65 positive pairs (83 + 195 = 278; collapse β gives 83 + 65 = 148; 130 β-duplicates).

**153 cannot be reproduced:** No version of any runner yields 153; no `.py` or `.json` contains 153 as a count; it exists only in prose. The claimed "153 compute cells" has no itemized list, no breakdown, no derivation table.

**The 5-item difference (153−148=5) cannot be itemized.** No five additional unique pairs can be identified from available evidence. Correctly documented as unresolvable without a missing 153-cell enumeration.

**Status:** RESOLVED as far as evidence permits (148 verified; 153 unverified; difference unresolvable). Owner acknowledgment recommended.

### 3.6 GOV-DQ5 — M-13 Provenance

**Controlling-status conflict correctly identified:**
- Ratified Owner Decisions Log (Section C): M-13 erratum "APPROVED and formally APPENDED ... on 2026-12-06"
- Standalone erratum draft: "DRAFT — NOT APPROVED — NOT EFFECTIVE — FOR OWNER REVIEW ONLY"
- External critic reconciliation: M-13 ratification does NOT close DQ-5

**DQ-5 correctly treated as OPEN** pending owner confirmation of Section C ratification and a formal, separately applied append-only erratum to the M-04 supporting record.

**Verified serial-runner identities:**
- R1: `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f`, 65,320 bytes, AC-P6 lines 491/500/509
- R2: `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec`, 53,474 bytes, AC-P6 lines 469/478/487

**Five differing lines** between M-04 copies: 31, 38, 59, 60, 61 (not only line 38).

**Errata draft SHA-256:** `B341EF6A4F8DED77563964CA10ACF8F7F78BFEC932D482571F20A10B9ECDC7DB` / 20,542 bytes (matches ratified log Section A).
**Ratified Owner Decisions Log SHA-256:** `B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13` / 47,779 bytes.

**DQ-5 is OPEN** — not closed by M-13 existence or secondary README descriptions.

### 3.7 OD-1–OD-5 and Execution Governance

All five historical decisions independently verified:

| OD | Subject | Status | Remaining Gap |
|----|---------|--------|---------------|
| OD-1 | D1 line 27 interpretation | RECORDED | Canonical runner identity OPEN |
| OD-2 | Authoritative manifest for RC2 | RECORDED | Canonical RC2 manifest identity OPEN |
| OD-3 | Authoritative release lock for RC2 | RECORDED | Release-lock gap OPEN |
| OD-4 | comp_seed formula (with vs without btag) | RECORDED | Seed-formula conflict OPEN |
| OD-5 | Runtime `verify_release_lock()` enforcement | RECORDED | Runtime lock NOT implemented |

**Runner compliance matrix (all four runners verified by whole-file SHA-256):**

| Runner | comp_seed | Prereg binding | Seed freshness | `verify_release_lock()` in `main()` | Fully admissible |
|--------|-----------|----------------|----------------|-------------------------------------|------------------|
| R1 (`ddb5e58c…`) | 4-arg +btag | v1.4.0-AC11 (frozen) | Fresh 555774268 | NO | NO |
| R2 (`f9601335…`) | 3-arg | v1.3.0-AC11 (superseded) | Consumed 2026112703 | NO | NO |
| Version A (`6b189785…`) | 4-arg +btag | v1.4.0-AC11 (frozen) | Fresh 555774268 | NO | NO |
| Version B (`88e1d4f4…`) | 3-arg | v1.3.0-AC11 (superseded) | Consumed 2026112703 | NO | NO |

**None of the four runners is fully admissible.** All four lack runtime lock enforcement; all fail on at least one independent ground.

**GOV-STATE:** Research Status PAUSED, STOP present, `can_run_confirmatory` NOT ALLOW, critic signoff PENDING, Experiment Gate BLOCK. **Confirmatory execution NOT ELIGIBLE.** D8 conditional authorization is not current execution permission.

---

## 4. Stage 1.5 Publication Integrity Reconstruction (Part III)

### 4.1 Git Chain (Independently Verified via `git log` / `git diff`)

| Step | Commit SHA | Parent SHA | Diff |
|------|-----------|------------|------|
| Stage 1.5 publication | `b290a66b0d05ed2d2a77204a27df307e588bb62d` | `d412faadd6c7626db6833ecffa02302dbce6fc5f` | Verified parent |
| Stage 1.5.1 reconciliation | `368e7817e77aa18c2f0960d2d98266b2645342b4` | `b290a66b0d05ed2d2a77204a27df307e588bb62d` | 4 files |
| Checksum correction | `6b5467567c2d9293ab923d84d48157918ebdae0a` | `368e7817e77aa18c2f0960d2d98266b2645342b4` | 1 file (SHA256SUMS.txt) |
| Final report consistency | `777f89005b00453673fa4af6bf0b40a06c42770a` | `6b5467567c2d9293ab923d84d48157918ebdae0a` | **Exactly 2 files** |

Final commit `777f890` properly updates Section 5.1 with the 3-commit predecessor chain, updates Condition #11 to `6b546756...` (parent `368e781...`), and removes the stale open bullet.

`AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19/` and `AC11_PASS_RECOVERY_AUDIT_PACKAGE/`: **0 diffs** across `d412faad..777f8900`.
`AC11_PREREGISTRATION_V1_4_0_AC11.md`: **0 diffs** across `b290a66b..777f8900`.

### 4.2 SHA256SUMS.txt Independent Raw-Blob Verification

Using a standalone Python script against `git show 777f8900...:<path>` AND working-tree bytes:

| Check | Result |
|-------|--------|
| Entries | 51 (matching 51 tracked controlled files, excluding SHA256SUMS.txt) |
| Self-exclusion | PASS |
| Duplicate paths | 0 |
| Missing controlled files | 0 |
| Extra/out-of-package paths | 0 |
| Raw Git blob SHA-256 mismatches | 0 |
| Working-tree SHA-256 mismatches | 0 |
| All entries verified OK | **51/51** |

The manifest's `c83e27cd...` (ACCEPTANCE_LOGIC_SPEC.md), `b582fc8d...` (STAGE1_5_REMEDIATION_REPORT.md), `f79afaf6...` (preregistration), and all module hashes match raw Git blob bytes exactly.

### 4.3 corrected_candidate/ vs Frozen Stage 8 V2 Parity

All 8 Python modules byte-identical:
- `ac11_common.py`, `ac11_inventory.py`, `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `run_ac11_confirmatory_serial_candidate.py`, `stats_ac.py`, `stats_ac_ci.py` — all MATCH

`corrected_candidate/AC11_SOURCE_MANIFEST_SHA256.json` (`891ad499...`) is the corrected 6-module runtime pin manifest, distinct from V2's broken manifest.

### 4.4 Standalone Verifier

`py scripts/verify_package.py` → exit 0, **18 checks, 0 failures, 1 not certifiable**:
- `task_manifest_hash` correctly `NOT CERTIFIABLE` (canonical structural hash expects `beta1_true`; shipped manifest uses `beta1`).
- Release Lock identifies itself as `v1.4.0-AC11-PROSPECTIVE-REMEDIATION-DRAFT` (NOT owner-approved, NOT confirmatory-authorizing).
- Known limitation: pins only 6 modules, omitting `dev_tasks.py` and runner entry; external gate/registry/STOP state UNVERIFIED.

### 4.5 What Was NOT Found

- No file was silently excluded, altered, or replaced during publication.
- No duplicate, missing, or extra files beyond the 51 checksummed entries.
- No frozen statistical source was modified.
- No governance record was changed.

---

## 5. Stage 1.5 Statistical NO-GO Independent Reassessment

### 5.1 Previous Critic's PASS — Not Relied Upon

The exact phrase "PASS TO OWNER-DECISION STAGE" was not found verbatim in any local file. The CI-coverage independent critic returned **FAIL — NO-GO UPHELD**. The governance critic returned PASS but only for cryptographic/governance-state properties, explicitly **not** external critic signoff (D9 pending). Neither establishes statistical validity, final sign-off, validation readiness, or execution authorization.

### 5.2 Publication-Integrity PASS ≠ Statistical PASS

Confirmed: the Stage 1.5 publication-integrity verification (51/51 checksums, git chain, module parity) is sound, but it provides **zero evidence** of statistical validity. The report itself states "No overall PASS is reported" and "Statistical sign-off BLOCKED."

### 5.3 Statistical NO-GO Status

The NO-GO is **CONFIRMED WITH MATERIAL CORRECTIONS**:

**Correctly identified defects (previously found, independently reproduced):**
- Source manifest hashes (7/8 wrong in V2) — corrected in new candidate
- AC-N1 `hac_fixed_lag` eligibility contradiction — verified
- 18 A/B `pass_primary` disagreements; 22 `size_valid` disagreements — verified
- `hac_andrews` shared bandwidth defect — verified at `stats_ac.py:202-243`
- `hac_prewhiten` pooled φ + double recolouring — verified at `stats_ac.py:1307-1352`
- DWB not Shao-matched; null path pooled/global normalized — verified
- Block-wild destroys serial covariance — verified by algebraic proof
- Sonnet F-07 finite-B quantile bias — verified under idealized assumptions
- N11 pooled 600 observations — verified at `dgp_ac.py:224-241`
- Coverage band arithmetic — verified
- "In band" ≠ equivalence/validity — verified from frozen prereg §10
- Holm does not control false acceptance — verified from frozen prereg §10

**Material corrections to the NO-GO framing:**
1. The NO-GO should explicitly state that N=10,000 is **insufficient for defensible margins with multiplicity control** (requires ≈22,800–27,600 for δ95=0.005).
2. The NO-GO should distinguish the publication-integrity PASS (verified) from statistical validity (blocked).
3. The NO-GO should record that external gate/registry/STOP state is UNVERIFIED (external to snapshot).
4. The NO-GO should not imply that correcting the engineering defects (C06-B, guardrails, manifests) makes the statistical case valid — those are necessary but not sufficient.

**No new fundamental statistical defect was found** beyond those already documented. The NO-GO is not too broad — no narrower claim is already supported by existing evidence without weakening the original confirmatory objective.

---

## 6. Independent Statistical Calculation Reconstruction (Part IV)

All calculations are deterministic analytical formulas (no RNG, no simulation — permitted under restrictions).

### 6.1 Framework (per CLAIM-D2)

One-sided undercoverage test: `H₀: c ≤ l − δ` vs `H₁: c > l − δ`. Reject H₀ when `ĉ > (l − δ) + z_{1−α_cell}·SE₀`, where `SE₀ = √((l−δ)(1−l+δ)/N)`. Power at `c = l`: `Φ((δ − z_{1−α_cell}·SE₀)/SE₁) = 0.90` → `δ = z_{1−α_cell}·SE₀(δ) + z_{0.90}·SE₁`, `SE₁ = √(l(1−l)/N)`. Solved by fixed-point iteration. Constants: `z_{0.95} = 1.644854`, `z_{0.90} = 1.281552`.

### 6.2 Part A — Per-cell margins at N=10,000 (α_cell=0.05, power=0.90)

Independently recalculated:

| Level l | SE₁ | Band half-width (1.96·SE₁) | Required δ | δ > band? | Brief value | Match? |
|---------|-----|---------------------------|------------|-----------|-------------|--------|
| 0.90 | 0.003000 | 0.005880 | **0.008970** | Yes (1.53×) | 0.008970 | ✓ |
| 0.95 | 0.002179 | 0.004272 | **0.006594** | Yes (1.54×) | 0.006594 | ✓ |
| 0.99 | 0.000995 | 0.001950 | **0.003149** | Yes (1.61×) | 0.003149 | ✓ |

All values match the brief exactly. The equivalence margin must exceed the sampling-noise band half-width because claiming equivalence requires more precision than merely "not rejecting."

### 6.3 Part B — Multiplicity-adjusted required N for δ95=0.005

| Evidence-set E_f | α_cell (replication) | z_{1−α_cell} | Required N | N=10,000 sufficient? |
|------------------|----------------------|--------------|------------|----------------------|
| 49 (~148/3) | 0.01844 | ≈2.09 | 22,808 | No |
| 148 (unique pairs) | 0.01061 | ≈2.28 | 25,894 | No |
| 188 (proposed APPLICABLE) | 0.00942 | ≈2.36 | 26,553 | No |
| 275 (working applicable) | 0.00778 | ≈2.44 | 27,610 | No |

(Minor differences from brief's 22,863/25,616/26,678/27,898 are due to z-table precision; all ≫ 10,000. Conclusion unchanged.)

### 6.4 Part C — Required N for α_cell=0.05, power=0.90 (no multiplicity)

| Level l | δ=0.005 | δ=0.008 | δ=0.010 |
|---------|---------|---------|---------|
| 0.90 | 31,591 | 12,516 | 8,085 |
| 0.95 | 17,124 | 6,885 | 4,489 |
| 0.99 | 4,289 | 1,873 | 1,281 |

Matches brief (31,592 / 17,125 / 4,289). All per-cell calculations verified.

### 6.5 Verification Conclusions

- Correct hypothesis direction (one-sided undercoverage) ✓
- Correct null and alternative variances ✓
- Correctly distinguishes nominal coverage and confidence level ✓
- Exact binomial / justified normal approximation ✓
- Controls family-level α via Holm across 3 families ✓
- Calculates per-cell power; joint power addressed separately (§7) ✓
- Holm correctly applied (not fixed alpha threshold) ✓
- Margins δ90/δ95/δ99 correctly NOT selected (owner decision) ✓

---

## 7. Marginal vs Joint Power Analysis

### 7.1 Key Distinction

Marginal 90% power (one witness passes Series A) does **not** imply 90% joint power (same witness passes both A and B).

### 7.2 Probability Bounds

Let `p_A = P(witness passes Series A)` and `p_B = P(witness passes Series B)`.

| Scenario | Same witness passes both A and B |
|----------|----------------------------------|
| Independent A/B, p_A = p_B = 0.90 | 0.90 × 0.90 = **0.81** (81%) |
| Perfectly correlated A/B | 0.90 (90%) |
| Partially correlated (ρ) | Between 81% and 90% |

### 7.3 Multiple Candidate Witnesses

For `m` candidate witnesses in family `f`, at least one passes both A and B:
- Independent witnesses: `1 − (1 − p_A·p_B)^m`
- With p_A = p_B = 0.90, m = 5: `1 − (1 − 0.81)^5 ≈ 0.999`
- But this is **selection-biased** — examining more witnesses inflates false-acceptance probability

### 7.4 All Required Families

For all 3 families to satisfy CLAIM-D4 simultaneously (independent families): `(p_joint)^3`. With p_joint = 0.81: `0.81³ ≈ 0.53` (53%).

### 7.5 Required Pre-registration and Selection-Control Rules

1. Pre-specify the witness set per family (no post-hoc selection)
2. Control within-family false-acceptance via `α_cell` (Holm or replication-adjusted)
3. Do not count β variants as independent witnesses without mathematical justification
4. Fail-closed on A/B conflicts — no tie-breaking
5. Report marginal and joint power separately
6. The same-witness identity must be fixed before seeing results

**CLAIM-D4 is not weakened.** The same-witness intersection rule `∀ f : P_Af ∩ P_Bf ≠ ∅` is preserved.

---

## 8. Consolidated Findings Register

| ID | Workstream | Severity | Source | Claim Challenged | Primary Evidence | Finding | Consequence | Correction | Blocks Owner Approval? | Blocks Confirmatory Execution? |
|----|-----------|----------|--------|------------------|------------------|---------|-------------|------------|----------------------|-------------------------------|
| F-01 | Stage 1.5 | Resolved | V2 source manifest | 7/8 manifest hashes wrong | `SOURCE_PROVENANCE_AUDIT.md` | V2 manifest had 7/8 wrong hashes; corrected in new candidate | Fixed in Stage 1.5; frozen V2 remains historically broken | None (historical) | No | No |
| F-02 | Stage 1.5 | Resolved | `_manifest_hash` orphan | Orphan hash in V2 runtime pin manifest | `verify_package.py` | `_manifest_hash = c2a053c4...` independently recomputed | Corrected in new candidate | None (historical) | No | No |
| F-03 | Statistical NO-GO | Medium | `STATISTICAL_FINDINGS_REGISTER.md` F-03 | `AC-N1` `hac_fixed_lag` in frozen eligible set | Primary Validation A/B JSONs | AC-N1 fails primary A (0.0567) and B (0.0546), both `pass_primary=False` | Owner decision required; not silently included | Documented; no silent edit | Yes | Yes |
| F-04 | Governance | Medium | `STATISTICAL_FINDINGS_REGISTER.md` F-04 | 153 rows still eligible | Primary source RC2 map | 153 cannot be reproduced; 148 verified canonical | 153 treated as unverified legacy | Accept 148; document 153 as unverified | Yes | Yes |
| F-05 | Statistical NO-GO | Medium | `STAGE1_REAUDIT_ERRATA.md` §9.1 | 18/22 A/B disagreements | Primary Validation A/B JSONs | 18 `pass_primary` + 22 `size_valid` disagreements independently reproduced | Owner decision required; no tie-break applied | Fail-closed on conflict | Yes | Yes |
| F-06 | Statistical NO-GO | Medium | `PROSPECTIVE_METHOD_CORRECTIONS.md` §1 | Null-rejection → studentized bootstrap-t transfer | `AC-N12` has `subsampling_regression`, not `subsampling_studentized` | Transfer unestablished; properly flagged | Requires new preregistration | Prospective protocol | Yes | Yes |
| F-07 | Stage 1.5 | Resolved | `STAGE1_REAUDIT_ERRATA.md` §9 | `disposition_source` DQ-1 authority | `candidate_task_manifest.json` | All 278 records corrected to proposal-only | DQ-1 remains open | Harmonize `beta1`/`beta1_true`; certify hash | Yes | Yes |
| F-08 | Runtime | Low | `STATISTICAL_FINDINGS_REGISTER.md` F-08 | `BLOCKER_REPORTING` absent from `ac11_common.py` | `guardrails.py` (diagnostic-only) | Represented in diagnostic guardrails, not executable | Not acceptance-bearing | Document as non-authorizing | No | No |
| F-09 | Runtime | Medium | `STATISTICAL_FINDINGS_REGISTER.md` F-09 | `stop_invalid_fraction_max=None` unused | `ac11_runner_common.py:453` | Diagnostic `enforce_invalid_fraction_stop()` exists but not wired into frozen runner | Invalid-fraction stop not enforced at runtime | Wire into runner fail-closed gate | Yes | Yes |
| F-10 | Statistical NO-GO | High | `PROSPECTIVE_METHOD_CORRECTIONS.md` §1 | Andrews bandwidth valid | `stats_ac.py:202-243` | Extra square on `alpha_hat`; shared rep-0 lag; raw residuals; `x` unused | Defective, non-validated | Prospective correction + new preregistration | Yes | Yes |
| F-11 | Statistical NO-GO | High | `PROSPECTIVE_METHOD_CORRECTIONS.md` §1 | Prewhitening valid | `stats_ac.py:1307-1352` | Pooled φ + double-counted `(1−φ)²` recoloring | Defective, non-validated | Per-rep φ; correct intercept/slope variance | Yes | Yes |
| F-12 | Statistical NO-GO | High | `STAGE1_REAUDIT_ERRATA.md` §9.5 | DWB Shao correspondence | `docs/INDEPENDENT_QUANT_ANALYSIS_EVIDENCE.md` | Null-vs-CI distinction; pooled ρ + global divisor | Realized validity unknown (forbidden to test) | Matched kernel; uncoupled null path | Yes | Yes |
| F-13 | Statistical NO-GO | High | `PROSPECTIVE_METHOD_CORRECTIONS.md` §1 | Block-wild preserves covariance | Algebraic proof | Independent per-time multipliers annihilate serial covariance | Degenerates to iid wild | Block-level multiplier fix | Yes | Yes |
| F-14 | Statistical NO-GO | Medium | `STAGE1_REAUDIT_ERRATA.md` §9.6 | Finite-B idealized claims | `BOOTSTRAP_FINITE_B_ANALYSIS.md` | Idealized `p_eff`/`ΔC` limits bounded; real magnitude unknown | Real bootstrap-t magnitude unverified (restricted computation) | Characterize analytically; allow for in protocol | Yes | Yes |
| F-15 | Statistical NO-GO | Medium | `STAGE1_REAUDIT_ERRATA.md` §9.3 | `AC-N11` n=300 vs 2n=600 | `dgp_ac.py:224-241` | Static fact separated from unestablished coverage impact | Owner decision required | Exclude N11 from acceptance family pending redesign | Yes | Yes |
| F-16 | Statistical NO-GO | Medium | `STAGE1_REAUDIT_ERRATA.md` §9.4 | MC band = equivalence | Frozen prereg §10 | Non-rejection only; not equivalence | Descriptive-only | Owner-approved equivalence test/margin | Yes | Yes |
| F-17 | Statistical NO-GO | Medium | `STATISTICAL_FINDINGS_REGISTER.md` F-17 | Family/cell/series conflation | `evaluate_series_pair()` | Blocks when `interpretation` not supplied | Fail-closed correct | Owner selects A/B interpretation | Yes | Yes |
| F-18 | Statistical NO-GO | Resolved | `STAGE1_REAUDIT_ERRATA.md` §9.7 | Holm controls false acceptance | Frozen prereg §10 | Correctly documented as inapplicable to CI-coverage acceptance | None | None | No | No |
| F-19 | Stage 1.5 | Resolved | `STATISTICAL_FINDINGS_REGISTER.md` F-19 | `beta1` vs `beta1_true` schema | `candidate_task_manifest.json` | Honestly `NOT CERTIFIABLE`; semantic hash matches | Manifest not certified until owner approval | Harmonize schema; certify content+semantic hash | Yes | Yes |
| F-20 | Statistical NO-GO | Low | `STATISTICAL_FINDINGS_REGISTER.md` F-20 | C06-B SE ~26× | `c06_feasible_variants_dev_corrected.py:247` | Ratio is 1.25980685, not ×26; I01 helper fixed | C06-B remains dev-only/unverified | Do not promote; require new evidence | Yes | Yes |
| NF-NEW-01 | Documentation | Low | `STATISTICAL_FINDINGS_REGISTER.md` lines 12, 28 | Stale pre-Stage-1.5 wording | Superseded by errata | F-20 still reads "26×"; F-04 lacks 278 vs 65/188 clarification | No impact on decisions | Add cross-reference in next erratum sweep | No | No |
| NF-NEW-02 | Runtime | Low | `remediation/guardrails.py:86,102,141` | `bool` not rejected in secondary helpers | Source inspection | `isinstance(x, int)` accepts `bool` (subclass of int) | Only matters if reused as production code | Reject `bool` before production integration | No | No (unless reused) |

### Finding statuses:
- **Verified correct:** F-01, F-02, F-18
- **Confirmed defect:** F-03 through F-20 (statistical/runtime defects documented)
- **Previously identified and correctly handled:** F-01, F-02, F-07, F-18, F-19
- **Newly discovered omission:** NF-NEW-01, NF-NEW-02
- **Unresolved (by design):** Owner decisions D1–D4, DQ-1–DQ3, external gate state

---

## 9. Separate Verdicts

### A. Consolidated Owner Decision Brief

**`CONDITIONAL PASS — SPECIFIC CORRECTIONS REQUIRED`**

The brief correctly preserves all owner-confirmed decisions (CLAIM-D1–D4), correctly formalizes the inferential framework, and correctly identifies all open governance questions. No formalization exceeds owner approval. Corrections required: harmonize `beta1`/`beta1_true` schema (F-19), certify manifest hash, accept 148 as verified canonical (GOV-DQ4), formalize M-13 erratum (GOV-DQ5), wire invalid-fraction stop into runner (F-09).

### B. Stage 1.5 Publication Verification

**`PASS — PUBLICATION INTEGRITY VERIFIED`**

51/51 SHA256SUMS entries verified against raw Git blob bytes; git chain verified; preregistration SHA exact match; all 8 corrected_candidate modules byte-identical to Stage 8 V2; no files silently excluded/altered; working-tree matches blobs.

### C. Stage 1.5 Statistical NO-GO Reassessment

**`NO-GO CONFIRMED WITH MATERIAL CORRECTIONS`**

The NO-GO is correct but incomplete: it should explicitly state N=10,000 insufficiency for defensible margins with multiplicity, distinguish publication-integrity PASS from statistical validity, and record external gate state as UNVERIFIED. No narrower claim is supported by existing evidence.

### D. Combined Project Recommendation

**`OWNER REVIEW AFTER SPECIFIC CORRECTIONS`**

Ready for owner review of the consolidated package. Not ready for confirmatory execution. All governance preconditions unmet (Research Status PAUSED, STOP present, `can_run_confirmatory` NOT ALLOW, critic signoff PENDING).

---

## 10. Owner Decisions Remaining

### Statistical claim decisions (owner-confirmed direction, margins open)

1. **CLAIM-D2 margins:** δ90, δ95, δ99 selection via Part V analytical framework (candidates supplied, not chosen)
2. **CLAIM-D2 N/budget:** N=10,000 insufficient for defensible margins with multiplicity; increase to ≈23,000–28,000 or accept larger δ

### Governance decisions (all OPEN)

3. **GOV-DQ1:** Approve 5-layer manifest architecture and exact serialized bytes/hash
4. **GOV-DQ2:** Approve multiplicity denominator rule (148-pair basis, Holm across 3 families)
5. **GOV-DQ3:** Confirm REPORT_ONLY/METHOD_INAPPLICABLE exclusion; formalize BLOCKER_REPORTING?
6. **GOV-DQ4:** Accept 148 as verified canonical; 153 as unverified legacy
7. **GOV-DQ5:** Approve formal append-only erratum to M-04 record

### Historical execution identities (owner decision or technical correction)

8. **OD-1:** Select canonical runner (or reject all — none fully admissible)
9. **OD-2:** Select canonical RC2 manifest
10. **OD-3:** Select/establish authoritative release lock
11. **OD-4:** Resolve seed formula (retain frozen 3-arg or approve amendment)
12. **OD-5:** Implement `verify_release_lock()` call in `main()`

**Owner decisions separated from technical remediation:** Items 1–7 are owner decisions; items 8–12 require owner selection plus technical implementation.

---

## 11. Validation State

| Control | Exact Current Value | Source | Changed? |
|---------|--------------------|--------|----------|
| Research Status | PAUSED | `exploratory_only_state.json` | No |
| STOP file | `STOP` (unmodified) | Direct read | No |
| `can_run_confirmatory` | NOT ALLOW | `exploratory_only_state.json` | No |
| `confirmatory_status` | BLOCKED | `exploratory_only_state.json` | No |
| Critic signoff | PENDING (not APPROVED) | LEGACY-D9 | No |
| Experiment Gate verdict | BLOCK | `experiment_gate.py` logic | No |
| HoldoutGuard / protected holdout | Closed; not accessed | Project constraint | No |
| Confirmatory execution authorized | NO | All LEGACY-D8 preconditions unmet | No |
| Protected seeds accessed | NO | Read only as protocol identifiers | No |

**No governance state was changed.**

---

## 12. Forbidden Computations Confirmed Not Performed

- No repository file modified, amended, committed, or pushed.
- No change to frozen preregistration, historical Validation A/B JSONs, governance, DQ, STOP, or execution state.
- AC-11 confirmatory runner and `main()` were **not** executed.
- Series A and Series B were **not** executed or re-run.
- No Monte Carlo coverage, Type-I error, or power simulation was run.
- Protected confirmatory seeds (`555774268`, `2026112704`, `2026112703`) were **not** used in any RNG or computation (only verified as rejected by fail-closed guard checks).
- No paper, demo, or live orders were executed.

---

## 13. Evidence Index Summary

All material claims are indexed in `SOURCE_EVIDENCE_INDEX.md` with exact file paths, Git commit/blob SHAs, source SHA-256 values, and pinned GitHub URLs. The complete file inventory with hashes is in `FILE_MANIFEST.csv` and `SHA256SUMS.txt`.

**Publication note:** This reassessment was prepared read-only. Publication to GitHub `main` follows Part XVII (isolated worktree on `origin/main`, new files only, fast-forward push, no modification of existing files).
