# AC-11 Stage 1 — Remediation Report

**Date:** 2026-12-19
**Final status:** `IMPLEMENTATION REMEDIATION COMPLETE — STATISTICAL SIGN-OFF BLOCKED`

## 1. Mandate and boundary

Two independent critical conclusions (Astra 6.3 Medium and Sonnet 5.5 High)
returned `STATISTICAL NO-GO`. Their findings were treated as **hypotheses**, not
as authority. Each was re-derived from primary sources: the frozen
preregistration, the frozen Stage 8 V2 sources and manifests, the primary
Validation A/B JSONs, and direct mathematics. No conclusion was accepted merely
because a critic stated it.

Hard boundary observed throughout:
* protected confirmatory seeds appear only as protocol identifiers / inputs to
  the *rejection guard*; `comp_seed()` and all research computations were tested
  only with harmless dummy seeds (1 and 2), never with 555774268 / 2026112704 /
  2026112703;
* no confirmatory runner / Series A / Series B;
* no Monte Carlo coverage experiment, Type-I/power re-test or validation re-run;
* no confirmatory seed use, selection or probing;
* no modification of preregistration, historical results, owner decisions,
  STOP/PAUSED/DQ/governance state, or `main`;
* no real/demo/paper orders and no production changes.

Identifiers were read only: Series A `555774268`, Series B `2026112704`,
consumed/prohibited `2026112703`. They appear in the prospective Release Lock
draft as protocol identity fields only; no computation used them.

## 2. Reproduction of the two conclusions

Both `STATISTICAL NO-GO` conclusions are **substantially reproduced**. Findings
were separated by root cause rather than merged:

| Area | Verdict | Evidence |
|---|---|---|
| Source manifest hashes (7/8 wrong) | **VERIFIED** | `SOURCE_PROVENANCE_AUDIT.md` |
| `_manifest_hash` orphan in runtime pin manifest | **VERIFIED (additional)** | same |
| AC-N1 `hac_fixed_lag` eligibility contradiction | **VERIFIED** | `ELIGIBILITY_CROSSWALK.md`, primary A/B JSON |
| 152 additional eligible rows with a failing primary series | **VERIFIED (additional)** | independent count recheck |
| 18 A/B `pass_primary` disagreements; 22 `size_valid` disagreements | **VERIFIED (additional)** | independent count recheck |
| Proposed vs authoritative dispositions | **VERIFIED** | `TASK_DISPOSITION_CROSSWALK.md` |
| `>50%` invalid stop rule present in prereg but not implemented | **VERIFIED (additional)** | `ac11_runner_common.py:452-550` |
| `hac_andrews` shared bandwidth | **VERIFIED** | `stats_ac.py:222-243` |
| `hac_prewhiten` pooled φ and double recolouring | **VERIFIED** | `stats_ac.py:1269-1364` |
| DWB not Shao-matched; null path pooled/global normalized | **VERIFIED / PARTIAL** | `docs/INDEPENDENT_QUANT_ANALYSIS_EVIDENCE.md` |
| Block-wild destroys serial covariance | **VERIFIED by proof** | same + deterministic test E03 |
| Sonnet F-07 finite-B quantile bias | **VERIFIED under idealized assumptions** | `BOOTSTRAP_FINITE_B_ANALYSIS.md` |
| N11 pooled 600 observations | **VERIFIED** | `dgp_ac.py:224-241` |
| Coverage band arithmetic | **VERIFIED** | `remediation/guardrails.py`, test F05 |
| "In band" ≠ equivalence/validity | **VERIFIED from frozen prereg §10** | prereg line 215 |
| Holm does not control false acceptance | **VERIFIED from frozen prereg §10** | prereg line 215 |

## 3. Engineering changes actually made

1. **Source provenance corrected in the new candidate only.**
   `manifests/candidate_source_manifest.json` and
   `manifests/AC11_SOURCE_MANIFEST_SHA256.json` now pin the exact SHA-256 of the
   eight/six relevant modules as measured from actual bytes. The runtime pin
   manifest contains exactly the six modules that
   `verify_runtime_provenance_against_manifest()` checks — no extra pins that
   could mask a missing module. A mirrored copy sits next to the runner module so
   the frozen verifier resolves against the corrected file. The new prospective
   Release Lock binds the recomputed `_manifest_hash`, the manifest file bytes,
   the preregistration SHA-256, the task-manifest file hash and the authoritative
   semantic hash.

2. **Frozen source kept byte-identical.** All eight modules in
   `corrected_candidate/` are exact copies of the V2 bytes. This is deliberate:
   a hash correction must point at the bytes that would actually be imported.
   No statistical algorithm in these copies was silently changed.

3. **Frozen-prereg safeguards implemented** in `remediation/guardrails.py`:
   * `enforce_invalid_fraction_stop()` implements §8's ">50% NaN/invalid → stop"
     rule, fail-closed on missing/inconsistent fields. The V2
     `quality_validate_results()` accepted `stop_invalid_fraction_max` but never
     used it (confirmed by full-file search).
   * `descriptive_coverage_report()` reports covered, total attempts, valid,
     invalid, invalid fraction, empirical coverage, signed deviation, frozen MC
     band, Clopper–Pearson exact binomial interval, and an explicit
     `DESCRIPTIVE_ONLY` claim status. Invalid intervals remain non-covered in
     the full denominator, as required by §8.
   * `evaluate_cell`/`evaluate_family`/`evaluate_series` implement the exact
     `W = AND(levels)`, `G = OR(eligible)` predicates. Missing levels/families
     yield False, never PASS.
   * `evaluate_series_pair()` implements both admissible A/B interpretations and
     returns `BLOCKED / OWNER DECISION REQUIRED` when no interpretation is
     authorized.
   * `assert_no_pending_executable()` and
     `verify_source_manifest_consistency()` enforce disposition and pin integrity.

4. **Scoped line-ending policy.** `AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/.gitattributes`
   enforces LF for `.py`, `.md`, `.json`, `.txt`, `.csv` inside this package only.
   The repository-wide default (`* text=auto`) is untouched; no global
   `* text=auto eol=lf` was introduced.

5. **Test base.** 67 deterministic tests covering provenance, eligibility,
   disposition, HAC defects, bootstrap moments/covariance, F-07 arithmetic,
   invalid handling, acceptance logic, protected seeds and N11 static structure,
   plus checksum-manifest completeness exercised through the production verifier.
   No test constructs a confirmatory RNG or runs a coverage experiment.

## 4. What was deliberately NOT changed

* No statistical method implementation was patched in the frozen source mirror.
  Correcting shared bandwidth, pooled φ, double recolouring, DWB kernel and
  block-wild multipliers changes the inferential method and therefore requires a
  **prospective preregistration** and fresh authorization. Reference corrections
  are documented in `PROSPECTIVE_METHOD_CORRECTIONS.md`, not applied.
* `B = 2000` and `np.quantile` Type-7 interpolation were left untouched.
* No equivalence margin, MDE, coverage tolerance or family rule was invented.
* `BLOCKER_REPORTING` is documented as a non-authorizing reporting classification
  only; it is not added to `DISPOSITION_VALUES` and cannot approve computation.
* No owner decision was taken on the owner's behalf.

## 5. Evidence base

* Frozen preregistration copy: `docs/AC11_PREREGISTRATION_V1_4_0_AC11.md`
  (SHA-256 `f79afaf…5ea2e`, verified).
* Full 278-row eligibility crosswalk and disposition cross-tab:
  `docs/INDEPENDENT_DATA_AUDIT_EVIDENCE.md`.
* Full analytic derivations: `docs/INDEPENDENT_QUANT_ANALYSIS_EVIDENCE.md`.
* Reproducible deterministic checks:
  `docs/reproduce_crosscheck_counts.py`, `docs/reproduce_band_check.py`.
* Test raw output: `test_outputs/` and `SHA256SUMS.txt`.

## 6. Bottom line

Everything technically fixable **without** changing frozen protocol or running
forbidden computation has been fixed or precisely documented. The remaining
blockers are scientific/governance decisions, not undone engineering work.
See `MINIMUM_OWNER_DECISIONS.md` for the set without which no honest statistical
sign-off is possible.

**Do not treat the successful test runs as statistical validation.**
