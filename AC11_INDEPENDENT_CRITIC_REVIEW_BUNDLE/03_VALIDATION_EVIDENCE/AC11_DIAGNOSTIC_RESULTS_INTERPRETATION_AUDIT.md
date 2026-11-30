# AC-11 Diagnostic Results Interpretation Audit

**Report date:** 2026-11-30 (Mon)  
**Audited run:** AC-11 Variant A diagnostic-only (Series `confirm_A`)  
**Task type:** Independent, evidence-based statistical interpretation of an *already-completed* diagnostic run.  
**No experiment re-run, no Monte Carlo re-execution, no new seeds, no new allocations.**  
**Governance state preserved throughout (see Section 8).**

---

## 1. Executive conclusion

The AC-11 Variant A diagnostic run completed computationally (275/275 cells, 825 cell×confidence-level rows) and produced internally consistent, machine-readable results that reconcile exactly between the checkpoint, the final result JSON, and the audit CSV.

The diagnostic evidence shows **heterogeneous and largely incompatible-with-band coverage performance** across methods, DGPs, and confidence levels:

- Only **45.9%** of the 825 cell×level rows fall inside their predefined Monte Carlo screening band; **54.1%** fall outside.
- At the 99% nominal level, **64.7%** of rows are out-of-band — the worst of the three levels.
- **70.2%** of the 275 cells have at least one out-of-band level; only **29.8%** of cells are in-band at all three levels.
- Coverage spans roughly **0.7388 to 1.0000**, far beyond the nominal bands in both directions.

The dominant, method-level patterns are:
- **`subsampling_studentized`**: severe, uniform **over-coverage** — 100% of its rows out-of-band, all above the band (coverage up to 0.9995 at 99% nominal).
- **`hac_prewhiten`**: strong **over-coverage** — 95.6% out-of-band, coverage reaching 1.0000 (100%) on multiple cells.
- **`block_wild_bootstrap_studentized_*` (mammen & rademacher)**: severe **under-coverage** concentrated in a few DGPs — minima of **0.7388–0.7600 at 90% nominal** and **0.8171–0.8385 at 95% nominal** (most extreme: AC-N6 and AC-P5).
- Other wild/HAC variants generally under-cover; `stationary_bootstrap_studentized` is the only method with all rows in-band (but only 4 cells/12 rows evaluated).

**These are diagnostic screening observations, not validation.** Per the audit mandate:
- In-band ⇏ equivalence or validity. Out-of-band ⇏ universal invalidity.
- 45.9% in-band is NOT the proportion of valid methods.
- No equivalence margin (δ), no family-level PASS, no TOST/FWER claim, no GO decision is supported or claimed.
- Research Status remains PAUSED; Confirmatory Gate remains BLOCKED.

The results identify where future claim-bearing work (Variant B) would need to focus, but they do not by themselves establish that any method is valid or invalid.

---

## 2. Independent reconstruction of the numerical summary

All figures below were recomputed independently from the authoritative final-result artifact:

`D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\results\confirmatory\confirm_A\ac11_20261129T230625Z_55ad658e\ci_coverage_confirmatory_confirm_A.json`

and cross-checked against `D:\ft_userdata\AC11_AUDIT_CELL_RESULTS.csv` (825 rows) and the checkpoint. A full reconstructed row-level table is saved at `D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\AC11_RECONSTRUCTED_ROWS.csv`.

### 2.1 Run identity (verbatim from artifacts)

| Parameter | Value | Source |
|---|---|---|
| base_seed | 5449285038804078282 | final result JSON / checkpoint |
| code_version | v1.4.1-rc4 | final result JSON / checkpoint |
| completed_at | 2026-11-30T13:23:51Z | final result JSON |
| cp_confidence_level | 0.95 | final result JSON / checkpoint |
| sample size (n) | 300 | checkpoint config |
| Monte Carlo replications (n_rep) | 10,000 | checkpoint config |
| Bootstrap replications (n_bootstrap) | 2,000 | checkpoint config |
| Nominal levels | 90%, 95%, 99% | checkpoint config |
| DGPs | 19 (AC-N1…N11 negative β1=0; AC-P1…P8 positive β1∈{0.1,0.2,0.4}) | checkpoint config |
| Cells | 275 (= DGP × method × β1) | derived |
| Result rows | 825 (= 275 cells × 3 levels) | derived |

### 2.2 Configured screening bands (verified against artifacts; match configuration table)

| Nominal | Band lower | Band upper | As stored (`mc_ci_lo` / `mc_ci_hi`) |
|---|---|---|---|
| 90% | 0.8941 | 0.9059 | [0.89412, 0.90588] |
| 95% | 0.9457 | 0.9543 | [0.945728…, 0.954272…] |
| 99% | 0.9880 | 0.9920 | [0.988050…, 0.991950…] |

### 2.3 Overall band summary (825 cell×level rows)

| | Count | Percentage |
|---|---|---|
| In-band | 379 | 45.9% |
| Out-of-band | 446 | 54.1% |
| Total | 825 | 100.0% |

### 2.4 By confidence level

| Nominal | Rows | In-band | In-band % | Out-of-band | Out-of-band % |
|---|---|---|---|---|---|
| 90% | 275 | 137 | 49.8% | 138 | 50.2% |
| 95% | 275 | 145 | 52.7% | 130 | 47.3% |
| 99% | 275 | 97 | 35.3% | 178 | **64.7%** |
| **All** | **825** | **379** | **45.9%** | **446** | **54.1%** |

### 2.5 Cell-level summary (275 cells = DGP × method × β1; each cell has 3 levels)

| Cell category | Count | Percentage of 275 |
|---|---|---|
| All 3 levels in-band | 82 | 29.8% |
| Partial (1–2 levels out-of-band) | 78 | 28.4% |
| All 3 levels out-of-band | 115 | 41.8% |
| Cells with ≥1 out-of-band level | 193 | **70.2%** |

### 2.6 Verification of previously reported figures

| Reported figure | Independently reconstructed | Match? |
|---|---|---|
| 825 cell×level rows | 825 | ✓ |
| 45.9% in-band (379/825) | 379/825 = 45.9% | ✓ |
| 54.1% out-of-band (446/825) | 446/825 = 54.1% | ✓ |
| 64.7% out-of-band at 99% (178/275) | 178/275 = 64.7% | ✓ |
| 70.2% of cells with ≥1 OOB level (193/275) | 193/275 = 70.2% | ✓ |
| 29.8% all-3 in-band (82/275) | 82/275 = 29.8% | ✓ |
| Worst coverage ≈ 0.7388 (AC-N6 block_wild_mammen, 90%) | 0.7388 confirmed | ✓ |
| Max coverage = 1.0000 (several hac_prewhiten cells) | 1.0000 confirmed | ✓ |
| block_wild 95% range 0.8171–0.8385 | confirmed (AC-N6 0.8171/0.8183; AC-P5 0.8365–0.8385) | ✓ |

All previously reported headline figures are **verified accurate**. No discrepancies were found requiring correction.

---

## 3. Method-level results

Full derived table: `AC11_METHOD_SUMMARY.csv`; method×level detail: `AC11_METHODLEVEL_SUMmary.csv`.

### 3.1 Method × level band results (rows)

| Method | Level | Rows | Cells | In-band | OOB | % in-band | Min cov | Max cov | Mean cov | Mean signed dev |
|---|---|---|---|---|---|---|---|---|---|---|
| block_bootstrap_studentized | 0.90 | 4 | 1 | 4 | 0 | 100 | 0.8947 | 0.8971 | 0.8959 | — |
| block_bootstrap_studentized | 0.95 | 4 | 1 | 4 | 0 | 100 | 0.9470 | 0.9494 | 0.9484 | — |
| block_bootstrap_studentized | 0.99 | 4 | 1 | 3 | 1 | 75 | 0.9879 | 0.9899 | 0.9891 | — |
| block_wild_bootstrap_studentized_mammen | 0.90 | 35 | 12 | 27 | 8 | 77.1 | 0.7388 | 0.9046 | 0.8778 | −0.02223 |
| block_wild_bootstrap_studentized_mammen | 0.95 | 35 | 12 | 29 | 6 | 82.9 | 0.8183 | 0.9536 | 0.9322 | −0.01783 |
| block_wild_bootstrap_studentized_mammen | 0.99 | 35 | 12 | 21 | 14 | 60.0 | 0.9215 | 0.9906 | 0.9805 | −0.00954 |
| block_wild_bootstrap_studentized_rademacher | 0.90 | 35 | 12 | 26 | 9 | 74.3 | 0.7409 | 0.9049 | 0.8778 | −0.02222 |
| block_wild_bootstrap_studentized_rademacher | 0.95 | 35 | 12 | 27 | 8 | 77.1 | 0.8171 | 0.9529 | 0.9319 | −0.01808 |
| block_wild_bootstrap_studentized_rademacher | 0.99 | 35 | 12 | 24 | 11 | 68.6 | 0.9223 | 0.9909 | 0.9807 | −0.00933 |
| dependent_wild_bootstrap_studentized_mammen | 0.90 | 35 | 12 | 16 | 19 | 45.7 | 0.8885 | 0.9011 | 0.8947 | −0.00504 |
| dependent_wild_bootstrap_studentized_mammen | 0.95 | 35 | 12 | 17 | 18 | 48.6 | 0.9392 | 0.9501 | 0.9453 | −0.00470 |
| dependent_wild_bootstrap_studentized_mammen | 0.99 | 35 | 12 | 5 | 30 | 14.3 | 0.9839 | 0.9888 | 0.9868 | −0.00317 |
| dependent_wild_bootstrap_studentized_rademacher | 0.90 | 35 | 12 | 19 | 16 | 54.3 | 0.8897 | 0.9008 | 0.8950 | −0.00528 |
| dependent_wild_bootstrap_studentized_rademacher | 0.95 | 35 | 12 | 18 | 17 | 51.4 | 0.9397 | 0.9501 | 0.9456 | −0.00437 |
| dependent_wild_bootstrap_studentized_rademacher | 0.99 | 35 | 12 | 7 | 28 | 20.0 | 0.9844 | 0.9890 | 0.9870 | −0.00299 |
| hac_andrews | 0.90 | 21 | 7 | 16 | 5 | 76.2 | 0.8921 | 0.9000 | 0.8955 | −0.00447 |
| hac_andrews | 0.95 | 21 | 7 | 19 | 2 | 90.5 | 0.9442 | 0.9498 | 0.9469 | −0.00311 |
| hac_andrews | 0.99 | 21 | 7 | 15 | 6 | 71.4 | 0.9864 | 0.9905 | 0.9886 | −0.00145 |
| hac_fixed_lag | 0.90 | 21 | 7 | 5 | 16 | 23.8 | 0.8874 | 0.8968 | 0.8925 | −0.00754 |
| hac_fixed_lag | 0.95 | 21 | 7 | 6 | 15 | 28.6 | 0.9403 | 0.9474 | 0.9440 | −0.00604 |
| hac_fixed_lag | 0.99 | 21 | 7 | 5 | 16 | 23.8 | 0.9860 | 0.9889 | 0.9874 | −0.00257 |
| hac_prewhiten | 0.90 | 15 | 5 | 0 | 15 | 0 | 0.8809 | 1.0000 | 0.9523 | +0.05227 |
| hac_prewhiten | 0.95 | 15 | 5 | 0 | 15 | 0 | 0.9361 | 1.0000 | 0.9750 | +0.02499 |
| hac_prewhiten | 0.99 | 15 | 5 | 0 | 15 | 0 | 0.9824 | 1.0000 | 0.9935 | +0.00349 |
| stationary_bootstrap_studentized | 0.90 | 4 | 1 | 4 | 0 | 100 | 0.8949 | 0.8965 | 0.8956 | −0.00440 |
| stationary_bootstrap_studentized | 0.95 | 4 | 1 | 4 | 0 | 100 | 0.9470 | 0.9503 | 0.9488 | −0.00117 |
| stationary_bootstrap_studentized | 0.99 | 4 | 1 | 4 | 0 | 100 | 0.9890 | 0.9896 | 0.9893 | −0.00073 |
| subsampling_studentized | 0.90 | 30 | 10 | 0 | 30 | 0 | 0.9175 | 0.9611 | 0.9430 | +0.04299 |
| subsampling_studentized | 0.95 | 30 | 10 | 0 | 30 | 0 | 0.9658 | 0.9896 | 0.9815 | +0.03147 |
| subsampling_studentized | 0.99 | 30 | 10 | 0 | 30 | 0 | 0.9958 | 0.9995 | 0.9983 | +0.00833 |
| wild_bootstrap_studentized_mammen | 0.90 | 20 | 7 | 10 | 10 | 50 | 0.8918 | 0.9019 | 0.8956 | −0.00439 |
| wild_bootstrap_studentized_mammen | 0.95 | 20 | 7 | 9 | 11 | 45 | 0.9426 | 0.9499 | 0.9461 | −0.00419 |
| wild_bootstrap_studentized_mammen | 0.99 | 20 | 7 | 5 | 15 | 25 | 0.9845 | 0.9889 | 0.9872 | −0.00281 |
| wild_bootstrap_studentized_rademacher | 0.90 | 20 | 7 | 9 | 11 | 45 | 0.8911 | 0.9021 | 0.8958 | −0.00419 |
| wild_bootstrap_studentized_rademacher | 0.95 | 20 | 7 | 11 | 9 | 55 | 0.9427 | 0.9487 | 0.9461 | −0.00392 |
| wild_bootstrap_studentized_rademacher | 0.99 | 20 | 7 | 8 | 12 | 40 | 0.9840 | 0.9892 | 0.9875 | −0.00246 |

*(block_bootstrap_studentized and stationary_bootstrap_studentized each evaluate only AC-N1 and AC-P1 — 4 cells, 12 rows.)*

### 3.2 Method overall (all levels combined)

| Method | Cells | Rows | In-band | OOB | % in-band | % OOB | OOB above band | OOB below band | Min cov | Max cov | Mean cov | Mean signed dev |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| subsampling_studentized | 30 | 90 | 0 | 90 | 0.0 | 100.0 | 90 | 0 | 0.9175 | 0.9995 | 0.9743 | +0.02759 |
| hac_prewhiten | 15 | 45 | 2 | 43 | 4.4 | 95.6 | 27 | 16 | 0.8809 | 1.0000 | 0.9736 | +0.02692 |
| hac_fixed_lag | 21 | 63 | 16 | 47 | 25.4 | 74.6 | 0 | 47 | 0.8874 | 0.9889 | 0.9379 | −0.00538 |
| dependent_wild_bootstrap_studentized_mammen | 35 | 105 | 38 | 67 | 36.2 | 63.8 | 0 | 67 | 0.8885 | 0.9888 | 0.9420 | −0.00419 |
| wild_bootstrap_studentized_mammen | 20 | 60 | 24 | 36 | 40.0 | 60.0 | 0 | 36 | 0.8918 | 0.9889 | 0.9426 | −0.00380 |
| dependent_wild_bootstrap_studentized_rademacher | 35 | 105 | 44 | 61 | 41.9 | 58.1 | 0 | 61 | 0.8897 | 0.9890 | 0.9423 | −0.00418 |
| wild_bootstrap_studentized_rademacher | 20 | 60 | 28 | 32 | 46.7 | 53.3 | 0 | 32 | 0.8911 | 0.9892 | 0.9429 | −0.00354 |
| block_wild_bootstrap_studentized_rademacher | 35 | 105 | 77 | 28 | 73.3 | 26.7 | 0 | 28 | 0.7409 | 0.9909 | 0.8966 | −0.01688 |
| block_wild_bootstrap_studentized_mammen | 35 | 105 | 77 | 28 | 73.3 | 26.7 | 0 | 28 | 0.7388 | 0.9906 | 0.8968 | −0.01687 |
| hac_andrews | 21 | 63 | 50 | 13 | 79.4 | 20.6 | 0 | 13 | 0.8921 | 0.9905 | 0.9435 | −0.00301 |
| block_bootstrap_studentized | 4 | 12 | 11 | 1 | 91.7 | 8.3 | 0 | 1 | 0.8947 | 0.9899 | 0.9455 | −0.00145 |
| stationary_bootstrap_studentized | 4 | 12 | 12 | 0 | 100.0 | 0.0 | 0 | 0 | 0.8949 | 0.9896 | 0.9479 | −0.00210 |

### 3.3 Per-method diagnostic assessment

**subsampling_studentized** — 30 cells / 90 rows.
- OOB: 90/90 (100%), **all above band** (0 below).
- Direction: strong, uniform over-coverage. Mean signed dev +0.043 (90%), +0.031 (95%), +0.008 (99%).
- Worst: coverage 0.9995 at 99% nominal (band [0.9880, 0.9920]).
- Assessment: systematic over-coverage across every evaluated DGP and level. Clear diagnostic signal of conservatism; not a single DGP failure. **Evidence suggests a systematic issue (over-conservatism).**

**hac_prewhiten** — 15 cells / 45 rows.
- OOB: 43/45 (95.6%); 27 above band, 16 below band.
- Direction: predominantly over-coverage (mean signed dev +0.052 at 90%, +0.025 at 95%, +0.003 at 99%), but a minority of below-band rows exist (e.g., AC-P3 90% coverage 0.8809). Coverage reaches 1.0000 on multiple cells (AC-N2, AC-P2, AC-P8, AC-N6, AC-N10 at various levels).
- Worst over-coverage: 1.0000 vs 90% band [0.8941, 0.9059] (dev +0.1000).
- Assessment: strong over-coverage dominant, but not purely uniform — a few below-band cases. Suggests a systematic conservatism issue with some DGP-specific exceptions. **Evidence suggests a systematic issue (over-coverage), largely method-wide.**

**hac_fixed_lag** — 21 cells / 63 rows.
- OOB: 47/63 (74.6%), **all below band** (0 above).
- Direction: uniform under-coverage. Mean signed dev −0.0075 (90%), −0.0060 (95%), −0.0026 (99%).
- Worst: 0.8874 at 90% (band [0.8941, 0.9059]); 0.9860 at 99%.
- Assessment: consistent under-coverage across evaluated DGPs. **Suggests a systematic issue (under-coverage), method-wide.**

**dependent_wild_bootstrap_studentized_mammen** — 35 cells / 105 rows.
- OOB: 67/105 (63.8%), all below band.
- Direction: under-coverage, worsening at higher levels (14.3% in-band at 99%).
- Worst: 0.8885 at 90%; 0.9839 at 99%.
- Assessment: systematic under-coverage, more pronounced at 99%. **Suggests systematic issue.**

**wild_bootstrap_studentized_mammen** — 20 cells / 60 rows.
- OOB: 36/60 (60%), all below band. Worst 0.8918 at 90%; 0.9845 at 99%.
- Assessment: under-coverage; mixed (some cells in-band). **Inconclusive between systematic issue and DGP-specific failures** — need DGP-level drill-down (Section 4).

**dependent_wild_bootstrap_studentized_rademacher** — 35 cells / 105 rows.
- OOB: 61/105 (58.1%), all below band. 20% in-band at 99%.
- Assessment: under-coverage dominant. **Suggests systematic issue.**

**wild_bootstrap_studentized_rademacher** — 20 cells / 60 rows.
- OOB: 32/60 (53.3%), all below band. Worst 0.8911 at 90%.
- Assessment: under-coverage; mixed. **Inconclusive.**

**block_wild_bootstrap_studentized_mammen** — 35 cells / 105 rows.
- OOB: 28/105 (26.7%), all below band.
- Direction: under-coverage, but concentrated in specific DGPs (AC-N5, AC-N6, AC-P5 at 90%/95% show 0.7388–0.8385; many other DGPs in-band).
- Worst: 0.7388 at 90% (AC-N6); 0.8183 at 95% (AC-N6).
- Assessment: **small number of DGP-specific severe failures** (AC-N6, AC-N5, AC-P5) rather than method-wide failure; most DGPs in-band. The "block_wild substantially low" pattern is real but DGP-concentrated.

**block_wild_bootstrap_studentized_rademacher** — 35 cells / 105 rows.
- OOB: 28/105 (26.7%), all below band. Same DGP concentration as mammen variant (AC-N6, AC-N5, AC-P5).
- Worst: 0.7409 at 90% (AC-N6); 0.8171 at 95% (AC-N6).
- Assessment: same as mammen — DGP-concentrated severe under-coverage.

**hac_andrews** — 21 cells / 63 rows.
- OOB: 13/63 (20.6%), all below band. Best in-band rate (79.4%) among multi-cell methods except stationary/bootstrap.
- Worst: 0.8921 at 90% (AC-N3); 0.9864 at 99%.
- Assessment: mostly in-band with isolated under-coverage failures. **Inconclusive / isolated DGP-specific issues.**

**block_bootstrap_studentized** — 4 cells / 12 rows (AC-N1, AC-P1 only).
- OOB: 1/12 (8.3%), below band at 99% only.
- Assessment: too few cells (only 2 DGPs) to generalize. **Inconclusive.**

**stationary_bootstrap_studentized** — 4 cells / 12 rows (AC-N1, AC-P1 only).
- OOB: 0/12 (0%). All in-band.
- Assessment: best performing on the limited set evaluated, but only 2 DGPs. **Inconclusive / limited evidence.**

---

## 4. DGP-level results

Derived per-DGP table is in `AC11_CELL_SUMMARY.csv`; summary below recomputed.

### 4.1 DGP-level band results

| DGP | Family | Cells | Rows | In-band | OOB | OOB % | Min cov | Max cov | Mean signed dev |
|---|---|---|---|---|---|---|---|---|---|
| AC-N2 | negative | 6 | 18 | 0 | 18 | **100.0%** | 0.8897 | 1.0000 | +0.00794 |
| AC-N6 | negative | 5 | 15 | 0 | 15 | **100.0%** | **0.7388** | 1.0000 | −0.04027 |
| AC-N4 | negative | 9 | 27 | 2 | 25 | **92.6%** | 0.8874 | 0.9985 | −0.00224 |
| AC-P2 | positive | 18 | 54 | 13 | 41 | **75.9%** | 0.8899 | 1.0000 | +0.00957 |
| AC-N1 | negative | 11 | 33 | 10 | 23 | **69.7%** | 0.8877 | 0.9985 | −0.00163 |
| AC-P5 | positive | 27 | 81 | 29 | 52 | **64.2%** | **0.7583** | 0.9981 | −0.02278 |
| AC-N5 | negative | 9 | 27 | 10 | 17 | **63.0%** | **0.7567** | 0.9977 | −0.02239 |
| AC-P3 | positive | 18 | 54 | 20 | 34 | **63.0%** | 0.8809 | 0.9993 | +0.00122 |
| AC-P8 | positive | 18 | 54 | 20 | 34 | **63.0%** | 0.8929 | 1.0000 | +0.01059 |
| AC-P4 | positive | 27 | 81 | 26 | 55 | 67.9% | 0.8923 | 0.9984 | −0.00057 |
| AC-N10 | negative | 6 | 18 | 6 | 12 | 66.7% | 0.8885 | 1.0000 | +0.00768 |
| AC-P1 | positive | 33 | 99 | 47 | 52 | 52.5% | 0.8896 | 0.9991 | −0.00052 |
| AC-N3 | negative | 6 | 18 | 10 | 8 | 44.4% | 0.8817 | 0.9993 | +0.00177 |
| AC-P6 | positive | 24 | 72 | 47 | 25 | 34.7% | 0.8920 | 0.9906 | −0.00310 |
| AC-N11 | negative | 8 | 24 | 17 | 7 | 29.2% | 0.8942 | 0.9995 | +0.00219 |
| AC-N7 | negative | 6 | 18 | 12 | 6 | 33.3% | 0.8831 | 0.9988 | +0.00279 |
| AC-P7 | positive | 27 | 81 | 66 | 15 | **18.5%** | 0.8968 | 0.9985 | +0.00237 |
| AC-N9 | negative | 9 | 27 | 23 | 4 | **14.8%** | 0.8936 | 0.9986 | +0.00251 |
| AC-N8 | negative | 8 | 24 | 21 | 3 | **12.5%** | 0.8954 | 0.9898 | −0.00113 |

### 4.2 Most problematic DGPs

- **AC-N6 (negative)**: 100% of rows OOB; worst coverage in the entire experiment **0.7388 at 90%** (block_wild_mammen/rademacher) and 0.8171–0.8183 at 95%. Mean signed dev −0.04027 (largest under-coverage bias). Also hac_prewhiten reaches 1.0000 here.
- **AC-N2 (negative)**: 100% OOB, but mostly mild/mixed (min 0.8897, max 1.0000; mean signed dev +0.00794). Driven by hac_prewhiten over-coverage (0.9981–1.0000) and block_wild/dependent_wild under-coverage.
- **AC-N4 (negative)**: 92.6% OOB — widespread under-coverage across methods.
- **AC-P5 (positive)**: 64.2% OOB; severe block_wild under-coverage 0.7583–0.7600 at 90%, 0.8365–0.8385 at 95%.
- **AC-N5 (negative)**: 63.0% OOB; severe block_wild under-coverage 0.7567–0.7571 at 90%, 0.8375–0.8378 at 95%.

### 4.3 Least problematic DGPs

- **AC-N8**: 12.5% OOB; AC-N9: 14.8% OOB; AC-P7: 18.5% OOB. These are relatively compatible with bands across methods.

### 4.4 DGP family: AC-N vs AC-P

| Family | Cells | Rows | In-band | OOB | % OOB | Min cov | Max cov | Mean signed dev |
|---|---|---|---|---|---|---|---|---|
| AC-N (negative, β1=0) | 83 | 249 | 111 | 138 | 55.4% | 0.7388 | 1.0000 | −0.00348 |
| AC-P (positive, β1∈{0.1,0.2,0.4}) | 192 | 576 | 268 | 308 | 53.5% | 0.7583 | 1.0000 | −0.00142 |

The two families are broadly similar in overall OOB rate (55.4% vs 53.5%). The **most severe individual failures (0.7388–0.7600) occur in both families** (AC-N5, AC-N6 negative; AC-P5 positive). There is no dramatic family-level separation; the pattern is driven more by method and by specific DGPs than by the N/P sign of β1.

*Note: The result artifacts do not encode each DGP's specific properties (serial dependence, heteroskedasticity, heavy tails, etc.). I therefore cannot confirm whether failures concentrate in, e.g., heteroskedastic DGPs. This is a stated limitation (Section 7).*

---

## 5. Confidence-level results

| Nominal | Band | Rows | In-band | OOB | % OOB | Mean signed dev | Mean |abs dev| Max |abs dev| Dev up | Dev down | Dev zero |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90% | [0.8941, 0.9059] | 275 | 137 | 138 | 50.2% | −0.00109 | 0.01733 | 0.1612 | 68 | 205 | 2 |
| 95% | [0.9457, 0.9543] | 275 | 145 | 130 | 47.3% | −0.00223 | 0.01252 | 0.1329 | 52 | 223 | 0 |
| 99% | [0.9880, 0.9920] | 275 | 97 | 178 | **64.7%** | −0.00280 | 0.00531 | 0.0685 | 52 | 222 | 0 |

### Interpretation

- **99% is the most frequently out-of-band level (64.7%)**, but with the **smallest average deviation magnitude** (0.0053). This is because the 99% band is the narrowest ([0.9880, 0.9920], width ≈ 0.0039) relative to Monte Carlo sampling noise at n_rep=10,000, so even small sampling deviations push coverage outside. The 99% OOB rate is therefore partly a band-width artifact, not necessarily larger miscalibration.
- **90% has the largest single deviation magnitude (0.1612)** — AC-N6 block_wild at 0.7388 vs band [0.8941, 0.9059]. This is the most substantively severe miscalibration in the experiment.
- The mean signed deviation is slightly negative at all three levels (more rows under-cover than over-cover in raw count: down=205/223/222 vs up=68/52/52), driven by the numerous below-band wild-bootstrap cases. However, the **largest absolute deviations are asymmetrical**: the most extreme under-coverage (−0.1612) far exceeds the most extreme over-coverage (+0.1000, hac_prewhiten at 1.0000 vs 90% band).

### Why the levels are not independent

Each cell contributes 3 rows (one per level) from the same underlying simulation (same n, same DGP, same method, same seed stream). Rows within a cell are correlated. Therefore:
- The 825 rows are **not 825 independent observations**.
- The "by level" summaries are descriptive; inferential claims (e.g., "99% performs worse than 90%") must account for within-cell correlation. The observed difference (64.7% vs 50.2% OOB) is consistent with the narrower 99% band plus correlation, and is not by itself a formal hypothesis test.

---

## 6. Systematic deviation analysis

### 6.1 Concentration by method (verified)

**Over-coverage (above band):**
- `subsampling_studentized`: 100% of OOB rows above band — uniform, method-wide over-coverage.
- `hac_prewhiten`: 27 above vs 16 below among OOB rows; coverage hits 1.0000 repeatedly. Over-coverage dominant and method-wide, with a few below-band exceptions.

**Under-coverage (below band):**
- `hac_fixed_lag`, both `dependent_wild_*` variants: 100% of OOB rows below band.
- `block_wild_bootstrap_studentized_*` (mammen & rademacher): 100% of OOB rows below band, but **concentrated in specific DGPs** (AC-N6, AC-N5, AC-P5 show 0.7388–0.8385; many other DGPs are in-band). So the "block_wild substantially low" pattern is **real but DGP-concentrated**, not uniformly method-wide.
- `hac_andrews`: all OOB below band, but only 20.6% OOB overall — isolated failures.

### 6.2 Concentration by DGP/family (verified)

- Worst single DGPs: AC-N6, AC-N2 (100% OOB), AC-N4 (92.6%), AC-P2 (75.9%), AC-N1 (69.7%), AC-P5 (64.2%), AC-N5 (63.0%).
- Both AC-N and AC-P families contain severely failing DGPs (AC-N5/AC-N6 negative; AC-P5 positive). No clean family split.
- The family-level OOB rates are nearly identical (55.4% negative vs 53.5% positive). **No evidence of a clean AC-N vs AC-P family-level divide.**

### 6.3 Direction (verified)

- Signed deviation (coverage − nominal): mean slightly negative at all levels (−0.0011, −0.0022, −0.0028).
- Count of rows: down > up at every level (e.g., 90%: down 205 vs up 68).
- But magnitudes are asymmetric: worst under-coverage −0.1612 vs worst over-coverage +0.1000.
- Conclusion: **net tendency toward under-coverage in count, driven by wild-bootstrap variants; but the single most extreme deviations are under-coverage, and over-coverage is severe and uniform for subsampling/hac_prewhiten.**

### 6.4 Confidence level (verified)

- 99% has highest OOB frequency (64.7%) but smallest mean |deviation| (0.0053) — consistent with narrowest band.
- 90% has largest single |deviation| (0.1612).
- Deviations more frequent at 99%, more severe in magnitude at 90%.

### 6.5 Method-wide vs DGP-specific (key distinction)

| Pattern | Method-wide? | DGP-concentrated? | Evidence |
|---|---|---|---|
| subsampling over-coverage | Yes (all 90 rows OOB, all above) | No | Uniform across all 10 cells × 3 levels |
| hac_prewhiten over-coverage | Largely yes (95.6% OOB) | Minor exceptions | 1.0000 on many cells; few below-band |
| block_wild severe under-coverage (0.74–0.84) | No | Yes (AC-N5, AC-N6, AC-P5) | Only 26.7% OOB overall; most DGPs in-band |
| hac_fixed_lag under-coverage | Yes (74.6% OOB, all below) | No | Consistent across its 7 cells |
| stationary_bootstrap all-in-band | Yes on evaluated set | N/A | Only 2 DGPs (AC-N1, AC-P1) — limited evidence |

---

## 7. Statistical interpretation and limitations

### 7.1 Four concepts must be kept distinct (per audit mandate)

| Concept | What it means | Status in this audit |
|---|---|---|
| 1. MC estimate inside a predefined screening band | The simulated coverage fell within [lo,hi] for that nominal level | Observed descriptively (45.9% of rows) |
| 2. A statistically meaningful deviation from nominal | |coverage − nominal| large relative to sampling noise | Observed descriptively for extreme cells (e.g., 0.7388 vs 0.90 nominal) |
| 3. Evidence of systematic miscalibration across a defined family of DGPs | A reproducible directional bias across a set of DGPs | Suggested descriptively for subsampling/hac_prewhiten (over) and block_wild on AC-N5/AC-N6/AC-P5 (under); not formally tested |
| 4. Formal equivalence or validation | TOST/FWER/claim-bearing procedure with pre-registered δ and decision rule | **Not performed; not supported; not claimed** |

### 7.2 What is supported (descriptive)

- Computational completion (275/275 cells; worker terminated; state persisted).
- Exact row-, level-, method-, DGP-, and family-level band compatibility figures (Section 2).
- Direction and magnitude of coverage deviations (Sections 3–6).
- The reported headline figures are accurate (verified in Section 2.6).

### 7.3 What is NOT supported / limitations

- **Independence:** The 825 rows are not independent (3 correlated levels per cell; 275 cells is the appropriate cell-level unit; multiple cells share a DGP). All row-count percentages are descriptive; no formal inference treating 825 as independent is justified.
- **No equivalence margin:** No δ was pre-registered; none is applied retrospectively. "In-band" is not equivalence.
- **No family-level PASS:** Cell-level screening cannot be aggregated into a method- or family-level validation decision.
- **No formal miscalibration test:** The deviations are described, not tested against a sampling distribution with multiplicity correction. The 99% OOB rate is confounded with band width.
- **DGP properties unknown:** The artifacts do not encode which DGPs have serial dependence, heteroskedasticity, heavy tails, etc. I cannot confirm whether failures concentrate in DGP types with those properties. This requires the DGP specification code, which is outside the result artifacts reviewed.
- **No causal explanation:** I do not assert *why* a method under/over-covers (e.g., "because of heteroskedasticity"). That would require the DGP and estimator code.
- **No GO/validity decision:** Nothing here supports deploying, replacing, or retiring any method in the HYBRID Statistical Toolkit.

### 7.4 On the specific reported patterns

- "`hac_prewhiten` and `subsampling` tending above the screening bands" — **CONFIRMED** as a descriptive pattern (both strongly over-cover; subsampling 100% above, hac_prewhiten predominantly above).
- "`block_wild_bootstrap` having some substantially low results, including 0.7567–0.8385" — **CONFIRMED** descriptively, but these are concentrated in AC-N5, AC-N6, AC-P5 (not all block_wild cells). Range verified: 0.7388–0.7600 at 90%, 0.8171–0.8385 at 95%.

---

## 8. Operational status of worker, monitor, and watchdog

Verified via `Get-Process` and the post-run audit report:

| Process | PID | State | Determination |
|---|---|---|---|
| AC-11 Python worker | 5808 | NOT RUNNING | Terminated naturally; confirmed gone (`Get-Process -Id 5808` not found). |
| Second Python worker | — | none | No `python.exe` processes related to AC-11 running. |
| AC-11 monitor (background shell) | 7424 | NOT RUNNING | Exited via auto-exit at 275/275. |
| Windows watchdog (`watchdog.ps1`) | **11916** | **STILL RUNNING** | Worker PID 5808 is gone, satisfying its shutdown condition. On each ~120 s poll it checks `Get-Process -Id 5808`; when not found it logs `PROCESS ENDED - WATCHDOG STOPPED` and breaks. Last log entry showed `PROGRESS 275/275`. It will self-terminate on its next poll cycle (≤120 s) via the intended worker-end-detection mechanism. **Not force-terminated** (forced termination not justified; self-termination path is active and condition met). |
| Watchdog pid file (`ac11_watchdog_pid.txt`) | records 22240 | NOT RUNNING | Record discrepancy: pid file records 22240 but the actual live watchdog is PID 11916. Noted as a record-keeping discrepancy; no second watchdog created. |

No force-termination was applied, consistent with safety rules. No other AC-11 execution or monitoring process remains active.

---

## 9. Explicit list of conclusions: supported / unsupported / uncertain

### Supported (descriptive, verified from source artifacts)
1. All 275 planned cells executed; 825 cell×level rows produced; all rows well-formed; no missing/malformed outputs.
2. 379/825 rows (45.9%) in-band; 446/825 (54.1%) out-of-band.
3. 99% level: 178/275 (64.7%) out-of-band — highest of the three levels.
4. 70.2% of cells (193/275) have ≥1 out-of-band level; 29.8% (82/275) all-3 in-band.
5. `subsampling_studentized`: uniform over-coverage (100% OOB, all above band).
6. `hac_prewhiten`: strong over-coverage (95.6% OOB; coverage up to 1.0000).
7. `block_wild_bootstrap_studentized_*`: severe under-coverage concentrated in AC-N5, AC-N6, AC-P5 (0.7388–0.7600 at 90%; 0.8171–0.8385 at 95%).
8. Worst coverage overall = 0.7388 (AC-N6, block_wild, 90%); max coverage = 1.0000 (several hac_prewhiten cells).
9. Watchdog PID 11916 still running but in self-termination cycle; worker PID 5808 terminated naturally.

### Unsupported (explicitly not claimed)
10. That 45.9% in-band = proportion of valid methods.
11. That any in-band result proves equivalence or validity.
12. That any out-of-band result proves a method universally invalid.
13. A family-level (AC-N or AC-P) PASS/FAIL.
14. Formal statistical validation or equivalence of any method.
15. A GO / deployment / replace-methods decision for the HYBRID Statistical Toolkit.
16. That failures are caused by serial dependence, heteroskedasticity, or heavy tails (DGP properties not encoded in artifacts).

### Uncertain / requires more evidence
17. Whether block_wild under-coverage is a systematic method flaw vs. a few DGP-specific failures — descriptive evidence leans DGP-concentrated (AC-N5/AC-N6/AC-P5), but a formal test across DGPs is needed.
18. Whether subsampling/hac_prewhiten over-coverage holds on DGPs beyond those evaluated (subsampling: 10 cells; hac_prewhiten: 5 cells; hac_fixed_lag: 7 cells).
19. The 99% OOB rate: partly a band-width artifact; whether it reflects genuine miscalibration needs a band-width-adjusted analysis.
20. Which DGP characteristics (serial dependence, heteroskedasticity, heavy tails) drive failures — requires DGP specification/code not in the reviewed artifacts.
21. `stationary_bootstrap_studentized` (0% OOB) and `block_bootstrap_studentized` (8.3% OOB) — only 4 cells each (AC-N1, AC-P1); too few to generalize.

---

## 10. Recommended next research question (do not execute automatically)

**Formal miscalibration assessment with multiplicity control and band-width adjustment.**

Design a follow-up (Variant B / claim-bearing) analysis that:
- Treats the **cell (DGP × method × β1)**, not the individual row, as the unit of analysis, to respect within-cell correlation across the three levels.
- Applies a pre-registered equivalence margin δ and a claim-bearing procedure (e.g., TOST or a closed testing procedure with Holm-Bonferroni or FWER control) to decide, per method and per DGP family, whether coverage is meaningfully different from nominal.
- Adjusts for band width when comparing across the 90/95/99 levels (so the 99% OOB frequency is not confounded with the narrower band).
- Incorporates DGP specification (serial dependence, heteroskedasticity, tail behavior) to determine whether failures concentrate in identifiable DGP types.
- Pre-registers the decision rule (what constitutes "valid" vs. "invalid") before any computation, and routes confirmation through the Confirmatory Gate with critic signoff.

**This is a recommendation only.** Per governance, no Variant B, no confirmatory A/B runs, no new Monte Carlo runs, no new seeds/allocations, and no toolkit changes are authorized at this time. Research Status remains PAUSED and the Confirmatory Gate remains BLOCKED pending critic signoff.

---

## 11. Self-review and reproducibility statement

- All calculations were recomputed independently from the authoritative final-result JSON and cross-checked against `AC11_AUDIT_CELL_RESULTS.csv` (825 rows) and the checkpoint JSON.
- Headline figures (825 rows; 379/446 in-band/OOB; 45.9%/54.1%; 64.7% OOB at 99%; 70.2% cells ≥1 OOB; cell breakdown 82/78/115; worst coverage 0.7388; max 1.0000; block_wild 95% range 0.8171–0.8385) all match the post-run audit report exactly. **No discrepancies found.**
- Denominators are explicitly stated throughout (rows vs cells vs DGPs vs levels) to avoid mixing units.
- Derived tables saved in `D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\`:
  - `AC11_RECONSTRUCTED_ROWS.csv` (825 rows, full row-level reconstruction with signed_dev, abs_dev, band_side, dist_to_boundary, dev_beyond_boundary)
  - `AC11_CELL_SUMMARY.csv` (275 cells)
  - `AC11_METHOD_SUMMARY.csv` (12 methods, all levels)
  - `AC11_METHODLEVEL_SUMMARY.csv` (method × level)
- No original CSV or historical artifact was overwritten or modified.
- No new Monte Carlo runs, seeds, or allocations were consumed.
- Governance unchanged: Research Status PAUSED; Confirmatory Gate BLOCKED; critic signoff pending; Protected Holdout untouched; `autonomous_stop.txt` = STOP; no Variant B; no confirmatory A/B.

**Report saved:** `D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\AC11_DIAGNOSTIC_RESULTS_INTERPRETATION_AUDIT.md`

**TASK_COMPLETE**
