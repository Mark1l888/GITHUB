# AC-11 Classification Matrix — 12 methods × 19 DGPs × 3 effect sizes

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Remediation:** AC11_COMPREHENSIVE_REMEDIATION_20261201  
**Date:** 2026-12-02  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Source:** `staging/code/run_ac11_confirmatory.py::DGP_SIZE_VALID_CI` + `CONFIG`

---

## 1. Full declared space

| Dimension | Values | Count |
|-----------|--------|-------|
| DGPs (19) | AC-N1…N11 (11 negative), AC-P1…P8 (8 positive) | 19 |
| Effect sizes (3, claim-bearing) | 0.0, 0.20, 0.40 | 3 |
| Methods (12) | 9 CI + 3 HAC | 12 |
| **Total combinations** | 19 × 3 × 12 | **684** |

DGPs outside the 19 (referenced but excluded from the 684 space):
- AC-N12, AC-P10: blocked by preregistration v1.3.0-AC11 §5.3 (D3/D5) — no CI coverage computed
- AC-P9: descriptive only — not in coverage acceptance

Effect size β₁=0.10: report-only per preregistration v1.4.0-AC11 §2 element 5 — excluded from claim-bearing family, outside the 3 effect sizes above.

---

## 2. Primary classification — all 684 combinations within the 19-DGP space

| Primary classification | Count | Definition |
|------------------------|-------|------------|
| `CLAIM_CANDIDATE` | **213** | Method listed as size-valid in `DGP_SIZE_VALID_CI` for this (DGP, kind, β₁) cell; included in claim-bearing task manifest |
| `METHOD_INAPPLICABLE` | **360** | Method does not apply to this cell (negative DGP at β₁>0; positive DGP at β₁=0.0) |
| `METHOD_APPLICABILITY_NOT_SPECIFIED` | **111** | Cell has a `DGP_SIZE_VALID_CI` entry but this method is not in the listed size-valid methods; applicability not specified |
| `REPORT_ONLY` | 0 | β₁=0.10 is outside the 3 effect sizes of this space |
| `SIZE_INVALID` | 0 | No DGP within the 19 has all methods size-invalid |
| `DGP_BLOCKED_BY_D3_D5` | 0 | AC-N12/AC-P10 are outside the 19-DGP space |
| `OTHER_EXPLICIT_PREREGISTRATION_EXCLUSION` | 0 | AC-P9 is outside the 19-DGP space |
| **Sum** | **684** | — |

Combinations outside the 19-DGP space (108 additional, for completeness):

| Primary classification | Count | DGPs |
|------------------------|-------|------|
| `DGP_BLOCKED_BY_D3_D5` | 72 | AC-N12 (36) + AC-P10 (36) — 3 effect sizes × 12 methods each |
| `OTHER_EXPLICIT_PREREGISTRATION_EXCLUSION` | 36 | AC-P9 (36) — descriptive only, 3 effect sizes × 12 methods |
| **Subtotal outside 19** | **108** | — |

**Grand total classified:** 684 + 108 = **792**

---

## 3. Control arithmetic (mutually consistent)

```
Full declared space (19 DGPs × 3 effect sizes × 12 methods) = 684

Within 684:
  CLAIM_CANDIDATE                        =  213
    ├─ Negative, β₁=0.0 (Type I error)   =   83  [source: DGP_SIZE_VALID_CI, size-valid methods per DGP]
    ├─ Positive, β₁=0.20 (power)         =   65  [source: DGP_SIZE_VALID_CI, size-valid methods per DGP]
    └─ Positive, β₁=0.40 (power)         =   65  [source: DGP_SIZE_VALID_CI, size-valid methods per DGP]

  METHOD_INAPPLICABLE                    =  360
    ├─ Negative DGP at β₁=0.20           =  132  (11 DGPs × 12 methods, conceptually inapplicable)
    ├─ Negative DGP at β₁=0.40           =  132  (11 DGPs × 12 methods, conceptually inapplicable)
    └─ Positive DGP at β₁=0.0            =   96  (8 DGPs × 12 methods, conceptually inapplicable)

  METHOD_APPLICABILITY_NOT_SPECIFIED     =  111
    ├─ Negative, β₁=0.0 (unlisted methods) =   49  [source: 12 − len(DGP_SIZE_VALID_CI[cell]) per DGP]
    ├─ Positive, β₁=0.20 (unlisted methods) =   31  [source: same]
    └─ Positive, β₁=0.40 (unlisted methods) =   31  [source: same]

  REPORT_ONLY                            =    0  (β₁=0.10 outside this space)
  SIZE_INVALID                           =    0  (no DGP in 19 has all methods invalid)
  DGP_BLOCKED_BY_D3_D5                   =    0  (AC-N12/AC-P10 outside 19-DGP space)
  OTHER_EXPLICIT_PREREGISTRATION_EXCLUSION = 0  (AC-P9 outside 19-DGP space)

  Sum: 213 + 360 + 111 = 684 ✓

Outside 19-DGP space (108):
  DGP_BLOCKED_BY_D3_D5                   =   72  (AC-N12 × 3 × 12 + AC-P10 × 3 × 12)
  OTHER_EXPLICIT_PREREGISTRATION_EXCLUSION = 36  (AC-P9 × 3 × 12)

Grand total: 684 + 108 = 792 ✓
```

**Cross-check against task builder:** `build_full_compute_list()` produces exactly 213 unique claim-bearing tasks (verified by `test_serial_parallel_manifest_equality`), matching `CLAIM_CANDIDATE = 213`. ✓

---

## 4. Per-DGP × effect-size detail (within 19-DGP space)

| DGP | Kind | β₁=0.0 claim | β₁=0.0 notspec | β₁=0.2 claim | β₁=0.2 notspec | β₁=0.4 claim | β₁=0.4 notspec | β₁=0.2 inapp | β₁=0.4 inapp | β₁=0.0 inapp |
|-----|------|-------------:|---------------:|-------------:|---------------:|-------------:|---------------:|-------------:|-------------:|-------------:|
| AC-N1 | negative | 11 | 1 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N2 | negative | 6 | 6 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N3 | negative | 6 | 6 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N4 | negative | 9 | 3 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N5 | negative | 9 | 3 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N6 | negative | 5 | 7 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N7 | negative | 6 | 6 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N8 | negative | 8 | 4 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N9 | negative | 9 | 3 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N10 | negative | 6 | 6 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-N11 | negative | 8 | 4 | 0 | 0 | 0 | 0 | 12 | 12 | 0 |
| AC-P1 | positive | 0 | 0 | 11 | 1 | 11 | 1 | 0 | 0 | 12 |
| AC-P2 | positive | 0 | 0 | 6 | 6 | 6 | 6 | 0 | 0 | 12 |
| AC-P3 | positive | 0 | 0 | 6 | 6 | 6 | 6 | 0 | 0 | 12 |
| AC-P4 | positive | 0 | 0 | 9 | 3 | 9 | 3 | 0 | 0 | 12 |
| AC-P5 | positive | 0 | 0 | 9 | 3 | 9 | 3 | 0 | 0 | 12 |
| AC-P6 | positive | 0 | 0 | 9 | 3 | 9 | 3 | 0 | 0 | 12 |
| AC-P7 | positive | 0 | 0 | 9 | 3 | 9 | 3 | 0 | 0 | 12 |
| AC-P8 | positive | 0 | 0 | 6 | 6 | 6 | 6 | 0 | 0 | 12 |
| **Total** | | **83** | **49** | **65** | **31** | **65** | **31** | **264** | **264** | **96** |

Notes:
- `inapp` columns count METHOD_INAPPLICABLE (12 per cell).
- Negative DGPs at β₁=0.20/0.40: all 12 methods inapplicable per cell.
- Positive DGPs at β₁=0.0: all 12 methods inapplicable per cell.
- `notspec` counts methods not listed in `DGP_SIZE_VALID_CI` for cells that have an entry.

---

## 5. Precedence rules for multi-reason combinations

When a combination could match multiple categories, exactly one primary classification is assigned by the following precedence:

1. `DGP_BLOCKED_BY_D3_D5` — DGP is AC-N12 or AC-P10 (preregistration §5.3 / D3-D5 blocker). Applies only outside the 19-DGP space.
2. `OTHER_EXPLICIT_PREREGISTRATION_EXCLUSION` — DGP is AC-P9 (descriptive only, not in coverage acceptance). Applies only outside the 19-DGP space.
3. `CLAIM_CANDIDATE` — method is listed as size-valid in `DGP_SIZE_VALID_CI` for this cell and β₁ is a claim-bearing effect size.
4. `REPORT_ONLY` — β₁=0.10 (report-only per §2 element 5). Outside the 3 effect sizes of this space.
5. `METHOD_INAPPLICABLE` — method is conceptually inapplicable (negative DGP at β₁>0; positive DGP at β₁=0.0).
6. `METHOD_APPLICABILITY_NOT_SPECIFIED` — cell has a `DGP_SIZE_VALID_CI` entry but this method is not in the listed size-valid methods; no evidence of applicability.
7. `SIZE_INVALID` — DGP where all methods are size-invalid. None within the 19-DGP space.

If multiple exclusion reasons apply to the same combination (e.g., outside the 19-DGP space), all reasons are recorded separately in the `reason` field of the classification matrix JSON, but only the highest-precedence category is the primary classification.

---

## 6. Size-validity and method-applicability sources for claim candidates

For each `CLAIM_CANDIDATE` (213 tasks):

- **Size-validity source:** `DGP_SIZE_VALID_CI[(dgp_id, kind, beta1_true)]` in `staging/code/run_ac11_confirmatory.py` — the explicit per-cell list of size-valid CI/HAC methods. Source of size-validity is the preregistration-validated DGP size-validity map (DEFECT-001 fix).
- **Method applicability source:** `CONFIG["ci_methods"]` (9 methods) and `CONFIG["hac_methods"]` (3 methods) in the same file — a method is applicable only if it appears in one of these lists. The builder (`build_full_compute_list` in `staging/code/ac11_runner_common.py`) only includes methods present in `ci_methods` or `hac_methods`.

Note: Validation A/B evidence (Type I error / power / size-validity) does NOT establish coverage eligibility or confirmatory PASS/FAIL. It only classifies which DGP×method×β₁ cells are size-valid. Coverage acceptance (§12) requires separate confirmatory execution, which is blocked by governance.

---

## 7. Note on the report's "142" figure

The remediation report states "142 сочетания METHOD APPLICABILITY NOT SPECIFIED / не size-valid". This figure is **not reproduced** by the verified classification:

- Verified `METHOD_APPLICABILITY_NOT_SPECIFIED` within the 19-DGP space: **111**
- Verified `METHOD_INAPPLICABLE` within the 19-DGP space: **360**
- Combined non-claim candidates within 684: **471** (= 111 + 360)

The 142 figure cannot be reconciled with the actual `DGP_SIZE_VALID_CI` data and is treated as **unverified / superseded** by this classification matrix. The verified arithmetic (213 + 360 + 111 = 684) has no unexplained remainder.

---

## 8. Machine-readable output

Full per-combination classification: `AC11_CLASSIFICATION_MATRIX.json` (same directory).
