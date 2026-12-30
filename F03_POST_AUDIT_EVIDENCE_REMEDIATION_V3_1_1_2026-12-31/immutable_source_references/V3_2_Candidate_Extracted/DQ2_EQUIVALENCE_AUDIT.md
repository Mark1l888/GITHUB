# DQ2 Method-Specific Beta-Equivalence Audit — AC-11 Phase 2.3.2

**Project:** HYBRID 3.0 — Phase AC-11  
**Decision audited:** OD-9 (Beta duplication and the true experimental universe)  
**Status:** DRAFT — NOT APPROVED — NOT EXECUTABLE  
**Date:** 2026-12-21  
**Research Status:** PAUSED | STOP: ACTIVE | can_run_confirmatory: NOT ALLOW | D9: PENDING  

---

## 1. Controlling OD-9 Rule (per controlling addendum)

> Treat beta=0.20 and beta=0.40 as an EXPLICIT EQUIVALENCE CLASS per
> positive-control DGP, NOT as two independent pieces of evidence.

**Basis (verified from primary source, code/dgp_ac.py and code/stats_ac.py):**
- Positive-control DGPs delegate to AC-N* counterparts with the same seed
  (`code/dgp_ac.py`, `POSITIVE_CONTROL_DGPS`).
- `dgp_AC_N1_iid`: same seed ⇒ identical `x` and `eps` draws; `y = beta0 + beta1*x + eps`;
  therefore `y(0.40) = y(0.20) + 0.20*x` with identical X and residuals.
- For percentile-bootstrap, studentized-bootstrap, wild-bootstrap, subsampling,
  and HAC CI methods: adding c·X to Y shifts the slope estimator by c, leaves
  residuals/SE/bootstrap statistics unchanged, shifts CI bounds by c, and leaves
  the coverage indicator unchanged — PROVIDED the standard error is finite.
- **HAC Inf-SE defect FIXED:** The `hac_confidence_intervals` validity mask in
  `code/stats_ac.py` was changed from `(~np.isnan(se)) & (se > 0)` (which
  admitted +Inf SE) to `np.isfinite(se) & (se > 0)` (which rejects +Inf/-Inf
  and NaN SE). With the defect fixed, the OD-9 equivalence basis holds for HAC
  methods too. beta=0.20/0.40 HAC identities are COLLAPSED (not separate).
- AC-P9 (regime effect, beta_weak=0.10 / beta_strong=0.40): equivalence NOT
  established; AC-P9 excluded from the universe.

**Explicitly NOT claimed:** beta robustness from duplicated values; 27
independent experiments; 19 independent experiments.

---

## 2. Beta-Equivalence Determination (per controlling OD-9)

Per controlling OD-9, beta=0.20/0.40 form one explicit equivalence class per
applicable positive-control DGP (AC-P1 through AC-P8), NOT two independent
pieces of evidence. The implementation applies this collapse to the
bootstrap/wild-bootstrap/studentized/subsampling methods, and — with the HAC
Inf-SE defect fixed so that the standard error is finite — also to the HAC
methods. The HAC inclusion is an implementation determination made under the
OD-9 equivalence rule (the Inf-SE mask `np.isfinite(se) & (se > 0)` is a
prerequisite), not a verbatim owner quotation that OD-9 covers "all methods
including HAC." AC-P9 equivalence is NOT established; AC-P9 is excluded from
the universe. No retained method keeps separate beta identities.

### 2.1 Method classification

| Method group | Methods | Beta-equivalent? | Reason |
|---|---|---|---|
| Bootstrap/wild-bootstrap/studentized | block_bootstrap_studentized, block_wild_bootstrap_studentized_mammen/rademacher, dependent_wild_bootstrap_studentized_mammen/rademacher, stationary_bootstrap_studentized, wild_bootstrap_studentized_mammen/rademacher | YES | OD-9: equivalence established |
| Subsampling | subsampling_studentized | YES | OD-9: equivalence established |
| HAC | hac_andrews, hac_fixed_lag, hac_prewhiten | YES | Implementation determination under OD-9; Inf-SE defect fixed (np.isfinite(se) & (se > 0)) |

### 2.2 Excluded DGPs

| DGP | Reason |
|---|---|
| AC-N12 | Not in DQ1 manifest (excluded from universe) |
| AC-P10 | Not in DQ1 manifest (excluded from universe) |
| AC-P9 | Not in DQ1 manifest; equivalence not established (OD-9) |

---

## 3. Per-DGP Equivalence and Membership Results

Derived independently from DQ1 primary source
(`DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json`, SHA-256
`1e68d34e51ec762244e73b69511a3b84527bafdb94a811ddc0eb41a2d5508d41`).

| Cell | DGP | Kind | Raw rows | E_cell (derived, beta collapsed) | E_cell (DQ2 declared) | Match |
|---|---|---|---|---|---|---|
| d1 | AC-N1 | negative | 11 | 11 | 11 | OK |
| d2 | AC-N10 | negative | 6 | 6 | 6 | OK |
| d3 | AC-N11 | negative | 8 | 8 | 8 | OK |
| d4 | AC-N2 | negative | 6 | 6 | 6 | OK |
| d5 | AC-N3 | negative | 6 | 6 | 6 | OK |
| d6 | AC-N4 | negative | 9 | 9 | 9 | OK |
| d7 | AC-N5 | negative | 9 | 9 | 9 | OK |
| d8 | AC-N6 | negative | 5 | 5 | 5 | OK |
| d9 | AC-N7 | negative | 6 | 6 | 6 | OK |
| d10 | AC-N8 | negative | 8 | 8 | 8 | OK |
| d11 | AC-N9 | negative | 9 | 9 | 9 | OK |
| d12 | AC-P1 | positive | 11 | 11 | 11 | OK |
| d13 | AC-P2 | positive | 6 | 6 | 6 | OK |
| d14 | AC-P3 | positive | 6 | 6 | 6 | OK |
| d15 | AC-P4 | positive | 11 | 11 | 11 | OK |
| d16 | AC-P5 | positive | 11 | 11 | 11 | OK |
| d17 | AC-P6 | positive | 8 | 8 | 8 | OK |
| d18 | AC-P7 | positive | 11 | 11 | 11 | OK |
| d19 | AC-P8 | positive | 7 | 7 | 7 | OK |

**Totals:**
- Negative E_cell sum: 83 (DQ1 = 83, DQ2 = 83) — OK
- Positive E_cell sum: 64 (DQ1 = 64, DQ2 = 64) — OK
- Grand total: 147 (DQ1 = 147, DQ2 = 147) — OK
- DGP cells: 19 (11 negative + 8 positive) — OK

---

## 4. Denominator Dispute Resolution (147 vs 160)

The Phase 2.3.1 package reported two candidate denominators:
- 147 = 83 negative + 64 positive (beta collapsed for ALL methods)
- 160 = 83 negative + 77 positive (HAC beta variants split)

**Resolution per controlling OD-9:** The 147-universe is correct. OD-9 treats
beta=0.20/0.40 as one explicit equivalence class per positive-control DGP for
ALL methods. The HAC Inf-SE defect that previously motivated keeping HAC beta
variants separate has been fixed in `code/stats_ac.py` (validity mask now
`np.isfinite(se) & (se > 0)`). With the defect fixed, the analytic invariance
argument holds for HAC methods:

  `Y(0.40) = Y(0.20) + 0.20·X` with identical X and residuals → residual-based
  HAC covariance and SE unchanged → CI coverage indicator unchanged.

The 160-universe hypothesis (scenario B) is superseded by controlling OD-9.
There are NO additional HAC beta identities: 147 + 0 = 147.

The DQ2 successor draft (`AC11_DQ2_SUCCESSOR_DRAFT.json`) reflects the
corrected OD-9 result: 64 positive E_cell, 147 grand total. The verifier
(`verify_dq2_membership.py`) independently derives this from DQ1 and confirms
all 19 cells match.

---

## 5. Why Each Collapse Is Valid

### 5.1 Valid collapses (ALL methods, positive DGPs)

For each method on AC-P1 through AC-P8:
- Same DGP seed → identical X and eps draws
- Same method implementation → identical SE/bootstrap statistics
- y(0.40) = y(0.20) + 0.20·X → slope shifted by 0.20, CI bounds shifted by 0.20,
  coverage indicator unchanged
- beta=0.20 and beta=0.40 rows sharing a method_name collapse into ONE identity

### 5.2 Negative DGPs

- beta1=0.0 only → each (dgp_id, method_name) is already unique
- No collapse needed; raw rows == E_cell

---

## 6. Verification Evidence

- **Verifier:** `verify_dq2_membership.py` (corrected for OD-9 beta collapse)
- **DQ1 source:** `DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json`
- **DQ2 successor:** `AC11_DQ2_SUCCESSOR_DRAFT.json` (updated, 147 members)
- **Adversarial tests:** `tests/test_dq2_equivalence_audit.py`
- **Source/implementation identity:** per-method `implementation_source_sha256`
  bound to entrypoint + source file bytes in DQ2 witness records

---

## 7. Governance State (unchanged)

- Research Status: PAUSED
- STOP: ACTIVE
- can_run_confirmatory: NOT ALLOW
- D9: PENDING
- DQ2: DRAFT (NOT APPROVED)
- v1.5 candidate lock: UNSIGNED
- No confirmatory execution performed
