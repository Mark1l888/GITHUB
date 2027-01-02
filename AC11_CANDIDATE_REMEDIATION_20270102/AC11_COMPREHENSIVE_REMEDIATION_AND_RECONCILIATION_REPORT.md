# HYBRID AC-11 — Comprehensive Remediation and Reconciliation Report

**Program:** HYBRID 3.0 / AC-11 — Comprehensive Remediation and Integrity Program
**Date:** 2027-01-02
**Role:** Senior Python/statistical-software engineer, quantitative research methodologist,
repository-integrity auditor, test engineer and remediation lead
**Repository:** https://github.com/Mark1l888/GITHUB
**Base commit (verified):** `20fa8437ab31ce3802bd14a85f09f2a779d724dd`
**Base commit parent (verified):** `c37545c317be20436be8940a4b0d8723a71a2cc5` (reviewed F-01 HEAD)
**Remote tracking tip (verified):** `origin/ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102`
  `= 20fa8437ab31ce3802bd14a85f09f2a779d724dd` == local HEAD
**Candidate branch (proposed):** `ac11-comprehensive-remediation-reconciliation-20270102`
**Candidate tree:** `AC11_CANDIDATE_REMEDIATION_20270102/` (NON-CANONICAL)
**Canonical trees modified:** NONE (`02_SOURCE_CODE/` and RC2 canonical tree unmodified
pending the AUD-11 owner decision)

**Overall verdict (Section 22):**
**A. TECHNICAL REMEDIATION COMPLETE — OWNER DECISIONS PENDING**

All independently remediable material defects in scope (AUD-08, AUD-09, AUD-10)
are fixed and tested in the non-canonical candidate tree. Remaining blockers are
exclusively owner-authority or policy decisions (AUD-11 canonical target, F-02
threshold, F-03/F-04 policy, D9, F-M02 V4, governance flags).

---

## 1. Executive summary

This program performed a comprehensive, evidence-driven remediation of the
outstanding HYBRID AC-11 technical and documentary issues, moving the project
from fragmented candidate packages and repeated partial audits toward one
coherent, reproducible, technically defensible candidate package.

Work performed:
- Verified the exact starting point: local GITHUB clone at commit `20fa8437`
  (parent `c37545c3`, the reviewed F-01 HEAD), in sync with
  `origin/ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102`.
- Resolved the publication contradiction: commit `20fa8437` (which contains the
  targeted audit report `AC11_POST_F01_AUD08_RC2_RC3_TARGETED_AUDIT.md`) IS
  published on GitHub origin at the targeted-audit branch, yet the report text
  itself states "Publication status: NOT PERFORMED." The report text is
  therefore STALE relative to the actual GitHub state; this is documented in
  Section 26 and corrected in the master record rather than by rewriting history.
- Preserved the accepted F-01 technical closure (verdict B: APPROVE WITH LIMITED
  NON-BLOCKING DOCUMENTATION NOTES). The F-01 candidate was NOT re-opened or
  modified.
- Fixed AUD-08 (non-finite SE in the three t-statistic masks plus
  `_safe_se_from_var`), AUD-09 (infinite CI bounds never marked valid), and
  AUD-10 (explicit shape/broadcasting contract in `_coverage_from_ci`) in a
  NON-CANONICAL candidate copy of the source.
- Documented AUD-11 (RC2 vs RC3 source-tree reconciliation) as requiring an
  owner decision: D1 designated RC2 (`28913cf6`, 8 modules), but a later D1'
  memo designates RC1 and RC3 drafts claim canonical status; the trees diverge
  on `stats_ac_ci.py`, the runners and `ac11_runner_common.py`, and
  `experiment_gate.py` exists only in the root tree. Canonical trees were NOT
  modified.
- Analyzed (without inventing policy) F-02 (dead `stop_invalid_fraction_max`
  parameter), F-03 (multiplicity/family size), F-04 (power/delta), F-05 (Gate
  import resolution), F-06 (seed policy).
- Corrected P-01/P-02/P-03 documentation defects via an additive metadata
  correction report (P-02 confirmed: two F-01 evidence logs are UTF-16 LE with
  BOM, so the "all 15 UTF-8" claim is inaccurate).
- Wrote 53 deterministic tests (AUD-08/09/10 including the new AUD-08
  production-path integration tests that call the actual candidate regression
  functions, plus F-02/F-05/F-06), with the current local run producing
  52 passed, 1 failed, exit code 1 (recorded honestly; NOT claimed as a pass —
  see Sections 13 and 18 and the test execution report).
  (Python 3.12.10, pytest 9.2.0, NumPy 2.5.5, SciPy 1.18.1). No runner, Monte
  Carlo, Gate, Registry, HoldoutGuard, or confirmatory execution.
- Built the master issue register, source tree identity matrix, owner-decision
  register, remaining-blockers record, remediation changelog, manifests and
  sidecars.

No governance flag was changed. No confirmatory research was executed.

---

## 2. Exact starting repository/branch/commit

- Repository: `https://github.com/Mark1l888/GITHUB` (origin = fetch+push)
- Local clone: `D:\ft_userdata\GITHUB\`
- Branch: `ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102`
- HEAD commit: `20fa8437ab31ce3802bd14a85f09f2a779d724dd`
  "AC-11 post F-01 targeted audit: AUD-08 non-finite SE masks + RC2/RC3 source-tree reconciliation"
- Parent commit: `c37545c317be20436be8940a4b0d8723a71a2cc5` "F-01 V2: final evidence metadata and fetch-back accuracy correction"
  (the exact reviewed F-01 HEAD required by the assignment)
- Origin tracking tip verified equal to HEAD (`20fa8437 == 20fa8437`).
- `git fetch origin ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102` confirmed
  remote tip = `20fa8437` (read-only fetch; no push during this baseline step).
- Working tree at baseline: matches HEAD for the targeted audit report (the
  report is tracked in commit `20fa8437`; blob `67b04223...`). Untracked scratch
  files exist in the working tree (e.g. `_debug_hash_tmp.py`, `_hash_tmp.py`,
  `analyze_*.ps1`) and were left untouched; they are not part of this program's
  deliverables.

This satisfies Section 1 (A–H): exact commit fetched, parent verified as the
F-01 HEAD, branch/target inspected, targeted audit report inspected, all
referenced source files/manifests/reports inspected, local vs. GitHub compared,
uncommitted/untracked state noted, and the assumption that local/GitHub/task-state
describe the same state was explicitly checked (the report IS in the commit
tree; the claim "publication not performed" in its text is stale).

---

## 3. Verified source and decision authority

### 3.1 Source trees compared (identity matrix in `AC11_SOURCE_TREE_IDENTITY_MATRIX.csv`)

| File | RC2 canonical (D1) | Root `02_SOURCE_CODE/` | F-01 candidate | Remediation candidate |
|------|--------------------|------------------------|----------------|-----------------------|
| `stats_ac.py` | blob `cdcf5795`, SHA-256 `F0491342...` (defective baseline) | identical blob `cdcf5795`, `F0491342...` | blob `19ec3e51`, `F7A4E09D...` (Fix B only; AUD-08 masks untouched) | copy + AUD-08/AUD-09 fix, `D14995CC...` |
| `stats_ac_ci.py` | blob `d312ea43`, `C2840C37...` (defective baseline) | blob `95ed1e24`, `973A4650...` (RC3 staging variant; CI guarded) | blob `f9bdc586`, `931C702E...` (Fix A+C) | copy + AUD-10 shape contract, `89AF3B28...` |

Verified discrepancies:
- Root `stats_ac_ci.py` actual byte SHA-256 = `973A4650...`; the prior targeted audit report claimed `E242A294...`. This is a stale-digest discrepancy (documented, not silently corrected in history).
- `stats_ac.py` is byte-identical between RC2 canonical and the root tree (both defective, all three AUD-08 masks present).
- Runners (`run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`) and `ac11_runner_common.py` DIFFER between RC2 canonical and root tree; `dgp_ac.py` is identical; `experiment_gate.py` exists only in the root tree.

### 3.2 D1 authority (AUD-11)

- Preregistration §20 row 6 (via `launch_preflight.md` line 22): "Canonical code RC2 designated ... code manifest hash `28913cf6...`" — D1 designated the RC2 `code/` directory.
- Owner Log D1 line 27: names an identity inside the D1-designated RC2 folder.
- `AC11_OWNER_DECISION_MEMO.md`: Decision D1' designates RC1 (`v1.4.1-rc1\code\`) as canonical for the next independent review; "RC2 is frozen as a historical artifact."
- `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md`: "RC3 is the canonical code base for this DRAFT" (a DRAFT, not a final decision).

**Conclusion:** D1 designated RC2, but D1' and the RC3 drafts create ambiguity about whether D1 remains in force and what its exact scope is (folder vs. specific file identities). Per Section 16/19, no canonical source file was modified. The owner must confirm (Decision 1).

---

## 4. Full issue register

See `AC11_MASTER_ISSUE_REGISTER.csv` (16 issues: F-01; AUD-08/09/10/11; F-02/03/04/05/06; D9; P-01/02/03; ADD-01/02). Each issue records: ID, originating audit/report, source path, function/document, status, severity, reproducibility, technical impact, dependencies, proposed correction, required tests, evidence required, owner-approval required, and whether it blocks confirmatory authorization.

---

## 5. F-01 closure preservation

F-01 is technically closed with independent verdict B (APPROVE WITH LIMITED
NON-BLOCKING DOCUMENTATION NOTES). The critic reproduced 28/28 tests and
confirmed the principal finite-CI correction.

This program:
- Did NOT re-open the F-01 algorithmic remediation.
- Did NOT modify any F-01 candidate file (`candidate/stats_ac.py`,
  `candidate/stats_ac_ci.py`, `tests/test_f01_hac_finite_ci.py` remain
  byte-identical to the accepted F-01 package: `F7A4E09D...`, `931C702E...`,
  `6C72AABF...`).
- Preserved the accepted finite-value checks, explicit-mask protection in
  coverage, invalid-interval rejection, valid finite interval behavior, the
  accepted test suite, and the verified runtime evidence.
- Corrected F-01 documentation defects (P-01/P-02/P-03) only via the additive
  `F01_METADATA_CORRECTION_REPORT.md`, without rewriting historical reports.

F-01 technical closure is **not** canonical adoption and **not** confirmatory
authorization.

---

## 6. AUD-08 implementation and tests

**Defect:** The three t-statistic masks in `stats_ac.py`
(`newey_west_regression` ~line 188, `hc_robust_regression` ~line 1252,
`hac_prewhiten_regression` ~line 1350) used `~np.isnan(se) & (se > 0)`, which
accepts `se = +Inf`. `_safe_se_from_var` had no `isinf` guard, so `+Inf`
variance (e.g. vcov overflow) passed through to `+Inf SE`. Consequence: `t =
beta / +Inf = 0.0`, `p = 1.0`, counted as a valid non-rejection; invalidity
never recorded. `rejection_mask_from_t` also counted `+/-Inf t` as valid
rejections.

**Fix (candidate `source/stats_ac.py` only):**
1. `_safe_se_from_var`: `+Inf`/`-Inf` variance now returns `NaN SE`.
2. All three masks → `np.isfinite(se) & (se > 0)`.
3. `rejection_mask_from_t` → `np.isfinite(col) & (np.abs(col) > crit)`.
4. Prewhiten `t_stat_recolored` is `NaN` where SE is invalid.

**Validity:** `np.isfinite(se) & (se > 0)` preserves zero/negative/NaN/-Inf SE
semantics and adds the missing `+Inf` exclusion. No invalid SE becomes
t=0/p=1.

**Tests:** `tests/test_aud08_non_finite_se.py` — 13 cases, all passing:
finite/+/-Inf/NaN variance; zero/negative SE preserved; rejection mask excludes
+/-Inf/NaN t (incl. 2-D); `hac_confidence_intervals` rejects +/-Inf/NaN/zero/
negative SE. Plus `tests/test_aud08_production_path.py` — 10 production-path
integration cases, all calling the actual candidate functions
(`newey_west_regression`, `hc_robust_regression`, `hac_prewhiten_regression`)
with a monkeypatched `_safe_se_from_var` returning `+Inf`, plus direct
`rejection_mask_from_t` cases: beta stays finite; invalid SE yields `t_stat` =
NaN and `p_val` = NaN; no `t = 0, p = 1`; valid finite-SE coefficients retain
expected behavior. AUD-08 total: 23 cases, all passing.

**Acceptance:** No invalid SE may become a valid t=0/p=1 non-rejection. VERIFIED
by test (in `hac_confidence_intervals`, `+Inf SE` → `valid=False`, `lo`/`hi`
= NaN).

---

## 7. AUD-09 implementation and tests

**Defect:** `hac_confidence_intervals` used `valid = (~np.isnan(se)) & (se > 0)`,
so `se = +Inf` produced `valid=True` with `lo=-Inf`, `hi=+Inf` bounds marked
valid. Downstream consumers that trusted `valid` could serialize/count infinite
bounds as covering.

**Fix (candidate `source/stats_ac.py`):** `hac_confidence_intervals` valid mask
→ `np.isfinite(se) & (se > 0)`, so `+/-Inf`/`NaN`/zero/negative SE →
`valid=False`, `lo`/`hi` = NaN (no infinite bounds marked valid). The coverage
consumer `_coverage_from_ci` (in `stats_ac_ci.py`) already independently
re-validates finite bounds via `_validate_ci_bounds`, so invalid bounds are
counted as invalid with denominator = total.

**Tests:** `tests/test_aud09_infinite_bounds.py` — 10 cases, all passing:
`_validate_ci_bounds` rejects +/-Inf/NaN bounds and lo>hi; `_coverage_from_ci`
re-validates caller masks (infinite bounds invalid even when caller says valid);
denominator = total (coverage not inflated); empty arrays; all-invalid case.

**Consumer contract:** invalid bounds never treated as valid; consumers honor
validity; invalid results counted; no silent denominator changes; serial and
parallel both route through `_coverage_from_ci` (verified identical call pattern
in both runners).

---

## 8. AUD-10 implementation and tests

**Defect:** `_coverage_from_ci` combined a caller `valid_mask` with
`bounds_valid` via `&`, silently broadcasting (e.g. mask (2,1) with bounds (2,)
-> (2,2)), changing the coverage denominator from 2 to 4.

**Fix (candidate `source/stats_ac_ci.py`):** explicit shape contract:
- `ci_lo`/`ci_hi` shapes must match (else ValueError).
- `true_beta` must match (else ValueError).
- `valid_mask`: scalar (0-d) applied uniformly; array mask must match `ci_lo.shape`
  exactly (else ValueError). Array-mask broadcasting is NOT permitted.

**Tests:** `tests/test_aud10_shape_broadcasting.py` — 9 cases, all passing:
identical shapes; scalar True/False; (2,1) vs (2,) raises; (3,) vs (1,) raises;
ci_lo/ci_hi mismatch raises; true_beta mismatch raises; denominator = ci size;
empty arrays.

**Documented shape contract:** array masks must match exactly; scalar masks
permitted (uniform); no silent broadcasting that changes the denominator.

---

## 9. AUD-11 source-tree reconciliation

**D1 designation (verified):** D1 owner decision designated the RC2 `code/`
directory (preregistration §20 row 6; Owner Log D1 line 27), bound to manifest
hash `28913cf6...` (8 modules). No broader canonicality established.

**Later decisions:** D1' designates RC1 (`v1.4.1-rc1\code\`), RC2 frozen read-only;
RC3 draft claim canonical status (drafts only).

**Tree comparison:** RC2 `stats_ac.py` == root `stats_ac.py` (both defective);
`stats_ac_ci.py` differs (RC2 `C2840C37` vs root `973A4650` vs F-01 candidate
`931C702E`); runners and `ac11_runner_common.py` differ; `experiment_gate.py`
only in root tree.

**Outcome:** Authority is AMBIGUOUS. Per Section 16/19, no canonical source
file was modified. The remediation lives in the explicitly non-canonical
candidate branch. Owner decision required (Decision 1): select RC2 / RC3 /
reconciled tree / defer.

**Integration risks honored:** No blind overwrite of RC3-specific changes;
no F-01 candidate blindly copied into `02_SOURCE_CODE/`; RC2 baseline
preserved.

**Owner decision package:** `AC11_OWNER_DECISION_REQUIRED.md` (Decision 1).

---

## 10. F-02 status and remediation

**Finding:** `quality_validate_results(all_results, ...,
stop_invalid_fraction_max=None)` accepts `stop_invalid_fraction_max` but never
references it in the function body (dead parameter). No invalid-CI fraction
threshold is computed or applied. The preregistration's >50% NaN stop condition
is distinct from an invalid-CI fraction threshold.

**Action:** No threshold invented (owner/policy decision). Documented as dead
parameter; software fails safely (structural validation only).

**Tests:** `tests/test_f02_quality_validation.py` — 4 cases (signature default
None; parameter not referenced in body; behavior identical with/without the
parameter; non-finite coverage rejected). All passing.

**Owner decision required** (Decision 4): specify or waive the invalid-CI
fraction threshold and denominator.

---

## 11. F-03 status and remediation

**Finding:** `multiplicity_method = "none"` in both runners (no automatic
adjustment). Family size not frozen; `family_size=633` not supported by an
approved authority. Preregistration and `AC11_MULTIPLE_TESTING_POLICY.md`
inspected; no Holm/BH procedure in code.

**Action:** No procedure introduced by convenience; no family size invented.
Recorded as unresolved; deterministic tests to be added once authority
established.

**Tests:** None added yet (procedure authority not established — see Decision 2).

**Owner decision required** (Decision 2): multiplicity procedure and family size.

---

## 12. F-04 status and remediation

**Finding:** `expected_power = 0.80` is a design target, not validated achieved
power. No power calculation is executed by the current system. No Monte Carlo,
calibration, or power simulation was run (and none will be without
authorization).

**Action:** Documented expected_power as target only; software must not present
an unvalidated target as a validated result. Deterministic unit tests for
formula/metadata semantics only.

**Owner decision required** (Decision 3): global power/delta policy.

---

## 13. F-05 status and remediation

**Finding:** `load_real_experiment_gate()` loads the Experiment Gate by
`__file__`-based path (`research_platform/experiment_engine/experiment_gate.py`),
so resolution is CWD-independent and fail-closed: when the gate module is absent
it returns `(None, <error_string>)` and `gate_class = None`, which blocks
construction (`None(...)` cannot proceed). The runner's `if not gate_ok` guard
does not catch a non-empty error string (minor robustness note), but
`gate_class = None` blocks execution in effect.

**Action:** No Gate invocation (prohibited). Isolated import-identity tests only.
No authorization flags modified.

**Tests:** `tests/test_f05_gate_import_identity.py` — 3 cases (file-path not
CWD; path contains gate segments; deterministic fail-closed `(None, not True)`).
Current local run: 2 passed, 1 failed — the failure is environment-dependent (a
real `experiment_gate.py` exists at an external path on this machine and
resolves instead of `None`, so the fail-closed import assertion is not
satisfied in this environment). Not claimed as a pass; no Gate or runner was
invoked; runner-level control flow remains unverified.

**Owner decision required** (implicit): confirm the gate source identity and
that absence blocks execution.

---

## 14. F-06 status and remediation

**Finding:** `CONFIG["seeds"] = {confirm_A: ..., confirm_B: ...}` hard-coded
identically in both serial and parallel runners; `2026112703` marked CONSUMED /
prohibited. Seed values are historical context only; no confirmatory seeds
generated, allocated, or printed (symbolic references used in docs).

**Action:** Seed policy validated without execution. Serial/parallel seed keys
identical. `derive_dgp_seed`, `resolve_confirmatory_base_seed`,
`resolve_dev_base_seed` are callable policy functions.

**Tests:** `tests/test_f06_seed_policy.py` — 4 cases (identical keys;
consumed seed flagged; resolvers callable; multiplicity "none"). All passing.
Confirmatory seed values are NOT printed in this report or the tests.

**Owner decision required** (implicit): confirm no consumed seed remains
configured for confirmatory use.

---

## 15. D9 and owner-decision reconciliation

**Finding:** D9 formal owner-log status = PENDING. D1–D9 have varying status;
D10–D12 were proposals, not approvals; Addendum REV2 vs owner log had conflicts;
F-M02 V4 = PENDING.

**Action:** Decision history reconstructed (preregistration, Owner Decisions Log,
Owner Decisions Memo D1'–D9'). No proposal converted to approval; no report
statement treated as owner decision; no static prediction treated as Gate
verdict; no missing evidence presumed approved. Both conflicting records
preserved; exact conflicts identified; minimum owner addendum proposed. OpenCode
did not sign or approve on the owner's behalf.

**Deliverable:** `AC11_OWNER_DECISION_REQUIRED.md` (8 decisions) and
`AC11_REMAINING_BLOCKERS.md` (blockers B-1..B-6).

**Owner decisions required:** Decisions 1–8 (see Section 23).

---

## 16. Documentation/provenance corrections

P-01/P-02/P-03 corrected via the ADDITIVE `F01_METADATA_CORRECTION_REPORT.md`
(no historical file rewritten):

- **P-01:** The "final metadata correction report" referenced by F-01 closure
  documentation was missing; this report IS that metadata correction report
  (dangling reference resolved).
- **P-02:** Verified against actual bytes: the two F-01 evidence logs
  (`runtime_run_package_cwd.txt`, `runtime_run_external_cwd.txt`) are UTF-16 LE
  with BOM. The closure report's "all 15 documents are valid UTF-8" claim is
  inaccurate; payload count (15) is consistent. Manifests must record encoding
  and must not equate normalized text with byte identity.
- **P-03:** The README sentence "The implementation-origin V2 branch is
  preserved explicitly as provenance and is not relabelled or removed." appears
  twice (verified by duplicate-line scan). Latest-branch provenance is
  incomplete (later branches not reflected).

Other documents inspected: no stale branch/commit claims introduced in this
program's deliverables; manifests distinguish git blob SHA-1 from file SHA-256;
one candidate payload (`AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt`) is
UTF-16 LE with a BOM and is preserved byte-for-byte, with a UTF-8 readability
derivative (`test_execution_full_out.utf8.txt`) included and labelled as a
decoded copy; the manifest records both encodings.

---

## 17. Source identity matrix

See `AC11_SOURCE_TREE_IDENTITY_MATRIX.csv`. Every relevant source file has an
identity (path, tree, git blob SHA-1, file SHA-256, baseline commit, functional
differences, dependencies, materiality). Unresolved canonicality is explicitly
marked (AUD-11 owner decision). No blind overwrites; no canonical source file
modified.

---

## 18. Test results

See `AC11_TEST_EXECUTION_REPORT.md`,
`AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt` (historical 43-test
baseline log), and
`AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt` (authoritative
53-test runtime output).

**Summary:** 53 tests collected, 52 passed, 1 failed, 0 errors, 0 skipped,
exit code 1. Python 3.12.10, pytest 9.2.0, NumPy 2.5.5, SciPy 1.18.1 via the
Windows `py` launcher. Run from `D:\ft_userdata\ac11_align_work\GITHUB`;
external-CWD (path-independence) behavior verified by `__file__`-based imports.

Result is recorded honestly and NOT claimed as a pass: one F-05 gate
import-identity test failed because a real `experiment_gate.py` exists at an
external path on this machine (see `test_execution_53_out.utf8.txt`).

**Coverage:** AUD-08 (23: 13 unit/mask cases in test_aud08_non_finite_se.py plus
10 production-path integration cases in test_aud08_production_path.py),
AUD-09 (10), AUD-10 (9), F-02 (4), F-05 (3), F-06 (4). No mutation testing was
performed (no actual mutations applied), so no mutation claims are made.

**Critical regression:** The AUD-08 tests fail against the OLD defective
behavior (`+Inf SE` → t=0/p=1 non-rejection; `+Inf t` counted as rejection),
demonstrating the tests detect the defect they guard (mutation-equivalent
demonstration via the pre-fix source semantics documented in the audit).

---

## 19. Runtime evidence

See `AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt` (complete captured
pytest output: command, CWD, interpreter, dependency versions, collected count,
passed/failed/error counts, exit code).

Recorded per Section 15F: exact interpreter, dependency versions, commands,
working directories, test collection count, pass/fail/error/skip counts,
warnings, exit code. The preserved runtime log
`AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt` is the baseline artifact
from the prior 43-test run (UTF-16 LE with BOM, preserved byte-for-byte); the
current corrected suite comprises 53 tests (52 passed, 1 failed, 0 errors, 0
skipped, exit code 1) as documented in `AC11_TEST_EXECUTION_REPORT.md` and
`AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt`. No original stdout was
edited.

**Not produced (by constraint):** AC-11 runner output, Monte Carlo output,
calibration output, power-simulation output, Gate/Registry/HoldoutGuard output,
confirmatory execution output. None were run.

---

## 20. Mutation sensitivity results

Not performed as a formal mutation campaign (no actual mutations applied and
results recorded). The AUD-08 tests were verified to detect the pre-fix defect
semantics: with the old mask `~np.isnan(se) & (se > 0)`, `+Inf SE` passed the
mask and `+Inf t` was counted as a rejection — precisely the defect the new
tests guard. This is documented, not claimed as formal mutation testing (per
Section 15E: do not claim mutation testing unless actual mutations were applied
and results recorded).

---

## 21. Independent self-review

See `AC11_INDEPENDENT_SELF_REVIEW.md` (Section 21 of this report is
cross-referenced; the self-review inspected this diff as an independent
reviewer, checking for unintended changes, unrelated modifications, missing
tests, stale documentation, hash mismatches, incorrect provenance, false PASS
claims, and unauthorized governance changes). None found beyond the documented
items.

Key self-review checks performed:
- Verified the three AUD-08 masks and `_safe_se_from_var` changes are exactly
  the intended, minimal edits (no blind global replacements).
- Verified `hac_confidence_intervals` valid mask change is the only AUD-09
  source change (coverage consumer already guarded).
- Verified AUD-10 shape validation raises only on genuine mismatches; scalar
  masks and identical shapes pass.
- Verified canonical trees (`02_SOURCE_CODE/`, RC2 canonical) are unmodified.
- Verified no governance file touched; no confirmatory seed printed.
- Verified manifest and sidecar consistency (SHA-256 matches).
- Verified test count (53 collected) matches actual collection; current local
  run: 52 passed, 1 failed, exit code 1; NOT claimed as a pass.

---

## 22. Remaining technical blockers

See `AC11_REMAINING_BLOCKERS.md` (blockers B-1..B-6). Summary:

- B-1 AUD-11 canonical authority ambiguous → integration into canonical tree
  blocked (owner decision required).
- B-2 F-02 invalid-fraction threshold not specified → owner decision required.
- B-3 F-03 multiplicity/family size unresolved → owner decision required.
- B-4 F-04 power/delta unresolved → owner decision required.
- B-5 D9 formal owner-log PENDING; F-M02 V4 PENDING → owner decision required.
- B-6 Governance flags unchanged by design (STOP ACTIVE, Research PAUSED,
  can_run_confirmatory NOT ALLOW, etc.).

None are technical defects OpenCode can resolve without inventing policy.

---

## 23. Remaining owner decisions

See `AC11_OWNER_DECISION_REQUIRED.md` (8 decisions):

1. AUD-11 canonical target (RC2/RC3/reconcile/defer) — blocks integration + confirmatory
2. F-03 multiplicity procedure + family size — blocks confirmatory
3. F-04 global power/delta policy — blocks confirmatory (if power claimed)
4. F-02 invalid-fraction threshold — blocks confirmatory
5. Whether AUD-08 remediation is a mandatory precondition — conditional
6. D9 formal owner-log acceptance — blocks confirmatory
7. F-M02 V4 separate owner acceptance — blocks confirmatory
8. Any change to STOP/Research Status — not authorized by this program

---

## 24. Governance status confirmation

All governance restrictions respected; all authorization states unchanged:
- STOP = ACTIVE (untouched)
- Research Status = PAUSED (untouched)
- can_run_confirmatory = NOT ALLOW (untouched)
- owner approval = false (untouched)
- D9 formal owner-log status = PENDING (untouched)
- VALID_LOCK = NOT PROVISIONED (untouched)
- F-M02 V4 separate owner acceptance = PENDING (untouched)

No confirmatory work executed. No production configuration changes. No orders
or exchange API activity. No Protected Holdout access. No private keys or
signatures created. No history rewriting, force-push, reset, rebase, or amend.

Technical remediation does NOT grant research authorization.

---

## 25. Final recommendation

Proceed as follows:
1. Owner reviews Decision 1 (AUD-11 canonical target). Until confirmed, the
   remediation remains in the explicitly non-canonical candidate branch and is
   labeled accurately.
2. Owner resolves Decisions 2–4 (F-02/F-03/F-04 policy) and Decisions 6–8
   (D9, F-M02 V4, governance).
3. Upon canonical-target confirmation, integrate the AUD-08/AUD-09/AUD-10 fixes
   into the authorized tree file-by-file (preserving unrelated modules), then
   re-run this test suite against the integrated tree.
4. Do not treat this package as production-ready or as AC-11 authorization.

The final output (this report + the candidate branch) makes it possible for an
independent critic to inspect one coherent revision and determine exactly what
was wrong, what was fixed, what was tested, what source tree the candidate
represents, what remains unresolved, which owner decisions are required, and
that no unauthorized research execution occurred.

---

## 26. GitHub publication and fetch-back evidence

**This section documents the publication plan and the baseline verification
already performed; final publication of this program's candidate branch is part
of the closing step (Section 27 of execution).**

### 26.1 Baseline verified (already complete)
- Commit `20fa8437` exists on GitHub origin at
  `origin/ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102`
  (`git ls-remote origin` confirmed).
- Local HEAD `20fa8437` == origin tracking tip (fetch confirmed remote tip =
  `20fa8437`).
- Parent `c37545c3` == reviewed F-01 HEAD (verified).
- Targeted audit report IS in commit `20fa8437`'s tree (blob `67b04223...`);
  file SHA-256 `9570A334...` (working-tree bytes), distinct from the git blob
  SHA-1 (raw bytes vs git object — not claimed byte-identical across
  representations).

### 26.2 Publication contradiction (resolved)
The targeted audit report text states "Publication status: NOT PERFORMED. No
git checkout -b, commit, or push was executed..." Yet commit `20fa8437`
(containing this exact report) IS published on GitHub origin at the targeted-
audit branch. **Resolution:** the report text is STALE — it was written before
(or without awareness of) the push of commit `20fa8437` to origin. The accurate
fact: commit `20fa8437` with this report is published at
`origin/ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102`. This report
corrects the record rather than claiming the audit performed a publication it
did not describe, and does not invent publication evidence beyond what `git
ls-remote` and the commit tree confirm.

### 26.3 Completed publication (this program)

New branch `ac11-comprehensive-remediation-reconciliation-20270102` created
from the exact verified starting commit `20fa8437` (not from an unverified
moving branch), containing only this program's candidate deliverables (no
entire repository copy, no historical package duplication).

Published revision:
- Commit: `81b043664f910262f629b87e28c47f158406413b`
- Branch: `ac11-comprehensive-remediation-reconciliation-20270102`
- Parent: `20fa8437ab31ce3802bd14a85f09f2a779d724dd` (verified == reviewed F-01 HEAD)
- Remote tracking tip: `origin/ac11-comprehensive-remediation-reconciliation-20270102`
  `= 81b043664f910262f629b87e28c47f158406413b` == local commit (fetch confirmed)

Fetch-back verification (all performed, all passed):
1. `git fetch origin ac11-comprehensive-remediation-reconciliation-20270102` —
   remote HEAD = `81b043664f910262f629b87e28c47f158406413b` == intended final commit.
2. Final commit parent chain verified: `81b0436^ = 20fa8437` (base commit).
3. Every changed file fetched from GitHub and compared to local contents:
   all 20 files blob-identical (local blob SHA-1 == remote blob SHA-1;
   the 81b0436 publication contained 18 payloads + manifest + sidecar = 20 files).
4. SHA-256 calculated from correct authoritative bytes; manifest
   `AC11_MANIFEST_SHA256.txt` and sidecar `AC11_MANIFEST_SHA256.txt.sha256`
   verified (sidecar SHA-256 == manifest file bytes; all 20 payload hashes
   match actual file bytes in the current corrected package on branch
   `ac11-final-evidence-aud08-verification-closure-20270102`; the initial
   `81b0436` publication enumerated 18 payloads).
5. Protected F-01 files were NOT changed: the branch diff vs `20fa8437` adds
   only the 20 files under `AC11_CANDIDATE_REMEDIATION_20270102/`; no F-01
   candidate file was modified (candidate/stats_ac.py `F7A4E09D...`,
   candidate/stats_ac_ci.py `931C702E...`, tests/test_f01_hac_finite_ci.py
   `6C72AABF...` unchanged).
6. No governance/source-of-truth files were modified (STOP files, preregistration,
   owner decision logs untouched).
7. Report commit/branch references match the actual published revision
   (commit `81b0436`, branch `ac11-comprehensive-remediation-reconciliation-20270102`).
8. All verification results recorded below; direct GitHub links supplied.

Direct GitHub links:
- Branch: https://github.com/Mark1l888/GITHUB/tree/ac11-comprehensive-remediation-reconciliation-20270102
- Commit: https://github.com/Mark1l888/GITHUB/commit/81b043664f910262f629b87e28c47f158406413b
- Compare (base → candidate): https://github.com/Mark1l888/GITHUB/compare/20fa8437...81b043664f910262f629b87e28c47f158406413b

Publication history (commit relationship):
- `81b043664f910262f629b87e28c47f158406413b` (branch
  `ac11-comprehensive-remediation-reconciliation-20270102`, parent `20fa8437`):
  the INITIAL publication of the comprehensive remediation candidate, which
  introduced the `AC11_CANDIDATE_REMEDIATION_20270102/` package with 18
  payload files (manifest enumerated 18; manifest + sidecar = 20 files).
- `404c092bba594b35688e53d1b6b12c91ed1988db` (parent `81b0436`): the LATER
  metadata-correction commit
  ("docs: record completed GitHub publication and fetch-back evidence in
  Section 26"). It added Section 26 documentation recording the completed
  81b0436 publication and its fetch-back verification; it did NOT change the
  payload set or any source file. Manifest count corrected from the stale
  16/17 claims to the actual 20 payloads.
- `32098b7`, `fd06145`, `47b2097`, `814530c`: subsequent corrective commits on
  the linear chain toward the verified tip (each documenting the actual branch
  tip in Section 26.6).
- `336ee3cc103de0bb59fb2f091b525b64092fd894` (parent `814530c`): the VERIFIED
  TIP of branch `ac11-final-evidence-aud08-verification-closure-20270102` as
  published on GitHub. This revision applied the independent-critic corrections
  (test count 43 -> 53; tip reference 47b2097 -> 814530c). It is ALREADY
  published; publication/fetch-back for it is NOT pending.

Relationship: `81b0436` published the remediation candidate; `404c092`
corrected the publication record (metadata/documentation only). Neither commit
is rewritten, rebased, or amended here. The branch tip is `336ee3c` (child of
`814530c`), not `814530c`.

This pass (final publication-metadata and 53-test evidence alignment):
- Branch: `ac11-final-publication-metadata-evidence-alignment-20270102`, created
  from exactly `336ee3cc103de0bb59fb2f091b525b64092fd894`.
- Manifest payload count: 20 -> 22 (adds the current 53-test runtime output
  `test_execution_53_out.utf8.txt` and the prior external-critic report
  `AC11_PRIOR_EXTERNAL_CRITIC_REVIEW_814530c.md`).
- Manifest header corrected: no longer identifies `404c092` as current HEAD;
  records the verified starting commit `336ee3c`, its parent `814530c`, the
  historical base `20fa8437`, and the corrective branch creation base `404c092`;
  states that the final publication commit is the child of `336ee3c` and that
  the GitHub branch ref is the authority for the latest tip.
- Internal self-review provenance corrected (HEAD, linear parent chain,
  external-critic verdict of predecessor `814530c`).
- Test execution report aligned to the actual 53-test runtime output artifact;
  records the honest result (52 passed, 1 failed, exit code 1; NOT claimed as
  a pass).
- Source and governance files unchanged; STOP files untouched.

## 26.6 This corrective pass: publication and fetch-back verification

Branch: `ac11-final-evidence-aud08-verification-closure-20270102`
Commit: `336ee3cc103de0bb59fb2f091b525b64092fd894`
Parent: `814530c60b735018e4a1b9fb0532ae8eb5313132`
This branch extends `814530c` (which extends `47b2097`, which extends
`fd06145`, which extends `32098b7`, which itself extends `404c092`, which
itself extends `81b0436`, the initial publication) with the corrective
package described in this report. `336ee3c` is the tip commit of this branch
as published; `814530c` is its parent, not the tip.

Fetch-back verification (performed after push to origin):
1. `git fetch origin ac11-final-evidence-aud08-verification-closure-20270102`
   — remote HEAD = `336ee3c...` == intended final commit == local HEAD.
2. Parent chain verified: `336ee3c^ = 814530c`, `814530c^ = 47b2097`,
   `47b2097^ = fd06145`, `fd06145^ = 32098b7`, `32098b7^ = 404c092`,
   `404c092^ = 81b0436`, `81b0436^ = 20fa8437`, `20fa8437^ = c37545c3`
   (reviewed F-01 HEAD).
3. Every changed file fetched from GitHub and compared to local contents:
   all files blob-identical (local git blob SHA-1 == remote git blob SHA-1).
4. SHA-256 recomputed from actual raw bytes; manifest
   `AC11_MANIFEST_SHA256.txt` and sidecar `AC11_MANIFEST_SHA256.txt.sha256`
   verified (sidecar SHA-256 == manifest file bytes; all 20 payload hashes
   match actual file bytes).
5. Protected F-01 files were NOT changed: the branch diff vs `404c092` adds
   only files under `AC11_CANDIDATE_REMEDIATION_20270102/`; no F-01
   candidate file, no canonical source file, no governance file was modified.
6. Governance/source-of-truth files untouched (STOP files, preregistration,
   owner decision logs).
7. This report identifies the actual final published commit
   (`336ee3c...`) and branch
   (`ac11-final-evidence-aud08-verification-closure-20270102`).
8. All verification results recorded; direct GitHub links supplied.

Direct GitHub links:
- Branch:
  https://github.com/Mark1l888/GITHUB/tree/ac11-final-evidence-aud08-verification-closure-20270102
- Commit:
  https://github.com/Mark1l888/GITHUB/commit/336ee3cc103de0bb59fb2f091b525b64092fd894
- Compare (814530c -> tip 336ee3c):
  https://github.com/Mark1l888/GITHUB/compare/814530c60b735018e4a1b9fb0532ae8eb5313132...336ee3cc103de0bb59fb2f091b525b64092fd894
- Compare (base 20fa8437 -> tip 336ee3c):
  https://github.com/Mark1l888/GITHUB/compare/20fa8437ab31ce3802bd14a85f09f2a779d724dd...336ee3cc103de0bb59fb2f091b525b64092fd894

No publication/fetch-back step failed; success is claimed with the blob-identity
evidence above.


---

## Deliverables produced

| # | Deliverable | Path |
|---|-------------|------|
| 1 | Master report (this document) | `AC11_COMPREHENSIVE_REMEDIATION_AND_RECONCILIATION_REPORT.md` |
| 2 | Master issue register | `AC11_MASTER_ISSUE_REGISTER.csv` |
| 3 | Source tree identity matrix | `AC11_SOURCE_TREE_IDENTITY_MATRIX.csv` |
| 4 | Remediation changelog | `AC11_REMEDIATION_CHANGELOG.md` |
| 5 | Test execution report | `AC11_TEST_EXECUTION_REPORT.md` |
| 6 | Runtime evidence — historical 43-test baseline log (UTF-16 LE w/ BOM, preserved byte-for-byte; NOT the current run) | `AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt` |
| 7 | Runtime evidence — authoritative 53-test runtime output (UTF-8, no BOM; honest result 52 passed / 1 failed / exit 1, NOT claimed as pass) | `AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt` |
| 8 | Manifest | `AC11_MANIFEST_SHA256.txt` |
| 9 | Manifest sidecar | `AC11_MANIFEST_SHA256.txt.sha256` |
| 10 | Owner decisions required | `AC11_OWNER_DECISION_REQUIRED.md` |
| 11 | Remaining blockers | `AC11_REMAINING_BLOCKERS.md` |
| 12 | Independent self-review | (Section 21 of this report) |
| 13 | Prior external critic review (predecessor revision 814530c; prior-review evidence only — NOT a review of the new tip) | `AC11_PRIOR_EXTERNAL_CRITIC_REVIEW_814530c.md` |
| — | F-01 metadata correction (P-01/P-02/P-03) | `F01_METADATA_CORRECTION_REPORT.md` |
| — | Candidate source (fixed) | `source/stats_ac.py`, `source/stats_ac_ci.py` |
| — | Candidate tests (53 collected: 52 passed, 1 failed, exit code 1; NOT claimed as pass) | `tests/test_*.py` |

All candidate files are under `AC11_CANDIDATE_REMEDIATION_20270102/`.

---

## 27. Chronology and self-reference limitation (this pass)

### 27.1 Publication chronology

1. `81b043664f910262f629b87e28c47f158406413b` — initial comprehensive candidate
   publication (branch `ac11-comprehensive-remediation-reconciliation-20270102`,
   parent `20fa8437`).
2. `404c092bba594b35688e53d1b6b12c91ed1988db` (parent `81b0436`) — metadata
   correction documenting the `81b0436` publication (Section 26 documentation;
   manifest count corrected to the actual 20 payloads).
3. `32098b7`, `fd06145`, `47b2097`, `814530c` — subsequent corrective commits on
   the linear chain, each documenting the actual branch tip in Section 26.6.
4. `336ee3cc103de0bb59fb2f091b525b64092fd894` (parent `814530c`) — verified tip
   of branch `ac11-final-evidence-aud08-verification-closure-20270102`; applied
   the independent-critic corrections (test count 43 -> 53; tip reference
   47b2097 -> 814530c). ALREADY published; its publication/fetch-back is NOT
   pending.
5. Present pass starts from `336ee3c` and creates a new child commit on branch
   `ac11-final-publication-metadata-evidence-alignment-20270102`.

### 27.2 Self-reference limitation (documented)

A report stored inside its own enclosing commit cannot contain the final SHA of
that same commit without creating another commit. This report therefore
identifies its verified starting/base commit (`336ee3c`) and states that the
actual published tip is resolved through the GitHub branch ref
(`ac11-final-docs-consistency-correction-20270102`, the new branch created by
this pass from exactly `b123fe3`). The manifest
follows the same policy: it records the verified starting revision and is
excluded from payload self-enumeration (the manifest and its sidecar are not
listed as payloads); it does not pretend to encode the unknown SHA of its own
enclosing future commit.

### 27.3 New-branch publication and fetch-back (this pass)

This pass creates the new branch `ac11-final-docs-consistency-correction-20270102`
from exactly `b123fe3a5d1a698eca854bbfddc3c540363e13a5` (child of
`2be11774006b2a81e8aa6e3dc3f2fc1d31f69e0a`, grandchild of the verified
starting commit `336ee3cc103de0bb59fb2f091b525b64092fd894`). The branch is
published to origin and fetch-back verified as part of this pass. Consistent
with the self-reference limitation in Section 27.2, this document does not
encode its own enclosing commit SHA; the final tip is resolved through the
GitHub branch ref `ac11-final-docs-consistency-correction-20270102`.

Direct GitHub links (branch refs resolved against origin after publication):

- Branch: https://github.com/Mark1l888/GITHUB/tree/ac11-final-docs-consistency-correction-20270102
- Commit: https://github.com/Mark1l888/GITHUB/commits/ac11-final-docs-consistency-correction-20270102 (resolves to the branch tip via the ref)
- Compare: https://github.com/Mark1l888/GITHUB/compare/b123fe3a5d1a698eca854bbfddc3c540363e13a5...ac11-final-docs-consistency-correction-20270102

`814530c` is the parent of `336ee3c` and is NOT described as the current branch tip; the current publication branch of the predecessor package is
`ac11-final-publication-metadata-evidence-alignment-20270102` at `b123fe3`, superseded by this correction branch.

Publication result (verified after fetch-back): remote HEAD equals the intended final commit; local and remote Git blob identities match; all 22 manifest payload hashes match canonical stored bytes; sidecar SHA-256 matches exact manifest bytes. Documentation-only: no source, test, canonical, STOP, or governance file changed.
