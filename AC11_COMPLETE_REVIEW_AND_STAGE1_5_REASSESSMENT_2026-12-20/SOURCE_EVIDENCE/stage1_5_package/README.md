# AC-11 Stage 1 Statistical Remediation — 2026-12-19

**STATUS: IMPLEMENTATION REMEDIATION COMPLETE — STATISTICAL SIGN-OFF BLOCKED**

This is a **new, separate version candidate**. It does not modify, replace or
rehabilitate the frozen Stage 8 V2 baseline
`AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19/`, which remains byte-unchanged
as historical evidence.

## Identity

| Item | Value |
|---|---|
| Base commit | `58e224ee59a01d877eaf2434bef0c7c075339fc7` |
| Previous commit | `161d201d58dea6c6252594d1f9f69d29721dcbd7` |
| Frozen preregistration | v1.4.0-AC11, SHA-256 `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` |
| Branch | `ac11-stage1-statistical-remediation-2026-12-19` |
| Publication commits | `177782ed…` (Stage 1.1 initial), `024b9200…` (EOL checksum correction), `ea81c744…` (Stage 1.2 functional/evidence), `084ddaae…` (Stage 1.2 documentation identity correction); Stage 1.3 checksum/evidence correction = current tip; final HEAD via branch ref |
| Governance | Research Status PAUSED; STOP files unchanged; confirmatory execution PROHIBITED |

## What this package is

1. A byte-identical **source mirror** of the frozen V2 candidate modules
   (`corrected_candidate/`), so that corrected hashes refer to exactly the bytes
   that would be imported.
2. **Corrected manifests** (`manifests/`): all eight source SHA-256 values, both
   `_manifest_hash` values, and a prospective Release Lock draft, recomputed
   from actual bytes.
3. **New deterministic guardrails** (`remediation/guardrails.py`) implementing
   safeguards *already required by the frozen preregistration* (invalid-fraction
   stop, full denominator, exact descriptive reporting) and transparent
   family/series acceptance logic. It implements **no new statistical method**.
4. **Deterministic tests** (`tests/`) — 72 new deterministic tests, no RNG, no
   Monte Carlo, no confirmatory pipeline, no seed consumption. The 13 frozen
   Stage 8 V2 tests are re-run unchanged as regression evidence.
5. **Evidence and analysis documents** (`docs/`, root `*.md`) including the full
   eligibility crosswalk (278 rows), disposition crosswalk, F-07 derivation,
   HAC/DWB/block-wild analysis, owner-decision registers, and the independent
   critic handoff.

## What this package is NOT

* NOT an approved confirmatory release.
* NOT a statistical PASS or proof of method validity.
* NOT an owner decision. Every item in `OWNER_DECISIONS_REQUIRED.md` remains open.
* NOT a modification of the frozen preregistration, STOP files or governance state.
* NOT a re-run of Validation A/B, Series A/B, Monte Carlo coverage or any confirmatory computation.

## Status separation (do not merge these)

| Status | Value |
|---|---|
| Implementation / test-evidence | PASS (67 new deterministic + 13 regression tests) |
| Source provenance | PASS for the new candidate manifests; FAIL for frozen V2 baseline (documented, not retro-fixed) |
| Protocol conformance | PARTIAL — code conforms to frozen safeguards; statistical method defects require prospective change |
| Statistical sign-off | **BLOCKED — owner decisions required** |
| Governance authorization | NOT GRANTED |
| Confirmatory execution authorization | NOT GRANTED |

## Quick verification (Windows / PowerShell)

```powershell
# 1. byte-level source and manifest consistency
python -m pytest tests\test_remediation.py -q

# 2. frozen Stage 8 regression
python -m pytest ..\AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19\tests\test_ac11_remediation.py -q

# 3. line-ending policy (scoped to this package only)
git check-attr text eol -- corrected_candidate\ac11_common.py manifests\candidate_source_manifest.json README.md SHA256SUMS.txt tests\test_remediation.py ..\00_HOME\README.md
```

All three commands are read-only with respect to research data and do not
construct a confirmatory RNG.

## Reading order

1. `REMEDIATION_REPORT.md` — what was done and why.
2. `STATISTICAL_FINDINGS_REGISTER.md` — finding-by-finding disposition.
3. `SOURCE_PROVENANCE_AUDIT.md` — the manifest/hash defect and its correction.
4. `ELIGIBILITY_CROSSWALK.md` + `docs/INDEPENDENT_DATA_AUDIT_EVIDENCE.md`.
5. `TASK_DISPOSITION_CROSSWALK.md`.
6. `BOOTSTRAP_FINITE_B_ANALYSIS.md` + `docs/INDEPENDENT_QUANT_ANALYSIS_EVIDENCE.md`.
7. `PROSPECTIVE_METHOD_CORRECTIONS.md`.
8. `OWNER_DECISIONS_REQUIRED.md` / `MINIMUM_OWNER_DECISIONS.md`.
9. `INDEPENDENT_CRITIC_HANDOFF.md` + `INDEPENDENT_CRITIC_PROMPT.md`.
