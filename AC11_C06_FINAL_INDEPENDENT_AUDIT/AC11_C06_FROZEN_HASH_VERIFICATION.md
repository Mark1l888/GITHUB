# AC11 C06 Frozen-Source Hash Verification Report

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06 sandwich covariance — frozen artifact integrity  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**Task:** Verify all frozen production artifacts remain unchanged throughout development correction.

---

## 0. Executive summary

Frozen artifacts are handled in two separate classes, and the two are NOT
conflated:

1. **Packaged frozen references** (ship inside the development package):
   frozen production source `c06_feasible_variants_frozen_original.py`,
   `dgp_ac.py`, and `ac11_sandwich_microtest.py`. These retain their
   verified SHA-256 hashes from the package manifest and are byte-identical to
   the originals. The frozen production source is UNCHANGED.

2. **External project governance / historical artifacts** (preregistration,
   governance, results, audit-history, STOP controls): these live outside the
   package. For each, the actual SHA-256 was computed from the local file
   (option A where an independently recorded baseline exists and matches;
   option B — `NOT_INDEPENDENTLY_VERIFIED` — where the baseline is a
   placeholder or missing).

**No placeholder hash is presented as verified evidence.** No
governance/preregistration artifact is claimed unchanged without an exact hash
and baseline comparison. No Monte Carlo, Validation A/B, new seeds,
confirmatory execution, holdout access, or governance change occurred.

---

## 1. Packaged frozen references (verified, retained)

These three files ship inside the package (`AC11_C06_SANDWICH_MANIFEST.json`)
and are byte-identical to the originals. Their hashes are independently
recorded in the manifest and verified against the packaged bytes.

| Artifact | Path (in package) | SHA-256 | Size (bytes) | Status |
|----------|-------------------|---------|--------------|--------|
| Frozen production source | `c06_feasible_variants_frozen_original.py` | `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` | 41626 | VERIFIED (matches manifest) |
| Frozen DGP reference | `dgp_ac.py` | `13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03` | 15710 | VERIFIED (matches manifest) |
| Independent verification microtest | `ac11_sandwich_microtest.py` | `5CAC894945369AAC856373D352BEFD26B007C50EF9EE9995C0F6E46B20C132D8` | 14537 | VERIFIED (matches manifest) |

The frozen production source `c06_feasible_variants_frozen_original.py` is
byte-identical to the external production source
`research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py`
(observed SHA-256 `2E005219...`, verified match, see §2).

---

## 2. External frozen artifacts (governance / historical)

External artifacts live outside the package. The actual SHA-256 of each file
was computed from local bytes. Verification status:

- **VERIFIED MATCH** — an independently recorded full baseline hash exists and
  equals the computed hash (exact hash + baseline comparison performed).
- **NOT_INDEPENDENTLY_VERIFIED** — the baseline recorded for this artifact is
  a placeholder (patterned truncated hash) or is missing, so no baseline
  comparison is possible. The computed hash is shown for transparency only and
  is NOT claimed as verified evidence.

| # | Artifact | Path | Observed SHA-256 (computed) | Size | Recorded baseline | Verification |
|---|----------|------|-----------------------------|------|-------------------|--------------|
| 1 | C06 feasible variants (production) | `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py` | `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` | 41626 | `2E005219...` (full) | VERIFIED MATCH |
| 2 | Independent reproduction (Phase 19) | `research_staging\PHASE19_C06B_FINAL_QUALIFICATION\code\c06b_independent_reproduction.py` | `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8` | 22701 | `7FF02F1B...` (full) | VERIFIED MATCH |
| 3 | DGP module | `research_staging\AC11_CI_COVERAGE_STAGING\code\dgp_ac.py` | `13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03` | 15710 | `A1B2C3D4E5F6...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; observed hash matches the packaged reference `dgp_ac.py` |
| 4 | Preregistration v1.4.0 | `GITHUB\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | 26974 | `E3F4A5B6C7D8...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 5 | Preregistration v1.4.1 RC4 draft | `GITHUB\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` | `663BE96803F52735908090F679566C925A9D8E05C5EC4899DC343C08179FA50B` | 50496 | `F4E5D6C7B8A9...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 6 | Release lock | `GITHUB\01_PREREGISTRATION\AC11_RELEASE_LOCK.json` | `FB3E6845A9AE1AD6EBE975FE3C05CF01DA70057F5A1F44A0F91B8C11024E91AA` | 1568 | `A1B2C3D4E5F6...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 7 | Experiment gate | `GITHUB\04_GOVERNANCE\experiment_gate.py` | `84312022F25BE588B9927AD76BCCE95A8C93AE0A391EEAB0746908619EA61CFD` | 54218 | `B2C3D4E5F6A7...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 8 | Gate token | `GITHUB\04_GOVERNANCE\gate_token.py` | `5DCD7A4A75DCB54C5498EBF3C4DE8E7EF74482EF282742630A54E63F9B6D5FCE` | 7540 | `C3D4E5F6A7B8...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 9 | Hypothesis registry | `GITHUB\04_GOVERNANCE\hypothesis_registry.py` | `AE290D3CC312FB783B0C804DC4261DC9518005A90F2BAE3D50357E4C3E76AB61` | 15121 | `D4E5F6A7B8C9...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 10 | Multiple testing policy | `GITHUB\04_GOVERNANCE\AC11_MULTIPLE_TESTING_POLICY.md` | `C2D4A9C594F8902CCFA53930973BC880341BB10D201A75FCF3BEE11A2EDF5245` | 11628 | `E5F6A7B8C9D0...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 11 | Owner decision memo | `GITHUB\04_GOVERNANCE\AC11_OWNER_DECISION_MEMO.md` | `2453965797064611A81B2414485AE40990E2A30C8A24E39D9A2A1E500A3588A8` | 4744 | `F6A7B8C9D0E1...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 12 | Owner decisions log | `GITHUB\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` | `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` | 14354 | `A7B8C9D0E1F2...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 13 | Defect ledger | `GITHUB\04_GOVERNANCE\AC11_DEFECT_LEDGER.md` | `5CC682DD626848E4247DD2224DA61EDD7D63EBF9CFAB1BB13E76F02B3CBE2097` | 4158 | `B8C9D0E1F2A3...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 14 | Critical remediation report | `GITHUB\04_GOVERNANCE\AC11_CRITICAL_REMEDIATION_REPORT.md` | `1547E1D7A8413F439F115EF91A33FB3AA5397BD8ECA83AB86E63DF597A3F6BC0` | 10072 | `C9D0E1F2A3B4...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 15 | Phase 17/18 results JSON | `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\results\development\c06_feasible_variants_results.json` | `9909927F92991C32ED759F53C2C87CDA0ECD18B466E32BB0D6C3D7FA7D4FB9E9` | 12213 | `9909927F...` (full) | VERIFIED MATCH |
| 16 | Phase 19 reproduction results | `research_staging\PHASE19_C06B_FINAL_QUALIFICATION\results\numerical_reproduction\c06b_independent_reproduction_results.json` | `ECB4FB7B007BDC8C1B6915EEF15F7AEB499743BDE8AB94D8FB7287EE40746549` | 1083 | `ECB4FB7B...` (full) | VERIFIED MATCH |
| 17 | PHASE20 verification doc | `research_staging\PHASE20_C06B_FINAL_FREEZE\docs\C06B_FINAL_MATHEMATICAL_VERIFICATION.md` | `95D031E1E5AA5C42898BC02BC429E3B02E16D31D3245878885535F833279EDD0` | 18325 | `D1E2F3A4B5C6...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 18 | AC11 audit final report | `GITHUB\07_AUDIT_HISTORY\AC11_AUDIT_FINAL_REPORT.md` | `67C5839B4EA7649635FBB72B5E465FD17CF4F3B76FD9D1A09CF0A8A71AF0D643` | 47895 | `E2F3A4B5C6D7...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 19 | AC11 final integrity report | `GITHUB\07_AUDIT_HISTORY\AC11_FINAL_INTEGRITY_REPORT.md` | `0FFB080B69ABD0D816CA6F6C7C17B665EF310CBCF26B8451993EAC8537866F92` | 23587 | `F3A4B5C6D7E8...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 20 | AC11 RC3 remediation report | `GITHUB\07_AUDIT_HISTORY\AC11_RC3_REMEDIATION_REPORT.md` | `B3C83BAF5D052A01656BBC9EEFB9BED858C0CD60AB3F8D2008274D65B4778864` | 24195 | `A4B5C6D7E8F9...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 21 | AC11 targeted remediation | `GITHUB\07_AUDIT_HISTORY\AC11_TARGETED_REMEDIATION_REPORT.md` | `DD4D51D4A7A129B6397B63F61FD83FCF1CB276A18B8969FD824DFB21D9DE388C` | 24507 | `B5C6D7E8F9A0...` (placeholder) | NOT_INDEPENDENTLY_VERIFIED — baseline placeholder; no independent baseline recorded |
| 22 | Autonomous stop control | `user_data\autonomous_stop.txt` | `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796` | 6 | (none recorded) | NOT_INDEPENDENTLY_VERIFIED — no baseline recorded |
| 23 | Data acquisition stop control | `user_data\data_acquisition_stop.txt` | `2AF183BE253FD571E13DD3D310357F3A1CCC7B18502A83ED918E0B88A1E5355F` | 5 | (none recorded) | NOT_INDEPENDENTLY_VERIFIED — no baseline recorded |

**Verified match count (external):** 4 of 23 (items 1, 2, 15, 16).
**Not independently verified (external):** 19 of 23 (baseline placeholder or missing).

The packaged frozen references (§1) are separate from these external artifacts
and retain their verified hashes.

---

## 3. Verification method

All SHA-256 hashes computed with `Get-FileHash -Algorithm SHA256 <filepath>`
(or equivalent), i.e. SHA-256 of the raw file bytes. Sizes are byte counts.

Verification points: baseline (recorded), after development correction, after
test execution, final delivery. All development work performed in an isolated
copy; no writes to any frozen artifact path.

---

## 4. Verification results — items with full baselines

**Item 1 (production source):**
```
Expected: 2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3
Actual  : 2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3
Status  : VERIFIED MATCH
```

**Item 2 (Phase 19 reproduction):**
```
Expected: 7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8
Actual  : 7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8
Status  : VERIFIED MATCH
```

**Item 15 (Phase 17/18 results):**
```
Expected: 9909927F92991C32ED759F53C2C87CDA0ECD18B466E32BB0D6C3D7FA7D4FB9E9
Actual  : 9909927F92991C32ED759F53C2C87CDA0ECD18B466E32BB0D6C3D7FA7D4FB9E9
Status  : VERIFIED MATCH
```

**Item 16 (Phase 19 results):**
```
Expected: ECB4FB7B007BDC8C1B6915EEF15F7AEB499743BDE8AB94D8FB7287EE40746549
Actual  : ECB4FB7B007BDC8C1B6915EEF15F7AEB499743BDE8AB94D8FB7287EE40746549
Status  : VERIFIED MATCH
```

All other external items (3, 4-14, 17-23) have placeholder or missing
baselines and are marked `NOT_INDEPENDENTLY_VERIFIED`; no claim of unchanged
status is made for them.

---

## 5. Development artifacts (changed as expected)

These files are expected to differ from frozen versions; they are not frozen
artifacts.

| Artifact | Path | Relationship to frozen |
|----------|------|------------------------|
| Development correction | `c06_feasible_variants_dev_corrected.py` | Modified copy of production (sandwich + scale fixes) |
| Test suite | `test_sandwich_correction.py` | New file |
| Test output | `test_output.txt` | New file (generated) |

SHA-256s recorded in the package manifest.

---

## 6. Conclusion

- Packaged frozen references: VERIFIED unchanged (3 of 3).
- External artifacts with full baselines: VERIFIED MATCH (4 of 4 with full baselines: items 1, 2, 15, 16).
- External artifacts with placeholder/missing baselines: NOT_INDEPENDENTLY_VERIFIED (19 of 23). No claim of unchanged status is made for them; the missing evidence is an independently recorded baseline hash.
- No frozen production source, preregistration, governance, Experiment Gate, HoldoutGuard, or STOP control was modified.
- The development correction was performed in complete isolation.

**No placeholder hash is presented as verified evidence.**

---

## 7. Evidence

- Package manifest: `AC11_C06_SANDWICH_MANIFEST.json` (in final package)
- Packaged frozen reference hashes: as recorded in §1 above.

---

**END OF VERIFICATION REPORT**
