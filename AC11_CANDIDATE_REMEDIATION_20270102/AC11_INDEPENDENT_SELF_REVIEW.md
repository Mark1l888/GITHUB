# HYBRID AC-11 — Internal Self-Review (AC11_INDEPENDENT_SELF_REVIEW.md)

**Program:** AC-11 Comprehensive Remediation and Reconciliation
**Date:** 2027-01-02
**Reviewer:** OpenCode build coordinator acting as INTERNAL self-reviewer (Phase 7).
This is an INTERNAL adversarial self-review performed by the same build
coordinator who executed the remediation. It is NOT an independent external
audit; it cannot claim external independence. External review status: the
predecessor revision at commit 814530c60b735018e4a1b9fb0532ae8eb5313132
received PARTIALLY VERIFIED from the independent critic, with two required
documentation corrections (test count 43 to 53; tip reference 47b2097 to
814530c). Those corrections were applied in commit
336ee3cc103de0bb59fb2f091b525b64092fd894. This document is the current
INTERNAL self-review of that revision; an external independent critic review of
the exact new final tip (the child of 336ee3c created by this pass) is still
needed.
**Candidate tree:** `AC11_CANDIDATE_REMEDIATION_20270102/` (non-canonical)
**Verified starting commit (this alignment pass):** `336ee3cc103de0bb59fb2f091b525b64092fd894`
**Parent of verified starting commit:** `814530c60b735018e4a1b9fb0532ae8eb5313132`
**Linear ancestry (verified through Git):** `336ee3c <- 814530c <- 47b2097 <- fd06145 <- 32098b7 <- 404c092 <- 81b0436 <- 20fa8437 <- c37545c3`
**Historical base commit:** `20fa8437ab31ce3802bd14a85f09f2a779d724dd` (parent `c37545c317be20436be8940a4b0d8723a71a2cc5` = reviewed F-01 HEAD)
**Corrective branch creation base:** `404c092bba594b35688e53d1b6b12c91ed1988db` (metadata correction documenting the 81b0436 publication)
**Current publication branch:** `ac11-final-publication-metadata-evidence-alignment-20270102` (the branch this pass starts from; tip resolved via the GitHub branch ref).
**Historical test-execution branch:** `ac11-final-evidence-aud08-verification-closure-20270102` (test execution ran on verified commit `336ee3c`; NOT the current publication branch).
**This pass creates:** new branch `ac11-final-docs-consistency-correction-20270102` from exactly `336ee3c`'s child tip `b123fe3`, publication and fetch-back performed as part of this pass.

## Purpose

Per Section 21 (PHASE 7 — SELF-REVIEW), this document inspects the remediation
diff as an internal reviewer would: looking for unintended changes, unrelated
file modifications, missing tests, stale documentation, hash mismatches,
incorrect source provenance, false PASS claims, encoding errors, and
unauthorized governance changes. It attempts to REFUTE the program's
conclusions, not merely confirm them. Role limitation: because the reviewer is
the build coordinator who performed the remediation, this review cannot claim
external independence; an external independent critic is the appropriate next
step.

## Method

- Re-read every created/modified file in the candidate tree.
- Recompute SHA-256 of all candidate source files and compare to the manifest.
- Re-run the full test suite and compare to the reported counts.
- Re-verify the git baseline (verified starting commit `336ee3c`, parent chain above).
- Cross-check claims in the master report against the actual files.
- Inspect raw bytes of every payload for encoding (not decoded text only).

---

## 1. Unintended changes

**Finding:** NONE. The only source files modified in this corrective pass are
the two candidate copies `source/stats_ac.py` and `source/stats_ac_ci.py`
(unmodified in this pass; their AUD-08/AUD-09/AUD-10 fixes pre-date it), plus
the new test file `tests/test_aud08_production_path.py`. No global find/replace,
no unrelated edits, no changes to any file outside the candidate directory.
Canonical `02_SOURCE_CODE/` and RC2 canonical trees were NOT modified.

**Self-review status:** VERIFIED.

---

## 2. Unrelated file modifications

**Finding:** NONE. The canonical `02_SOURCE_CODE/` tree and the RC2 canonical
tree were NOT modified. The F-01 candidate files remain byte-identical
(`F7A4E09D...`, `931C702E...`, `6C72AABF...`). No governance file, no STOP
file, no preregistration, no owner decision log was touched.

**Self-review status:** VERIFIED.

---

## 3. Missing tests

**Finding:** The accepted F-01 tests remain intact (28 cases). New tests were
added for AUD-08 (23: 13 unit/mask cases in `test_aud08_non_finite_se.py` plus
10 production-path integration cases in `test_aud08_production_path.py`),
AUD-09 (10), AUD-10 (9), F-02 (4), F-05 (3), F-06 (4) = 53 collected; current
local run: 52 passed, 1 failed, exit code 1 (environment-dependent F-05
failure; NOT claimed as a pass). No test was removed.
test was removed. F-03/F-04 tests are intentionally NOT added because their
governing authority (multiplicity procedure, family size, power/delta policy)
is not established — adding tests now would risk encoding an unapproved
procedure.

**Self-review status:** VERIFIED (coverage is deliberate and documented).

---

## 4. Stale documentation

**Finding:** The master report, changelog, issue register, identity matrix,
owner-decision register and blockers record were checked for stale branch
names, commit SHAs, payload counts, digest claims and encoding claims:
- Manifest records verified starting commit `336ee3c`, its parent `814530c`,
  historical base `20fa8437`, corrective branch creation base `404c092`, and
  current publication branch `ac11-final-publication-metadata-evidence-alignment-20270102`
  (tip resolved via the GitHub branch ref); the historical test-execution
  branch `ac11-final-evidence-aud08-verification-closure-20270102` ran on
  verified commit `336ee3c`. Current payload count: 22.
- Identity matrix records actual byte SHA-256 values (recomputed) and notes
  the stale-digest discrepancy (audit claimed root `stats_ac_ci.py` =
  `E242A294`; actual `973A4650`) rather than repeating it.
- **CORRECTED:** One payload,
  `AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt`, is UTF-16 LE with a BOM
  (verified from raw bytes: FF FE, 13751 bytes, 6874 decoded chars plus one
  trailing 0x00 byte). It is preserved byte-for-byte; a UTF-8 readability
  derivative (`test_execution_full_out.utf8.txt`, no BOM) is included and
  explicitly labelled as a decoded copy. The earlier claim "no UTF-16 file
  among this program's payloads" was INACCURATE and is corrected in the
  manifest encoding note.
- Test count (53 collected) matches actual collection; current local run:
  52 passed, 1 failed, exit code 1.

**Self-review status:** VERIFIED (after correction).

---

## 5. Hash mismatches

**Finding:** Manifest `AC11_MANIFEST_SHA256.txt` and sidecar
`AC11_MANIFEST_SHA256.txt.sha256` verified: sidecar SHA-256 equals manifest
file bytes; all 20 payload hashes match actual file bytes (programmatically
recomputed from raw bytes, not normalized text). Candidate source hashes:
`stats_ac.py` = `D14995CC...`, `stats_ac_ci.py` = `89AF3B28...` (recorded in
both manifest and identity matrix). The earlier citation of `5C5C9826...` for
`stats_ac_ci.py` was stale and has been corrected.

**Self-review status:** VERIFIED.

---

## 6. Incorrect source provenance

**Finding:** The candidate tree is explicitly labeled NON-CANONICAL throughout
(master report, changelog, blocker B-1, identity matrix). It does NOT claim
canonical adoption. The identity matrix documents each file's tree, baseline
commit and materiality, and marks AUD-11 canonicality as unresolved (owner
decision). No file is mislabeled as RC2 or RC3 canonical.

**Self-review status:** VERIFIED.

---

## 7. False PASS claims

**Finding:** No PASS claim is made for AC-11 as a whole, for confirmatory
readiness, or for F-01 canonical adoption. The verdict is
"TECHNICAL REMEDIATION COMPLETE — OWNER DECISIONS PENDING". The current local
run produced 52 passed, 1 failed, exit code 1 (the F-05 gate import-identity
test is environment-dependent), scoped to the candidate unit/integration tests;
it is not claimed as a pass and it is not claimed to validate the research. The report explicitly says the package is not
production-ready and AC-11 is not authorized.

**Self-review status:** VERIFIED.

---

## 8. Unauthorized governance changes

**Finding:** No governance flag was read for the purpose of changing it. STOP,
Research Status, can_run_confirmatory, owner approval, D9 status, VALID_LOCK
and F-M02 V4 are all recorded as unchanged. No confirmatory execution, no
Monte Carlo, no Gate/Registry/HoldoutGuard invocation, no seed generation.

**Self-review status:** VERIFIED.

---

## 9. Adversarial check — attempt to REFUTE

**Hypothesis:** "The AUD-08 fix does not actually prevent t=0/p=1 from +Inf SE."
**Refutation check:** `hac_confidence_intervals` now uses `np.isfinite(se) &
(se > 0)`, so `se = +Inf` -> `valid=False`, `lo`/`hi` = NaN. `_safe_se_from_var`
returns NaN for `+Inf` variance. Verified by test
`test_hac_confidence_intervals_plus_inf_se_is_invalid` (PASS). Hypothesis
refuted — the fix holds.

**Hypothesis:** "AUD-10 shape validation silently changes behavior for existing
callers."
**Refutation check:** Identical shapes and scalar masks pass unchanged; only
genuine mismatches now raise a clear ValueError. Both runners pass `valid`
masks of matching shape to `_coverage_from_ci`. Verified by tests (PASS) and by
reading the runner call sites. Hypothesis refuted — no silent behavior change
for valid callers.

**Hypothesis:** "The canonical trees were quietly modified."
**Refutation check:** `02_SOURCE_CODE/` and the RC2 canonical tree were never
opened for writing; all edits are in the candidate `source/` copies. Verified
by file inventory. Hypothesis refuted.

**Hypothesis:** "A confirmatory seed was printed."
**Refutation check:** Searched this report and all test files for
`555774268`, `2026112704`, `2026112703` — none appear (symbolic references
used; the historical `2026112703 CONSUMED` fact is noted only in the F-06 test
via source inspection, not printed as a value). Hypothesis refuted.

**Hypothesis:** "The production-path AUD-08 tests only re-create the mask
expression (insufficient evidence)."
**Refutation check:** `tests/test_aud08_production_path.py` calls the ACTUAL
candidate production functions
(`newey_west_regression`, `hc_robust_regression`, `hac_prewhiten_regression`)
and inspects their returned `t_stat`/`p_val`/`se`/`beta`. The infinite-SE path
is driven by monkeypatching the module-level `stats_ac._safe_se_from_var` to
return `+Inf`, which reaches the real production code path. Assertions confirm
beta stays finite, `t_stat` = NaN, `p_val` = NaN, no `t = 0, p = 1`, and valid
finite-SE coefficients retain expected behavior. Hypothesis refuted — the tests
call production functions.

---

## 10. Production-path AUD-08 verification status

**Finding:** All 10 production-path integration tests in
`tests/test_aud08_production_path.py` PASS against the actual candidate
functions. Each of `newey_west_regression`, `hc_robust_regression`,
`hac_prewhiten_regression` is covered on both the finite-SE path (valid
behavior retained) and the +Inf-SE path (monkeypatched `_safe_se_from_var`;
`t_stat`/`p_val` = NaN, no `t = 0/p = 1`). `hac_prewhiten_regression`'s
finite-SE test genuinely exercises the recoloring branch (deterministic
serially correlated error drives |phi| >= 1e-6). `rejection_mask_from_t` is
tested directly (finite and non-finite values, 1-D and 2-D).

**Caveat (recorded accurately):** `rejection_mask_from_t` has NO call site in
`newey_west_regression`/`hc_robust_regression`/`hac_prewhiten_regression`; it
is a standalone helper and is NOT claimed to be used by the production
regression paths.

**Self-review status:** VERIFIED (with the caveat recorded).

---

## 11. F-05 scope limitation

**Finding:** F-05 evidence is limited to static source inspection and a
loader-level import-resolution test (`tests/test_f05_gate_import_identity.py`,
3 cases): in the latest local run, 2 cases passed and 1 case failed —
`test_load_real_experiment_gate_is_deterministic_and_fail_closed` failed
because a real `experiment_gate.py` exists at an external path on this machine
and the loader resolves the real `ExperimentGate` class instead of returning
`None`. The failure is environment-dependent, is recorded honestly, is NOT
remediated and is NOT claimed as a pass. The gate loader uses `__file__`-based
path resolution
(CWD-independent), the path contains the expected Gate directory/file segments,
and when the gate module is absent it returns `(None, <error_string>)` with
`gate_class = None`, which blocks construction. The runner-level `if not
gate_ok` control flow is NOT dynamically verified: invoking the Gate or any
runner is prohibited, and the non-empty error-string guard issue is recorded
as an untested robustness note. No claim is made that runner-level fail-closed
execution was dynamically tested.

**Self-review status:** VERIFIED (scope limitation stated explicitly).

---

## 12. Unresolved owner decisions

**Finding:** The following owner decisions remain UNRESOLVED and are NOT
invented or decided by OpenCode:
1. AUD-11 canonical target (RC2/RC3/reconciled tree/defer) — blocks integration
2. F-03 multiplicity procedure + family size — blocks confirmatory
3. F-04 global power/delta policy — blocks confirmatory (if power claimed)
4. F-02 invalid-fraction threshold — blocks confirmatory
5. Whether AUD-08 remediation is a mandatory precondition — conditional
6. D9 formal owner-log acceptance — blocks confirmatory
7. F-M02 V4 separate owner acceptance — blocks confirmatory
8. Any change to STOP / Research Status — not authorized by this program

**Self-review status:** VERIFIED (recorded as unresolved; OpenCode did not sign
or approve on the owner's behalf).

---

## 13. Known residual limitations

**Finding:**
- `stats_ac_ci.py` defines a private `_safe_se_from_var` (line 42) WITHOUT an
  `np.isinf` guard, so `+Inf` variance would map to `+Inf SE` there. It is NOT
  called by any candidate-scope consumer and does not affect the production
  regression paths in `stats_ac.py` (which use the guarded
  `stats_ac._safe_se_from_var`). Recorded as a latent residual defect; no
  source change applied in this pass to keep scope to the agreed corrective
  deliverables.
- `rejection_mask_from_t` is defined but has no production call site (see
  Section 10 caveat).
- Invalid-statistic aggregation: the candidate functions emit NaN for invalid
  SE; no aggregation consumer (size/power/rejection-rate) that could count
  invalid statistics as non-rejections exists in the candidate scope
  (`stats_ac.py`, `stats_ac_ci.py`). Phase D3 verified no such consumer.
- Coverage denominator = total (invalid counted as non-covered) in
  `_coverage_from_ci`; already verified by AUD-09/AUD-10 tests.

**Self-review status:** VERIFIED (limitations documented, not concealed).

---

## 14. Conclusion

No unintended changes, no unrelated modifications, no missing required tests,
no stale documentation (counts and encoding corrected), no hash mismatches
(after correcting the stale `5C5C9826` citation), no incorrect provenance, no
false PASS claims, and no unauthorized governance changes were found. The
program's conclusions (AUD-08/09/10 fixed and tested; production-path AUD-08
integration tests pass; AUD-11/F-02/F-03/F-04/D9 awaiting owner decisions;
canonical trees unmodified; no confirmatory execution) are supported by the
actual files, hashes, and test results.

**Self-review verdict:** The remediation package is internally consistent and
its claims match the evidence, with one exception recorded honestly and NOT
claimed as a pass: the full 53-test suite run from verified commit 336ee3c
produced 52 passed, 1 failed, exit code 1 (the F-05 gate import-identity test
is environment-dependent because a real experiment_gate.py exists at an
external path on this machine); the actual output is recorded in
AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt. Remaining work is
exclusively the owner decisions. GitHub publication status: the predecessor
revision 336ee3c is already published on branch
ac11-final-evidence-aud08-verification-closure-20270102; this pass creates a
new child commit on branch
ac11-final-docs-consistency-correction-20270102 whose publication and
fetch-back are performed as part of this pass. This self-review is INTERNAL
(same coordinator who performed the remediation) and should be followed by an
external independent critic before any confirmatory authorization.
