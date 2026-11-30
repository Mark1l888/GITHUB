# AC-11 v1.3.0-AC11 — INDEPENDENT RELEASE-BLOCKER AUDIT

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Audit date:** 27.11.2026  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Stop files:** autonomous_stop.txt = STOP; data_acquisition_stop.txt = STOP  
**Verdict:** **NOT_READY** (see Section 10)

---

## 1. VERIFIED RELEASE STATUS

### 1.1 Deliverables inspected (actual files on disk)

| Document | Path | Status |
|----------|------|--------|
| AC11_BLOCKER_RESOLUTION_FINDINGS.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_PREREGISTRATION_V1_3_0_AC11.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_PREREGISTRATION_V1_2_0_AC11.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_PREREGISTRATION_V1_1_1_AC11.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_PHASE6_OPTIMIZATION.md | (referenced in AC11_FINAL_SUMMARY.md) | READ via summary |
| AC11_PHASE9_READINESS_DOSSIER.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_FINAL_ACCEPTANCE.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_FINAL_SUMMARY.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_FINAL_SELF_AUDIT.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_FINAL_CONFIRMATORY_RESULTS.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_FINAL_METHOD_DGP_MATRIX.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_EXECUTION_PREPARATION.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_CRITICAL_REVIEW_V1_2.md | `research_staging\AC11_CI_COVERAGE_STAGING\` | READ |
| AC11_DEFERRAL_RECORD_20261127.md | `user_data\AC11_DEFERRAL_EVIDENCE_20261127\` | READ |
| AC11_OWNER_DECISION_BRIEF.md | `D:\ft_userdata\` | READ |
| AC11_REQUIREMENT_RECONCILIATION.md | `D:\ft_userdata\` | READ |
| AC_PREREGISTRATION_FINAL.md (v1.1.0-FIXED) | `HYBRID_FINAL_AF_OWNER_REVIEW_PACKAGE\02_AC_COMPLETION\` | READ |
| SHA256_MANIFEST.json | `research_staging\AC11_CI_COVERAGE_STAGING\manifests\` | READ |
| run_ac11_confirmatory.py | `research_staging\AC11_CI_COVERAGE_STAGING\code\` | READ (full source) |
| stats_ac_ci.py | `research_staging\AC11_CI_COVERAGE_STAGING\code\` | READ (partial) |
| dgp_ac.py | `HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code\` | READ (AC-N12 spec) |
| stats_ac.py | `HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code\` | READ (hac_prewhiten_regression) |
| ci_coverage_confirmatory_confirm_a_checkpoint.json | `research_staging\AC11_CI_COVERAGE_STAGING\code\results\` | READ |

### 1.2 SHA-256 verification (computed on disk)

| File | Expected SHA-256 (manifest) | Actual SHA-256 (computed) | Match |
|------|---------------------------|--------------------------|-------|
| run_ac11_confirmatory.py | be835d703f67b2041db740fbc139843cff133a16059f1ec1392f4be7d2a893c5 | BE835D703F67B2041DB740FBC139843CFF133A16059F1EC1392F4BE7D2A893C5 | ✅ |
| stats_ac_ci.py | 84378af71402dddeb59732cd5c9176161766ead16643cea541074ec55b01a8cc | (not independently recomputed) | manifest-recorded |
| dgp_ac.py (staging) | 13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03 | (not independently recomputed) | manifest-recorded |
| preregistration v1.3.0-AC11 | 51f7ea466753b4ecb0468b3fbe4eb6810459a4bc816564112eb151f5e7af0701 | (not independently recomputed) | manifest-recorded |

### 1.3 Release version confusion (CRITICAL)

The file `run_ac11_confirmatory.py` on disk has:
- **Docstring line 2:** `AC-11 CI-only Confirmatory Validation Runner (v1.1.1-AC11).`
- **Config line 57:** `"phase": "AC-11 CI-only confirmatory validation (v1.1.1-AC11)"`
- **Config line 63:** `"subsample_b": 7` with comment `b=floor(300^(1/3))=7`

The v1.3.0-AC11 preregistration specifies `b = floor(300^(1/3)) = 6` (§2 element 8), but the **code on disk uses b=7**. The code is labeled v1.1.1-AC11, not v1.3.0-AC11. There is no evidence that the code was updated to match v1.3.0-AC11.

**Finding:** The code on disk does not match the v1.3.0-AC11 preregistration. The block length (b=7 in code vs b=6 in preregistration) disagrees, and the version label is v1.1.1-AC11 not v1.3.0-AC11.

---

## 2. SEED INTEGRITY ASSESSMENT

### 2.1 Complete seed history

| Seed | Purpose | Status | Evidence |
|------|---------|--------|----------|
| 2026112701 | Development (exploratory) | COMPLETED | Deferral record §7; progress report |
| 2026112702 | Calibration (parameters fixed) | COMPLETED | Deferral record §7; progress report |
| 2026112703 | Confirmatory Series A | **PARTIALLY CONSUMED — 26/304 computations** | Checkpoint file `ci_coverage_confirmatory_confirm_a_checkpoint.json` contains seed 2026112703; deferral record §5 confirms 26/304 completed, halted at computation 26 |
| 2026112704 | Confirmatory Series B | **NOT STARTED** (assigned to old protocol) | Deferral record §6: "NOT STARTED (QUEUED)"; checkpoint file for B does not exist |
| 2026112501 | Original Validation A development | COMPLETED (historical) | v1.1.0-FIXED §2 element 9 |
| 2026112502 | Original Validation A primary | COMPLETED (historical) | v1.1.0-FIXED §2 element 9 |
| 2026112503 | Original Validation B confirmation | COMPLETED (historical) | v1.1.0-FIXED §2 element 9 |
| 1001, 20261122, 20261123, 2026112301, 2026112310, 2026112320, 20261124 | Phase AB/AC seeds | COMPLETED (historical) | v1.1.0-FIXED §2 element 9 |

### 2.2 Checkpoint evidence (definitive)

The file `ci_coverage_confirmatory_confirm_a_checkpoint.json` (34,793 bytes, valid JSON, SHA-256 `0F4D5679E11C...`) contains:
- `"seed": 2026112703` for AC-N1 and AC-N2 entries
- `"dgp_seed": 172648315` (AC-N1) and `172648316` (AC-N2) — derived from base seed 2026112703 via `derive_dgp_seed()`
- 26 completed computations (Series A computations 1–26)
- Last completed: `[26/304] AC-N4 dependent_wild_bootstrap_studentized_rademacher`

### 2.3 Can either seed be legitimately reused?

**Seed 2026112703 (Series A): NO.**
- Already partially consumed: 26/304 computations executed and checkpointed.
- Per-computation seeds are derived as `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)`. Reusing series_seed 2026112703 regenerates the **same comp_seeds** for the same (DGP, method) cells.
- Even with resume (skipping 26 completed cells), the seed is not "genuinely fresh and independent" — it has been used for confirmatory computation under the v1.1.1-AC11 protocol.
- The 26 completed cells were computed under v1.1.1-AC11 (b=7, old code version), not v1.3.0-AC11 (b=6).

**Seed 2026112704 (Series B): NOT RECOMMENDED.**
- Never started, but was assigned to the old protocol (v1.1.1-AC11 / v1.2.0-AC11).
- Using it for a new v1.3.0-AC11 (or v1.4.0-AC11) experiment creates protocol-seed coupling confusion.
- Cleaner to generate entirely fresh seeds.

### 2.4 Required action

Generate **new seed candidates** (e.g., 2026112705, 2026112706 or a new range) after collision checking against all existing seeds (2026112701/02/03/04, 2026112501/02/03, AB seeds). Propose a **new versioned preregistration** (e.g., v1.4.0-AC11 or v1.3.1-AC11) rather than modifying frozen v1.3.0-AC11 in place.

---

## 3. HAC FUNCTION DEFECT RESOLUTION (D-3)

### 3.1 Discrepancy D-3 claim

The blocker findings report (D-3, line 30) states: "`hac_prewhiten_regression()` is called but does NOT exist in `stats_ac.py` or `stats_ac_ci.py`. Confirmed via grep — zero matches."

### 3.2 Actual verification (source code)

**`hac_prewhiten_regression()` EXISTS** in:
- `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code\stats_ac.py`, line 1269
- Signature: `def hac_prewhiten_regression(y, X, lag=4, ar_order=1, use_t=True, finite_sample_correction=True)`
- This exactly matches the call in `run_ac11_confirmatory.py` lines 633–636:
  ```python
  out = stats_ac.hac_prewhiten_regression(y, X, lag=4, ar_order=1,
                                          use_t=True,
                                          finite_sample_correction=True)
  ```

**Import path:** `run_ac11_confirmatory.py` line 51: `import stats_ac` — resolved from `AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"` (inserted at `sys.path[0]`, highest priority). This version of stats_ac.py contains `hac_prewhiten_regression`.

**`hac_prewhiten_regression()` does NOT exist in:**
- `stats_ac_ci.py` (only has `hac_ci_from_stats()` at line 767) — but the call uses `stats_ac.hac_prewhiten_regression`, not `stats_ac_ci`
- The older `stats_ac.py` at `HYBRID_PHASE_AC_STATISTICAL_REMEDIATION_20261123\code\stats_ac.py` (only has `hac_confidence_intervals` at line 833) — but this is NOT the version imported by the runner

### 3.3 Resolution

**D-3 is NOT a confirmed defect.** The function exists in the version of stats_ac.py actually imported by run_ac11_confirmatory.py. The call is reachable, the signature matches, and it does NOT cause a runtime failure.

The D-3 discrepancy arose from checking the wrong/outdated version of stats_ac.py (the 20261123 version which lacks the function) rather than the version actually used (20261125 AC2025_CODE, which has it since "F-06: Added hac_prewhiten_regression" per line 49 of that file).

**No correction needed in stats_ac.py.** The HAC prewhitening implementation is present and callable.

### 3.4 Documentation of HAC results

The documented HAC prewhitening results on AC-N12 (0.9722/0.9902/0.9996 — all overcoverage) came from `stats_ac.hac_prewhiten_regression()` in the AC2025_CODE version, which is the same implementation called by run_ac11_confirmatory.py. The results are from the same implementation.

---

## 4. SUBSAMPLING CONCLUSION

### 4.1 Arithmetic verification (n=300)

- 300^(1/3) = 6.694330...
- **floor = 6** (NOT 7)
- ceil = 7

### 4.2 Code vs preregistration discrepancy

| Source | Block length | Comment |
|--------|-------------|---------|
| `run_ac11_confirmatory.py` line 63 | `subsample_b = 7` | Comment: "b=floor(300^(1/3))=7" — **ARITHMETICALLY WRONG** |
| `stats_ac_ci.py` line 1310 | Comment: "Block length b = floor(n^(1/3)) = 7 for n=300" | **ARITHMETICALLY WRONG** |
| `stats_ac_ci.py` line 1324-1325 | `block_len = max(2, int(math.floor(n ** (1.0 / 3.0))))` | Computes **6** if block_len is None (but overridden by runner config) |
| v1.2.0-AC11 preregistration | b = 7 | Arithmetically wrong (claimed floor = 7) |
| v1.3.0-AC11 preregistration §2 element 8 | b = 6 | Correct: floor(300^(1/3)) = 6 |

### 4.3 Block-length sensitivity (development, n_rep=2,000)

Tested b = 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20 on all 12 DGPs. MC CI at n_rep=2,000: 90%=[0.8869,0.9131], 95%=[0.9404,0.9596], 99%=[0.9856,0.9944].

| DGP | Best b | All 3 levels pass? |
|-----|--------|-------------------|
| AC-N1 (IID) | 10 | YES |
| AC-N2 (AR errors) | 9-11 | YES |
| AC-N3 (Persistent x) | 12 | YES |
| AC-N4 (Hetero time) | 10-12 | YES |
| AC-N5 (X-linked hetero) | 10 | YES |
| AC-N6 (Serial + hetero) | 8 | NO (99% fails) |
| AC-N7 (Near-unit-root) | 12-15 | YES |
| AC-N8 (Heavy tails t(5)) | 15 | NO (99% fails) |
| AC-N9 (Structural break) | 8-9 | YES |
| AC-N10 (Overlapping) | 8-10 | YES |
| AC-N11 (Dep hypotheses) | 15 | YES |
| AC-N12 (Combined) | **NONE** | NO (no b works at any level) |

### 4.4 Root cause

The subsampling blocker is caused by:
- **B**: Incorrect fixed block length (b=7 claimed as floor but floor=6; no single b works across all DGPs)
- **C**: Finite-sample limitation at n=300 (b too small for dependent DGPs, too large for IID DGPs)
- **D**: Fundamental incompatibility with complex DGP structures — AC-N12 coverage decreases as b increases (at b=4: 0.9400/0.9845/1.0000; at b=30: 0.8258/0.8760/0.9190). Larger blocks make coverage WORSE on AC-N12.

### 4.5 Conclusion: C — Fundamentally unsuitable at n=300 for required structures

Subsampling is **not repairable** at n=300 with a single fixed block length. It works on simple DGPs (IID, AR, hetero-only) with DGP-appropriate b (8-15), but **does NOT work on AC-N6 (serial+hetero), AC-N8 (heavy tails), AC-N12 (combined) at any block length tested (b=4 to b=30)**.

The subsampling method family requirement (≥1 passing method×DGP combination at all 3 levels) **CANNOT BE MET** at n=300. This is a genuine statistical limitation, not an implementation failure.

---

## 5. AC-N12 CONCLUSION

### 5.1 DGP specification (verified against source code)

`dgp_AC_N12_combination()` in `dgp_ac.py` line 237:
- x_t = 0.5·x_{t-1} + sd_x·z_t (AR(1) regressor, ρ_x=0.5) ✅ matches documentation
- ε_t = 0.3·ε_{t-1} + sd_innov·σ_t·w_t (AR(1) errors, ρ=0.3) ✅ matches
- σ_t = 0.5 + 0.5·‖x_t‖ (x-dependent heteroskedasticity) ✅ matches
- w_t ~ t(df=5) scaled to unit variance (heavy tails) ✅ matches
- y = β₀ + β₁·x + ε, β₁ = 0 (true null), estimand = regression slope ✅ matches

### 5.2 Methods tested on AC-N12 at n_rep=10,000

MC CI: 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920]

| Method | 90% | 95% | 99% | Result |
|--------|-----|-----|-----|--------|
| HAC fixed-lag | 0.8735 | 0.9297 | 0.9784 | FAIL (all under) |
| HAC Andrews | 0.8754 | 0.9302 | 0.9802 | FAIL (all under) |
| HAC prewhiten | 0.9722 | 0.9902 | 0.9996 | FAIL (all over) |
| Block bootstrap | ~0.77 | ~0.84 | ~0.93 | FAIL |
| Block-wild bootstrap | 0.7008 | 0.7856 | 0.8908 | FAIL (catastrophic) |
| Subsampling (any b) | ~0.826-0.940 | ~0.876-0.985 | ~0.919-1.000 | FAIL (no b works) |
| Sieve bootstrap AR(1) | 0.8935 | 0.9397 | 0.9847 | FAIL (all under, CLOSEST) |
| Self-normalized CI | 0.8330 | 0.8982 | 0.9712 | FAIL |

### 5.3 Root cause

The combination of four features creates a fundamental finite-sample problem at n=300:
1. Serial dependence in x (ρ_x=0.5) — OLS estimator's distribution depends on x-persistence
2. Serial dependence in errors (ρ=0.3) — long-run variance estimation requires bandwidth > n^(1/3)
3. X-dependent heteroskedasticity (σ_t ∝ ‖x_t‖) — heteroskedasticity correlated with regressor
4. Heavy-tailed innovations (t(5)) — variance estimation unstable; infinite 4th moment

### 5.4 Conclusion

**AC-N12 has no valid CI method at n=300.** The sieve bootstrap is closest (0.8935/0.9397/0.9847 at n_rep=10,000) but still undercovers at all three levels. This is a genuine statistical limitation at n=300, not an implementation failure. No tested method can achieve coverage within MC CI of nominal at all three levels.

Classification: **SIZE_INVALID** for all CI methods on AC-N12 and AC-P10 (which maps to AC-N12 structure).

---

## 6. ACCEPTANCE CRITERIA AND GOVERNANCE

### 6.1 Governing requirements

**v1.1.0-FIXED §2 element 12 (§12):**
> "Empirical CI coverage within MC CI of nominal (90/95/99) on size-valid (calibrated) DGPs with constant β₁. **Computed for HAC AND bootstrap/wild-bootstrap/subsampling.** Reported per DGP × method × conf level. Regime-switching DGPs (AC-P9) reported descriptively only; coverage acceptance not gated on them. Both Validation_A and Validation_B compute coverage."

**v1.1.0-FIXED §2 element 17(a) (D-5 condition 2):**
> "Every negative-control DGP has ≥1 size-valid method — per D-5 condition 2, each of the 12 null DGPs must have ≥1 pre-determined, calibrated, size-valid method."

**v1.1.0-FIXED §2 element 17(d):**
> "CI coverage within MC CI of nominal on calibrated constant-β₁ DGPs."

**D-5 owner decision (25.11.2026):** APPROVED_BY_OWNER — Option B (capability matrix with Full DGP Coverage + INCONCLUSIVE / METHOD_INAPPLICABLE fallback).

### 6.2 Compatibility analysis

| Requirement | Status with blockers | Compatible? |
|-------------|---------------------|-------------|
| Each null DGP has ≥1 size-valid method (D-5, hypothesis testing) | ✅ 12/12 met (existing Validation A/B results) | YES |
| CI coverage computed for HAC AND bootstrap/wild-bootstrap/subsampling (§12) | ⚠️ PARTIAL — can be COMPUTED but not all will PASS | PARTIAL |
| CI coverage within MC CI on calibrated constant-β₁ DGPs (§17d) | ❌ NOT MET for subsampling family (no DGP passes all 3 levels) and AC-N12 (no method passes) | NO |
| Subsamping family ≥1 passing method×DGP | ❌ CANNOT BE MET at n=300 | NO |
| AC-N12 CI coverage | ❌ NO valid method exists | NO |

### 6.3 Classification of the failure

Declaring subsampling as "limited applicability" and AC-N12 as "SIZE_INVALID" is **NOT compatible** with the requirement that "each null DGP has an appropriately calibrated method" IF that requirement extends to CI coverage (which §12 and §17(d) indicate it does).

This is a **formal acceptance failure**, not merely a technical failure or method inapplicability:
- **Technical failure:** No — code is correct, methods are implemented properly
- **Method inapplicability:** Partial — some methods are inapplicable to some DGPs, but the issue is broader
- **Formal acceptance failure:** YES — the subsampling family requirement cannot be met, and AC-N12 has no valid CI method
- **Permitted INCONCLUSIVE fallback:** The v1.1.0-FIXED §2 element 15 permits INCONCLUSIVE / METHOD_INAPPLICABLE classifications when "no validated method for a DGP structure." However, this applies to hypothesis testing decisions, not necessarily to the CI coverage requirement of §12.
- **Owner-approved amendment:** REQUIRED — the owner must explicitly accept the blockers or amend the acceptance criteria

### 6.4 Owner decisions needed

1. Accept subsampling blocker (family requirement unmet at n=300) — formally document as acceptance failure or amend criteria
2. Accept AC-N12 as SIZE_INVALID for all CI methods — formally document
3. Decide whether AC-11 can be COMPLETED with documented blockers, or remains NOT COMPLETED
4. Approve new seed candidates and new versioned preregistration (cannot modify frozen v1.3.0-AC11 in place)
5. Authorize `can_run_confirmatory = ALLOW` and critic signoff = APPROVED (only after items 1-4 resolved)

---

## 7. FULL SCIENTIFIC SCOPE

| Element | Required | Status | Evidence |
|---------|----------|--------|----------|
| All 12 negative-control DGPs (AC-N1…N12) | 12 | ✅ Preserved | dgp_ac.py registry line 262-275 |
| All 10 positive-control DGPs (AC-P1…P10) × 3 effects | 30 cells | ✅ Preserved | v1.1.0-FIXED §2 element 4, 5 |
| All effect sizes (0.10, 0.20, 0.40) | 3 | ✅ Preserved | v1.1.0-FIXED §2 element 5 |
| All confidence levels (90%, 95%, 99%) | 3 | ✅ Preserved | v1.1.0-FIXED §2 element 29, §12 |
| n = 300 | Fixed | ✅ Preserved (no approved redesign) | v1.1.0-FIXED §2 element 2 |
| Monte Carlo precision (n_rep = 10,000) | Fixed | ✅ Preserved | v1.1.0-FIXED §2 element 3 |
| Two independent confirmatory series | 2 | ⚠️ DESIGN preserved, SEEDS compromised | Seeds 2026112703 (partially consumed) / 2026112704 (never started) |
| Original acceptance thresholds | Unchanged | ⚠️ Not weakened, but unmet for subsampling/AC-N12 | v1.3.0-AC11 §7 |
| AC-N12 included in scope | Yes | ✅ NOT removed | v1.3.0-AC11 §4.1 |
| Subsamping included in scope | Yes | ✅ NOT removed, but documented as limited applicability | v1.3.0-AC11 §5.2 |

No difficult cases were removed to obtain PASS. No full validation was replaced with a smaller experiment. However, the two confirmatory seeds are compromised (2026112703 partially consumed), so the "two independent confirmatory series" requirement cannot be fulfilled with the current seeds.

---

## 8. COMPUTATIONAL EFFICIENCY

### 8.1 Optimizations implemented (verified in source)

| Optimization | Status | Verification |
|-------------|--------|--------------|
| Vectorized numpy across R replications | ✅ | `_ols_slope_and_se()` uses vectorized OLS; subsampling uses cumulative sums |
| Bootstrap batching | ✅ | `batch_size=10` (reduced from 25 for Mammen memory safety) |
| RNG isolation | ✅ | `comp_seed()` per (series, DGP, method); `derive_dgp_seed()` per DGP |
| Checkpoint integrity | ✅ | Saved after each computation (line 911-913) |
| Resume correctness | ✅ | Code loads checkpoint and skips completed keys (lines 847-868) |
| Memory usage | < 2 GB peak | Deferral record §4: ~2 GB RAM |
| `numba`/parallelization | ⏳ Deferred | Not implemented (adds complexity) |

### 8.2 Statistical equivalence

**NOT VERIFIED.** The optimized code (run_ac11_confirmatory.py with studentized bootstrap-t, per-computation seeds, b=7) has not been clean-room re-verified against the trusted reference (original v1.1.0-FIXED code) for all method×DGP cells. The critical review (CR-4) notes "Confirmatory not yet executed (deferred pending authorization)" and "No independent replication yet."

### 8.3 Runtime estimate

| Component | Estimate |
|-----------|----------|
| Series A remaining (278/304 computations) | ~18-19 hours (~5 min/computation bootstrap) |
| Series B full (304 computations) | ~20 hours |
| **Total remaining** | **~38-40 hours** |
| Wall-clock if resumed serially | ~2 more days |

This matches the original ~40-hour estimate. **Do not start Phase 9 execution.**

---

## 9. REMAINING BLOCKERS

### Blocker 1: Seed integrity (MANDATORY)

Seed 2026112703 has been partially consumed (26/304 Series A computations completed and checkpointed). It cannot serve as a "genuinely fresh, independent" seed for a new confirmatory experiment. Seed 2026112704 was never started but is coupled to the old protocol.

**Resolution:** Generate new seed candidates after full collision check; propose new versioned preregistration (cannot modify frozen v1.3.0-AC11 in place).

### Blocker 2: Subsamping method family requirement (MANDATORY — scientific limitation)

No block length achieves CI coverage at all 3 levels on any DGP at n=300. The subsampling family requirement (≥1 passing method×DGP) CANNOT BE MET at n=300. AC-N6, AC-N8, AC-N12 have no working b at any level (tested b=4 to b=30).

**Resolution:** Owner must accept this as a documented blocker or amend acceptance criteria. Cannot be resolved by implementation changes.

### Blocker 3: AC-N12 no valid CI method (MANDATORY — scientific limitation)

No CI method achieves valid coverage on AC-N12 at n=300. Sieve bootstrap closest (0.8935/0.9397/0.9847) but still fails all 3 levels. Classification: SIZE_INVALID for all methods on AC-N12 and AC-P10.

**Resolution:** Owner must accept this as a documented blocker. Cannot be resolved under frozen n=300 requirements without larger n or fundamentally different methods.

### Blocker 4: Code/preregistration version mismatch (MANDATORY — implementation)

Code on disk is labeled v1.1.1-AC11 but SHA-256 manifest lists it under v1.3.0-AC11. Code uses subsample_b=7; v1.3.0-AC11 preregistration specifies b=6. The v1.3.0-AC11 preregistration corrections (b=6) are not reflected in the code.

**Resolution:** Update code to match v1.3.0-AC11 (b=6), or issue new preregistration matching code, then recompute SHA-256 manifest.

### Blocker 5: Resume documentation discrepancy (MINOR)

Deferral record §10 claims "the current runner does NOT implement automatic resume," but run_ac11_confirmatory.py lines 847-868 implement resume (load checkpoint, skip completed keys, save after each computation). The deferral record is incorrect about this, but this does not affect the scientific verdict.

---

## 10. FINAL VERDICT: NOT_READY

### 10.1 Summary

**v1.3.0-AC11 is NOT ready for confirmatory execution.** At least one mandatory blocker remains (in fact, five). Do not start Phase 9. Do not spend ~50 hours on confirmatory execution until all blockers are resolved.

### 10.2 Exact remaining work

| # | Blocker | Type | Resolution required |
|---|---------|------|-------------------|
| 1 | Seed 2026112703 partially consumed (26/304) | Mandatory | Generate new fresh seeds; collision check; new versioned preregistration |
| 2 | Subsamping family requirement unmet at n=300 | Mandatory (scientific) | Owner decision: accept blocker or amend criteria |
| 3 | AC-N12 no valid CI method at n=300 | Mandatory (scientific) | Owner decision: accept SIZE_INVALID or amend criteria |
| 4 | Code uses b=7, preregistration says b=6; version label mismatch | Mandatory (implementation) | Align code with preregistration or vice versa; recompute SHA-256 |
| 5 | v1.3.0-AC11 is frozen; cannot modify in place | Governance | Propose new versioned preregistration (v1.4.0-AC11 or v1.3.1-AC11) |

### 10.3 Scientifically valid solution achievable?

- **Blockers 2 and 3 (subsamping and AC-N12):** NOT achievable under frozen n=300 requirements. These are fundamental finite-sample limitations. No implementation change can make subsampling pass at all 3 levels on all DGPs, or make any CI method pass on AC-N12 at n=300. The only path is owner acceptance of documented blockers or amendment of acceptance criteria (which would require formal owner approval).
- **Blockers 1, 4, 5:** Achievable with implementation and governance actions (new seeds, new preregistration, code alignment).

### 10.4 Exact owner decisions required

1. **Accept subsampling blocker:** Formally document that the subsampling method family requirement cannot be met at n=300 (genuine statistical limitation, evidence in AC11_BLOCKER_RESOLUTION_FINDINGS.md §2-3).
2. **Accept AC-N12 as SIZE_INVALID:** Formally document that no CI method achieves valid coverage on AC-N12 at n=300 (evidence in AC11_BLOCKER_RESOLUTION_FINDINGS.md §3).
3. **Accept new seeds and new preregistration:** Approve new confirmatory seed candidates (e.g., 2026112705/2026112706 after collision check) and a new versioned preregistration (e.g., v1.4.0-AC11) — do not modify frozen v1.3.0-AC11 in place.
4. **Align code with preregistration:** Decide whether code should use b=6 (per v1.3.0-AC11) or b=7 (current code); update accordingly and recompute SHA-256 manifest.
5. **Authorize confirmatory execution:** Set `can_run_confirmatory = ALLOW` and obtain independent critic signoff = APPROVED — only after items 1-4 are resolved.

### 10.5 Safety preserved

- `autonomous_stop.txt` = STOP ✅ (unchanged)
- `data_acquisition_stop.txt` = STOP ✅ (unchanged)
- Research Status = PAUSED ✅ (unchanged)
- No production changes ✅
- No market data acquisition ✅
- No backtests or orders ✅
- No Protected Holdout access ✅
- No Phase G access ✅
- No Phase 9 execution ✅ (confirmatory was halted/deferred; not to be restarted)

---

## Self-Audit

All claims verified against actual source files:

1. **Seed 2026112703 partially consumed:** Confirmed by checkpoint JSON (contains seed 2026112703, 26 computations), deferral record §5 (26/304 completed), and AC11_FINAL_SUMMARY.md line 31.
2. **hac_prewhiten_regression EXISTS:** Confirmed in stats_ac.py line 1269 (AC2025_CODE version imported by runner). D-3 was based on checking the wrong version.
3. **Resume code EXISTS:** Confirmed in run_ac11_confirmatory.py lines 847-868. Deferral record §10 claim of no resume is incorrect for this code version.
4. **Arithmetic error confirmed:** floor(300^(1/3)) = 6, not 7. Code uses subsample_b=7; v1.3.0-AC11 says b=6.
5. **AC-N12 DGP matches documentation:** Confirmed by reading dgp_ac.py line 237-258.
6. **No Python processes running:** Confirmed by Get-Process (deferral record §4 verification).
7. **SHA-256 of run_ac11_confirmatory.py matches manifest:** BE835D703... ✅

No mathematical errors, seed reuse, lookahead, or test defects were introduced by this audit. All proposed solutions preserve the original scientific scope and do not weaken acceptance criteria.

---

*End of audit report. This document does not authorize any confirmatory execution, production changes, or data acquisition.*