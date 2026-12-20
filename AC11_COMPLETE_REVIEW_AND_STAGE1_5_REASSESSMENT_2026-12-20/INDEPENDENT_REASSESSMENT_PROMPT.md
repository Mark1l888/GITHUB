# Independent Reassessment Prompt

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Repository:** `https://github.com/Mark1l888/GITHUB`  
**Stage 1.5 branch:** `ac11-stage1-statistical-remediation-2026-12-19`  
**Stage 1.5 final commit:** `777f89005b00453673fa4af6bf0b40a06c42770a`  
**Date:** 2026-12-20

---

## 1. Objective

Independently re-audit the AC-11 Consolidated Owner Decision & Validation Protocol Brief and the Stage 1.5 Publication Verification and Statistical NO-GO Reassessment. The previous independent critic's output is an input to examine, **not** an authority to defend. Actively seek weaknesses outside previously reported findings.

**Do not start confirmatory validation.** This prompt is for static analysis, deterministic calculation, and Git object verification only.

---

## 2. Required Restrictions (Read-Only)

The following are **prohibited**:
- Execute the AC-11 confirmatory runner or `main()`
- Run Series A or Series B
- Execute Monte Carlo coverage, Type-I error, or power simulations
- Access protected seeds: `555774268`, `2026112704`, `2026112703` (except as protocol identifiers in text)
- Modify historical preregistration, frozen candidate code, task dispositions, DQ statuses
- Change Research Status, STOP, Experiment Gate, HoldoutGuard, or `can_run_confirmatory`
- Append or sign owner decisions
- Force-push, reset, or rewrite remote history
- Modify existing repository files

The following are **permitted**:
- Static source inspection
- Reading existing reports and logs
- Git history and object verification
- Exact hash calculations (SHA-256)
- Deterministic identity reconstruction
- Analytical formulas and deterministic calculations without RNG
- Running existing deterministic unit tests that do not trigger protected computations
- Creating new review package files
- Verifying actual remote GitHub state

---

## 3. Exact Source Identities

| Artifact | Path | Commit/Branch | SHA-256 |
|----------|------|---------------|---------|
| Consolidated Owner Decision Brief | `AC11_CONSOLIDATED_OWNER_DECISION_VALIDATION_PROTOCOL_BRIEF.md` | Local (not in git) | `F2CE2D19…C899A` |
| Stage 1.5 package | `AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/` | `777f89005b00453673fa4af6bf0b40a06c42770a` | (see SHA256SUMS.txt) |
| Frozen preregistration | `docs/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `777f8900…` | `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` |
| SHA256SUMS.txt | `SHA256SUMS.txt` | `777f8900…` | (51 entries, all verified) |
| Owner Decisions Log (ratified) | `governance/AC11_OWNER_DECISIONS_LOG.md` | (final review copy) | `B6E4713D…` |
| M-13 erratum draft | `documents/AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` | (final review copy) | `B341EF6A…` |
| CI-coverage critic report | `SOURCE_EVIDENCE/critic_material/AC11_CI_COVERAGE_INDEPENDENT_CRITIC_20261215.md` | Local | — |
| Governance critic verdict | `SOURCE_EVIDENCE/critic_material/AC11_INDEPENDENT_CRITIC_VERDICT_20261215.md` | Local | — |

---

## 4. Reassessment Checklist

### 4.1 Consolidated Brief Audit (CLAIM-D1–D4)
- [ ] Verify owner-confirmed decisions are preserved, not attributed beyond approval
- [ ] Verify inferential validity formalization (one-sided undercoverage, asymmetric)
- [ ] Verify undercoverage separated from overcoverage and efficiency
- [ ] Verify DGP domain without retrospective outcome selection
- [ ] Verify same-witness A/B intersection rule `∀ f : P_Af ∩ P_Bf ≠ ∅`
- [ ] Verify dependent β variants not counted as independent evidence
- [ ] Identify any formalization exceeding owner approval

### 4.2 GOV-DQ1–DQ5
- [ ] Reconstruct 278/275/211/188/64/23/3/148/153 counts from primary JSONs
- [ ] Audit `beta1` vs `beta1_true` mismatch; `task_manifest_hash = NOT CERTIFIABLE`
- [ ] Distinguish raw identities, proposed classifications, owner-approved dispositions, evidence units, multiplicity denominator
- [ ] Reconstruct multiplicity denominator; test against approved task identity, DGP scope, method applicability, evidence-unit identity, 3 CI levels, same-witness rule, β dependence
- [ ] Verify REPORT_ONLY and METHOD_INAPPLICABLE classifications
- [ ] Identify the 5 discrepancies between 148 and 153 (or prove unresolvable)
- [ ] Determine whether ratified owner log records valid M-13 erratum approval (compare draft, log, hashes, scope)

### 4.3 OD-1–OD-5 and Execution Governance
- [ ] Verify all 5 historical decisions and implementation consequences
- [ ] Determine whether runner/manifest/Release Lock/seed formula/runtime enforcement issues are real blockers, provenance gaps, documentation gaps, or resolved
- [ ] Verify current STOP, Research Status, Experiment Gate, `can_run_confirmatory`
- [ ] Confirm historical conditional authorization is NOT current execution permission

### 4.4 Stage 1.5 Publication Integrity
- [ ] Verify current remote branch refs (`git ls-remote`)
- [ ] Verify exact Stage 1.5 feature branch HEAD
- [ ] Verify commit chain and parent relationships
- [ ] Verify final two-file publication diff
- [ ] Verify main branch identity and whether it changed
- [ ] Verify exact blobs of every file in Stage 1.5 package
- [ ] Verify SHA256SUMS entry count (51) and every hash against actual bytes
- [ ] Verify manifest self-exclusion and canonicalization
- [ ] Verify consistency between Git blob hashes, worktree bytes, and package files
- [ ] Verify 51/51 checksums still correct
- [ ] Verify package verifier performs all claimed checks
- [ ] Verify `NOT CERTIFIABLE` result accurately interpreted
- [ ] Verify 72 tests are unique and what they do not prove
- [ ] Verify frozen candidate code byte-identical to claimed release
- [ ] Verify frozen preregistration identity correct
- [ ] Verify no file silently excluded, altered, or replaced

### 4.5 Runtime Integrity
- [ ] Identify pinned vs unpinned modules
- [ ] Check import substitution, path shadowing, unpinned config, mutable runtime state
- [ ] Check resume/checkpoint identity changes, incomplete seed binding
- [ ] Check task manifest loading inconsistencies
- [ ] Check tested vs executed code disagreement
- [ ] Check TOCTOU risks, gate bypasses, tests mocking enforcement
- [ ] Report only demonstrated vulnerabilities

### 4.6 Statistical NO-GO
- [ ] Verify CI-coverage scope accurately identified
- [ ] Verify Validation A/B claims establish Type-I error and power
- [ ] Verify original confirmatory objective preserved
- [ ] Verify AC-N12 at n=300 as finite-sample blocker
- [ ] Verify C06, C06-B, C08, C01, F-CH descriptions accurate
- [ ] Verify no dev candidate presented as validated
- [ ] Verify no method incorrectly classified as deployable
- [ ] Verify mathematical basis for proposed corrections (bootstrap-t, subsampling, HAC, prewhitening, wild bootstrap, DWB, Andrews)
- [ ] Verify fixed MC band not used as equivalence test
- [ ] Verify overcoverage interpreted correctly
- [ ] Verify finite-B uncertainty and quantile conventions
- [ ] Seek: fundamental defect missed, false validation claim, unaddressed multiplicity, invalid power calculation, hidden dependency, A/B flaw, manifest inconsistency, estimand mismatch, runtime/provenance issue, prospective protocol insufficiency
- [ ] Identify any narrower claim supported by existing evidence

### 4.7 Statistical Calculations
- [ ] Recalculate δ90, δ95, δ99 at N=10,000
- [ ] Recalculate required N for δ95=0.005 with multiplicity
- [ ] Verify hypothesis direction, null/alternative variances
- [ ] Verify Holm applied correctly
- [ ] Show marginal vs joint power calculations
- [ ] Do NOT select δ90/δ95/δ99 (owner decision)

---

## 5. Output Requirements

Produce:
1. Consolidated findings register (unique IDs, severity, source, evidence, consequence, correction)
2. Separate verdicts (brief, publication, NO-GO, overall)
3. Owner decisions remaining (separated from technical remediation)
4. Validation state (Research Status, STOP, Gate, `can_run_confirmatory`, critic signoff)
5. Corrected statistical/governance recommendations (clearly distinguished from owner decisions)

---

## 6. Reference Documents

- Consolidated brief: `AC11_CONSOLIDATED_OWNER_DECISION_VALIDATION_PROTOCOL_BRIEF.md`
- Stage 1.5 report: `SOURCE_EVIDENCE/stage1_5_package/STAGE1_5_REMEDIATION_REPORT.md`
- CI-coverage critic: `SOURCE_EVIDENCE/critic_material/AC11_CI_COVERAGE_INDEPENDENT_CRITIC_20261215.md`
- Governance critic: `SOURCE_EVIDENCE/critic_material/AC11_INDEPENDENT_CRITIC_VERDICT_20261215.md`
- External critic reconciliation: `SOURCE_EVIDENCE/governance/AC11_EXTERNAL_CRITIC_REPORT_RECONCILIATION.md`
- M-13 erratum draft: `SOURCE_EVIDENCE/governance/AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md`
- 148-vs-153 reconciliation: `SOURCE_EVIDENCE/governance/AC11_D10_153_VS_148_RECONCILIATION.md`
- Owner Decisions Log: `SOURCE_EVIDENCE/governance/AC11_OWNER_DECISIONS_LOG.md`

---

## 7. Verification Artifacts to Produce

- `FILE_MANIFEST.csv` — every file with source path, size, source SHA-256, destination, provenance
- `SHA256SUMS.txt` — hash of every package file (self-excluded)
- `PUBLICATION_VERIFICATION.md` — Git commit, tree, parent, branch, remote verification

---

**End of prompt.** An independent critic should reproduce every verification using only primary evidence and deterministic methods, without accessing protected computation or modifying any historical record.
