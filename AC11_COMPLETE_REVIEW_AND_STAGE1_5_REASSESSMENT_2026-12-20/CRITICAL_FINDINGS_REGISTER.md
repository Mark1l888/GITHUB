# Critical Findings Register

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Date:** 2026-12-20  
**Mode:** Independent adversarial reassessment; read-only; no confirmatory computation

## Register Conventions

- **ID:** Unique identifier (F-xx = previously identified; NF-NEW-xx = newly discovered)
- **Severity:** Critical / High / Medium / Low (severity not inflated)
- **Status:** Verified correct / Confirmed defect / Unresolved / Not independently verifiable / Previously identified and correctly handled / Newly discovered omission
- **Blocks owner approval?** Yes/No — whether the finding blocks the owner-decision stage
- **Blocks confirmatory execution?** Yes/No — whether the finding blocks confirmatory validation

A finding documented here is **not** marked as fixed merely because it is documented. Correction requires owner approval and implementation.

---

## Findings

| ID | Workstream | Severity | Status | Source | Claim Challenged | Finding | Consequence | Correction | Blocks Owner Approval? | Blocks Confirmatory Execution? |
|----|-----------|----------|--------|--------|------------------|---------|-------------|------------|----------------------|-------------------------------|
| F-01 | Stage 1.5 | Low | Previously identified and correctly handled | V2 source manifest (`SOURCE_PROVENANCE_AUDIT.md`) | "7/8 manifest hashes correct" | Frozen V2 manifest had 7/8 wrong SHA-256 hashes; corrected in Stage 1.5 new candidate | Fixed in Stage 1.5; frozen V2 remains historically broken as evidence | None required (historical); document V2 as broken | No | No |
| F-02 | Stage 1.5 | Low | Previously identified and correctly handled | `_manifest_hash` orphan (`verify_package.py`) | "Manifest hash self-consistent" | V2 runtime pin manifest contained orphan `_manifest_hash` not matching any file | Recomputed `_manifest_hash = c2a053c4...` independently verified | None required (historical) | No | No |
| F-03 | Statistical NO-GO | Medium | Confirmed defect | `STATISTICAL_FINDINGS_REGISTER.md` F-03; primary Validation A/B JSONs | "AC-N1 `hac_fixed_lag` is eligible" | AC-N1 fails primary in both Series A (rate=0.0567, pass_primary=False) and Series B (rate=0.0546, pass_primary=False) | Method in frozen eligible set despite failing primary; owner decision required | Documented; no silent edit to frozen set | Yes | Yes |
| F-04 | Governance | Medium | Confirmed defect | `STATISTICAL_FINDINGS_REGISTER.md` F-04 | "153 rows still eligible" | 153 legacy compute-cells cannot be reproduced from any source; 148 unique pairs verified canonical | 153 treated as unverified legacy; not used as denominator | Accept 148; document 153 as unverified; require 153-cell enumeration if relied upon | Yes | Yes |
| F-05 | Statistical NO-GO | Medium | Confirmed defect | `STAGE1_REAUDIT_ERRATA.md` §9.1; primary Validation A/B JSONs | "Eligibility counts unambiguous" | 18 `pass_primary` A/B disagreements and 22 `size_valid` A/B disagreements independently reproduced; conveyed count 43 was internally inconsistent (43 is the size_valid both-fail count) | Owner decision required for A/B conflicts; no tie-break applied | Fail-closed on conflict; no arbitrary pooling | Yes | Yes |
| F-06 | Statistical NO-GO | Medium | Confirmed defect | `PROSPECTIVE_METHOD_CORRECTIONS.md` §1 | "Null-rejection tests transfer to studentized bootstrap-t CI" | `AC-N12` JSON contains `subsampling_regression`, not `subsampling_studentized`; transfer unestablished | Studentized bootstrap-t CI validity not demonstrated for null rejection | Requires new preregistration + fresh seeds before any claim | Yes | Yes |
| F-07 | Stage 1.5 | Low | Previously identified and correctly handled | `candidate_task_manifest.json` | "`disposition_source` resolves DQ-1" | All 278 records corrected from "DQ-1-resolved" to "proposal-only; NOT owner-authorized" | DQ-1 remains open; no false authority claimed | Harmonize `beta1`/`beta1_true`; certify content+semantic hash | Yes | Yes |
| F-08 | Runtime | Low | Partially resolved | `STATISTICAL_FINDINGS_REGISTER.md` F-08 | "`BLOCKER_REPORTING` is executable" | `BLOCKER_REPORTING` not in `DISPOSITION_VALUES`; represented only in diagnostic `guardrails.py` (not wired into frozen runner) | Not acceptance-bearing; non-authorizing reporting only | Document as non-authorizing; formalize only with owner approval | No | No |
| F-09 | Runtime | Medium | Partially resolved | `STATISTICAL_FINDINGS_REGISTER.md` F-09 | "`stop_invalid_fraction_max` enforced at runtime" | `quality_validate_results(stop_invalid_fraction_max=None)` unused at `ac11_runner_common.py:453`; diagnostic `enforce_invalid_fraction_stop()` exists but not wired into frozen runner | Invalid-fraction stop not enforced at runtime execution path | Wire into runner fail-closed quality gate before any confirmatory run | Yes | Yes |
| F-10 | Statistical NO-GO | High | Confirmed defect | `PROSPECTIVE_METHOD_CORRECTIONS.md` §1; `stats_ac.py:202-243` | "`hac_andrews` Andrews bandwidth valid" | Extra square on `alpha_hat`; lag from replicate 0 reused across batch; raw residuals not score process; `x` unused | Defective, non-validated; size_valid results cannot establish validity of corrected Andrews | Prospective correction + new preregistration + fresh seeds | Yes | Yes |
| F-11 | Statistical NO-GO | High | Confirmed defect | `PROSPECTIVE_METHOD_CORRECTIONS.md` §1; `stats_ac.py:1307-1352` | "`hac_prewhiten` prewhitening valid" | Pooled φ across replications; double-counted `(1−φ)²` recoloring; quasi-differenced intercept erratum (1 at t=0, 1−φ at t≥1) | Defective, non-validated | Per-replication φ; correct intercept/slope variance | Yes | Yes |
| F-12 | Statistical NO-GO | High | Confirmed defect | `STAGE1_REAUDIT_ERRATA.md` §9.5 | "DWB corresponds to Shao (1996)" | Null-vs-CI distinction not established; null path pools ρ + global RMS divisor | Realized DWB validity unknown (forbidden to test) | Matched kernel; uncoupled null path; prospective validation | Yes | Yes |
| F-13 | Statistical NO-GO | High | Confirmed defect | `PROSPECTIVE_METHOD_CORRECTIONS.md` §1 | "Block-wild preserves serial covariance" | Independent per-time multipliers annihilate serial covariance (`E[v_t v_s]=0` for t≠s) | Degenerates to iid wild bootstrap in second-order structure | Block-level multiplier redesign required | Yes | Yes |
| F-14 | Statistical NO-GO | Medium | Confirmed defect | `STAGE1_REAUDIT_ERRATA.md` §9.6 | "Finite-B idealized quantile claims valid on real bootstrap-t" | Idealized `p_eff`/`ΔC` bounds properly limited; real bootstrap-t finite-B magnitude unknown | Real finite-B effect unverified (restricted computation not permitted) | Characterize analytically; allow for in protocol; do not claim empirical magnitude | Yes | Yes |
| F-15 | Statistical NO-GO | Medium | Confirmed defect | `STAGE1_REAUDIT_ERRATA.md` §9.3; `dgp_ac.py:224-241` | "`AC-N11` n=300 is a valid n=300 CI-coverage witness" | `dgp_ac.py` constructs shape `(R, 2n, 2)` via concatenation (2n=600 pooled rows); metadata records n=300 | Static fact separated from unestablished coverage impact | Exclude N11 from acceptance family pending owner redesign decision | Yes | Yes |
| F-16 | Statistical NO-GO | Medium | Confirmed defect | `STAGE1_REAUDIT_ERRATA.md` §9.4 | "MC band membership = equivalence/validity" | Frozen MC band `[l ± 1.96√(l(1−l)/N)]` is non-rejection only; falling inside establishes "not rejected at ≈5%", not validity | Descriptive-only; not a certificate of validity | Owner-approved equivalence test/margin; not equivalence | Yes | Yes |
| F-17 | Statistical NO-GO | Medium | Confirmed defect | `STATISTICAL_FINDINGS_REGISTER.md` F-17 | "Family/cell/series can be conflated" | `evaluate_series_pair()` returns BLOCKED/OWNER DECISION REQUIRED when no interpretation authorized | Fail-closed correct; no arbitrary tie-breaking | Owner selects A/B interpretation (same-witness vs independent) | Yes | Yes |
| F-18 | Statistical NO-GO | Low | Verified correct | `STAGE1_REAUDIT_ERRATA.md` §9.7; frozen prereg §10 | "Holm–Bonferroni controls false acceptance for CI coverage" | Correctly documented as controlling false REJECTION, not false ACCEPTANCE; prereg declines to import into CI-coverage acceptance | None — correctly handled | None | No | No |
| F-19 | Stage 1.5 | Low | Previously identified and correctly handled | `candidate_task_manifest.json`; `AC11_RELEASE_LOCK.json` | "`canonical_task_manifest_hash()` certifies actual manifest" | Schema mismatch: canonical hash requires `beta1_true`, manifest uses `beta1`; structural hash rejects actual artifact (fail-closed) | `task_manifest_hash = NOT CERTIFIABLE`; semantic hash `941143d6...` reproducible | Harmonize schema in approved manifest; certify content + semantic hash | Yes | Yes |
| F-20 | Statistical NO-GO | Low | Confirmed defect | `STATISTICAL_FINDINGS_REGISTER.md` F-20; `c06_feasible_variants_dev_corrected.py:247` | "C06-B SE differs ~26× on identical data" | Actual ratio is 1.25980685, not ×26; I01 helper unpacking fixed (`beta, u, w_final, score, bread_irls, jac_bread`) | C06-B remains dev-only/unverified; not promoted | Do not promote C06-B; require new evidence before any claim | Yes | Yes |
| NF-NEW-01 | Documentation | Low | Newly discovered omission | `STATISTICAL_FINDINGS_REGISTER.md` lines 12, 28; `STAGE1_REAUDIT_FINDING_DISPOSITION.md` line 40 | Stale pre-Stage-1.5 wording superseded by errata | F-20 still reads "SE differ ~26×" (superseded by 1.25980685); F-04 lacks 278 vs 65/188 clarification; NF-13 reads "post-push blob-byte verification pending" (now verified 51/51) | No impact on decisions (superseded by additive errata) | Add cross-reference note in next erratum sweep (optional) | No | No |
| NF-NEW-02 | Runtime | Low | Newly discovered omission | `remediation/guardrails.py:86,102,141` | "Secondary helper parameters fully type-validated" | `bool` not rejected before `isinstance(x, int)`/`isinstance(x, (int,float))` checks (bool subclasses int in Python) in `threshold`, `covered`/`total`, `cov`/`valid`/`invalid`/`total` | Only matters if `guardrails.py` reused as production code; currently diagnostic-only, not imported by `corrected_candidate/` | Reject `isinstance(..., bool)` before any production integration | No | No (only if reused as production) |

---

## Status Summary

| Status | Count | IDs |
|--------|-------|-----|
| Verified correct | 2 | F-01, F-02, F-18 |
| Confirmed defect | 18 | F-03–F-20 |
| Previously identified and correctly handled | 4 | F-01, F-02, F-07, F-18, F-19 |
| Newly discovered omission | 2 | NF-NEW-01, NF-NEW-02 |
| Unresolved (by design — owner decisions) | — | CLAIM-D1–D4 margins/N; GOV-DQ1–DQ5; OD-1–OD-5 |

### Severity distribution
- Critical: 0
- High: 4 (F-10, F-11, F-12, F-13 — all prospective-method defects, none block owner-decision stage)
- Medium: 11 (F-03, F-04, F-05, F-06, F-09, F-14, F-15, F-16, F-17, F-20)
- Low: 5 (F-01, F-02, F-08, F-19, NF-NEW-01, NF-NEW-02)

### Materiality assessment
All High-severity findings (F-10–F-13) are **prospective method defects** — they block statistical validation claims but do **not** block the owner-decision stage, because the brief correctly isolates them as requiring prospective protocol corrections. No finding changes the previous critic's fundamental NO-GO conclusion; several (F-03, F-04, F-05) correct and strengthen it.
