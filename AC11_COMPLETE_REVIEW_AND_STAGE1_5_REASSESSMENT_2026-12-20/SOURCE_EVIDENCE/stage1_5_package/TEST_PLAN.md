# Test Plan — AC-11 Stage 1 remediation

## 0. Governing constraint

No test may construct a confirmatory RNG, consume/probe a protected seed, run a
DGP for research purposes, execute `main()`, call `generate_confirmatory_data`
or `compute_ci_coverage_for_dgp_method`, or produce a new Monte Carlo coverage
result. Every test below is deterministic: static artifacts, tiny hand-built
arrays, or analytic formulas.

## 1. Groups and coverage

| Group | Tests | What is proven |
|---|---|---|
| A Provenance | A01–A07 | Raw hashes; full manifest completeness; runtime pins exactly six modules; no extra/missing pins; mismatch rejection; `_manifest_hash` reproducibility; Release Lock bindings; frozen V2 unchanged |
| B Eligibility | B01–B03 | AC-N1 `hac_fixed_lag` primary numbers and band; primary JSON fields; incomplete records cannot pass |
| C Disposition | C01–C05, C03d–C03g | 188/64/23/3 proposal vs 3/64/211 authority; zero executable/PASS; non-authorizing dispositions; explicit null vs absent bool fields; semantic hash ignores proposals |
| D HAC | D01–D03 | Andrews lag from replication 0 only and differing per-replication lags; pooled φ from `ravel()`; `se = se_pw/|1−φ|` and φ=0.5 scaling |
| E Bootstrap | E01–E04 | Type-7 order-statistic formula; ΔC and exact binomial acceptance; independent multipliers ⇒ zero cross-products; `np.quantile` default is Type-7 |
| F Coverage/quality | F01–F05 | invalid non-covered in full denominator; >50% invalid stop; descriptive fields and no validity claim; count-identity enforcement; band arithmetic |
| G Acceptance | G01–G10 | all three levels; existential family; missing family/levels false; unresolved A/B predicate blocked; same-witness requires real set intersection; strict-bool rejection of "false", 1, None, 0, "true", 2.0; descriptive witness ≠ statistical PASS |
| H Regression | H01–H02 | protected seeds are passed only to the rejection guard (never into a computation); cross-series disjointness tested with dummy seeds 1 and 2; N11 pooled 600 structure (static source inspection) |
| I C06-B evidence | I01–I04 | frozen vs corrected sandwich non-equivalence (26x SE difference); S'S/Jacobian vs extra-X/IRLS formula; residual intercept and cross-replication feature ranking leak; valid-only coverage denominator; no new MC evidence |
| K Checksum verifier | K01–K11 | production verify_checksum_manifest exercised on isolated temp fixtures: complete manifest passes; missing/extra/duplicate/incorrect-digest/missing-file/absolute-path/traversal/self-reference all fail; temp artifacts excluded |

## 2. Commands and recorded results

Environment: Windows, Python `C:\Program Files\Python312\python.exe` (3.12.10),
pytest 9.2.0. Working directory = this package.

```
python -m pytest tests\test_remediation.py -q --tb=short
  -> 67 passed, 0 failed in ~2.5 s

python -m pytest ..\AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19\tests\test_ac11_remediation.py -q
  -> 13 passed in ~2.1 s   (frozen Stage 8 regression, unchanged)
```

A self-review cycle was mandatory: the first run produced 8 failures in the
*new* tests/guardrails (pin-name normalization, two array-shape errors, an
enumeration error, a wrong expected in-band value, a non-violating count
identity, a missing blocked-result field, and a seed signature mistake). All
were corrected; a second self-review then found and fixed a misleading check
count and a same-witness predicate that only ANDed booleans instead of testing
witness-set intersection. The full deterministic suite now passes (67 collected,
67 passed, 0 failed, 0 skipped). This is evidence that the review found real
defects rather than only re-reading text. Group I was added in a subsequent
continuation to close the C06-B/C01/C08/N12 deep static audit; Group K was added
to exercise the production checksum-manifest verifier on isolated fixtures.

## 3. Static/analytic checks without pytest

```
python docs\reproduce_crosscheck_counts.py
  -> 278 entries; 153 mismatches (36/63/29/25); 18 A/B pass_primary
     disagreements; 22 size_valid disagreements; 0 missing records.

python docs\reproduce_band_check.py
  -> bands [0.894120,0.905880], [0.945728279,0.954271721],
     [0.988049825,0.991950175]; exact binomial acceptance under F-07
     hypothetical coverage 0.937177 / 0.923991 / 0.820617.
```

## 4. Pre-publication checks

```
git check-attr text eol -- <package files> <unrelated root file>
git diff --check
git status --short
Get-FileHash -Algorithm SHA256 <every file>  # compare to SHA256SUMS.txt
```

## 5. What is NOT covered by tests (and why)

* Realized coverage of any method×DGP — requires forbidden Monte Carlo.
* Validity of corrected HAC/DWB/block-wild implementations — prospective only,
  not applied, and validation forbidden.
* Any equivalence/TOST decision — no margins authorized.
* Confirmatory gate preflight end-to-end — calling it would enter the forbidden
  execution path; only its static guards and protected-seed rejection are tested.
* The frozen `verify_runtime_provenance_against_manifest()` is verified by
  reading and by hash equality of its pin manifest, not by launching the runner.

## 6. Anti-mock statement

Tests exercise the actual delivered `remediation/guardrails.py`, the actual
frozen candidate modules, actual JSON artifacts and actual primary Validation
A/B JSON files. No monkeypatch substitutes a fake implementation under test.
The only monkeypatch-free mutations are deliberate copies of manifest dictionaries
with one pin changed, used to prove rejection (test A04).
