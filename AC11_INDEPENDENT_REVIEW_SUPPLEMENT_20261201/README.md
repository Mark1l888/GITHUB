# AC-11 Independent Review Evidence Supplement

**Supplement name:** `AC11_INDEPENDENT_REVIEW_SUPPLEMENT_20261201`  
**Created:** 2026-12-01  
**Purpose:** Read-only supplement to the AC-11 independent methodological review evidence bundle. Primary evidence for independent verification of AC-11 Variant A diagnostic run, Validation A/B per-DGP results, 275/304 task reconciliation, RC4 source integrity, β₁=0.10 claim boundary, and Hypothesis Registry state.  
**Scope:** Read-only collection of existing primary evidence files. No computations, no experiments, no changes to source code, preregistration, gate, registry, ledger, or holdout.  
**Source repository:** `Mark1l888/GITHUB` (private), base branch `ac11-independent-review-evidence-20261201`, original commit `cfed793a12d4e32590887f1433c7e8a131b0b8c2`  
**Supplement branch:** `ac11-independent-review-supplement-20261201`  

---

## Structure

| Directory | Contents |
|---|---|
| `01_variant_a_raw_results/` | Variant A raw results: final JSON, checkpoint, execution log, monitor log, supervision log, canonical path pointer |
| `02_stop_and_runtime_provenance/` | STOP file and runner source for STOP/runtime contradiction analysis |
| `03_validation_a_b_per_dgp/` | All 42 Validation A + 42 Validation B per-DGP JSON results, manifests, aggregates, multiple-testing outputs, historical dgp_ac.py |
| `04_275_vs_304_task_reconciliation/` | Computation matrix, confirmatory log (304 tasks), Variant A checkpoint (275 tasks), diagnostic log |
| `05_rc4_canonical_source_and_manifests/` | RC4 canonical source (manifest, release lock, runner, dgp_ac) + historical/non-canonical copies |
| `06_beta_010_claim_boundary/` | Preregistration v1.4.0-AC11 and experiment gate for β₁=0.10 boundary analysis |
| `07_hypothesis_registry/` | Persisted Hypothesis Registry (hypotheses.jsonl) and registry module |

**Root files:**
- `README.md` — this document
- `SHA256_MANIFEST.csv` — file inventory with SHA-256, original paths, verification status
- `MISSING_EVIDENCE.md` — evidence that was expected but not found
- `AC11_EVIDENCE_SUPPLEMENT_REPORT.md` — full report with answers to all seven evidence groups

---

## SHA-256 Verification

Every file in this supplement was copied byte-for-byte from its original source. SHA-256 hashes were computed for both original and copy; all copies match their originals. See `SHA256_MANIFEST.csv` for the complete inventory.

**Hashes of particular significance:**
- `ci_coverage_confirmatory_confirm_A.json`: `82e027e09caeebea89a3470d20c4313c321a795df738f3d25bd51f2c22872888`
- `ci_coverage_confirm_A_resume_checkpoint.json`: `33bd43c21f5cfea5f5844ec6c79797e75672de261dd3d12d0836929106ae9ce7`
- `ac11_runner_common.py` (RC4 canonical): `ce6d99ade18591ee713e4cac89f760a407ee9b8e1d3046345ece6efbf8780390` — matches `AC11_SOURCE_MANIFEST_SHA256.json` entry
- `dgp_ac.py` (RC4 canonical): `c4a33499155a0bcc1c4fb82c315e2a2492a8498cda86674a921b1841187a61e6` — matches `AC11_SOURCE_MANIFEST_SHA256.json` entry
- `dgp_ac.py` (historical, RC3 or earlier): `13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03` — matches expected hash
- `autonomous_stop.txt`: `61178bce3fe449d77fb07ecac554330754dd70765362506d08579df57128d796` — matches STOP SHA-256 recorded in supervision log
- `AC11_PREREGISTRATION_V1_4_0_AC11.md`: `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` — matches `PREREGISTRATION_PINNED_SHA256` in runner code
- `experiment_gate.py`: `144ee6d98517f2897b6dbc993295dae94bc6a1f99f933967ee0ac26b57ddb815` — matches source manifest entry
- `hypothesis_registry.py`: `ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61` — matches source manifest entry

---

## Key Findings Summary

### Group 1 — Variant A provenance
Run ID `ac11_20261129T230625Z_55ad658e`, seed `5449285038804078282`, 275/275 tasks completed, 825 coverage observations. Execution mode: diagnostic, variant: A. All primary files (JSON, checkpoint, log) present and verified.

### Group 2 — STOP/runtime contradiction
`enforce_stop()` halts only on literal `"STOP"` content. Current STOP file contains `"STOP"` (hash `61178bce...`). Supervision log records same hash but claims STOP was `"CLEAR_DIAGNOSTIC_ONLY"` during the run — **contradiction between hash evidence and log claim**. STOP file LastWriteTime (2026-11-30 16:26:36) is AFTER run completion (2026-11-30 13:23:51Z). Cannot verify STOP state at run start time (2026-11-29 23:06:25Z).

### Group 3 — Validation A/B per-DGP
All 42 Validation A and 42 Validation B per-DGP results present. Historical `dgp_ac.py` (SHA-256 `13a66086...`) found and matches expected hash. Validation A/B use `dgp_ac.py` hash `13a66086...`, distinct from RC4 canonical `c4a33499...`.

### Group 4 — 275 vs 304 reconciliation
Variant A checkpoint shows 275 completed tasks. Confirmatory log shows 304 computations. Difference: 29 tasks. Exclusion reasons not derivable from count difference alone; task-level comparison needed.

### Group 5 — RC4 canonical manifest
`AC11_SOURCE_MANIFEST_SHA256.json` hash `0ab566bf...` matches `AC11_RELEASE_LOCK.json` source_manifest hash. RC4 `ac11_runner_common.py` and `dgp_ac.py` hashes match manifest entries. Historical `dgp_ac.py` (`13a66086...`) differs from RC4 canonical (`c4a33499...`).

### Group 6 — β₁=0.10 claim boundary
β₁=0.10 IS present in Variant A diagnostic run (64 tasks across AC-P1 through AC-P8). β₁=0.10 IS present in Validation A/B confirmatory family (positive controls). `can_run_diagnostic()` explicitly states diagnostic conveys NO claim-bearing permission. No explicit diagnostic/report-only vs claim-bearing task separation found in code.

### Group 7 — Hypothesis Registry
`AC-11-CI-DIAGNOSTIC` found in persisted `hypotheses.jsonl`. Status: `EXPLORATORY`. Created: 2026-11-29T22:00:59.398207+00:00. Entry hash: `235d9cca49d8da9dc8a154aa2415779e69fd0d9263e0d6f16bbe2d7193742ad4`. No trial records link to this hypothesis. No blocked attempts.

---

## Missing Evidence

See `MISSING_EVIDENCE.md` for items that were expected but could not be obtained, including:
- `AC11_AUDIT_CELL_RESULTS.csv` — not found
- Row-level reconstruction CSV — not found
- Runtime source manifest (separate provenance file) — not found
- Historical STOP file content at run start time — not verifiable

---

## Constraints

This supplement is read-only evidence collection. No code was modified, no experiments were run, no computations were reproduced. Original project files remain unchanged.