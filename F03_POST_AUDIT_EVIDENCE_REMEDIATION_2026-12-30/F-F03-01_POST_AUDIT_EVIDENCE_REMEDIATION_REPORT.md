# F-F03-01 Post-Audit Evidence Remediation Report

## AC-11 V7 / V3.2
## Date: 2026-12-29
## Scope: F-M01, F-M02, F-M03, F-M04 + supporting reconciliations

## Workspace
`D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29\`

## Mission Summary

An independent adversarial audit of the published F-F03-01 mutation remediation
returned **VERDICT: VERIFIED WITH LIMITATIONS**, independently confirming all
eight original mutation kills: P-01, P-02, P-03, P-04, P-05, P-06, P-07, P-11.

This task remediates the four central deficiencies (F-M01 through F-M04) and
supporting findings, while preserving all original artifacts and the
independently confirmed mutation results. No original artifacts were modified.

## Status Matrix

| Criterion | Status | Evidence | Limitation |
|-----------|--------|----------|------------|
| Original eight P-ID behavioural kills | INDEPENDENTLY VERIFIED WITH LIMITATIONS | Independent auditor reproduced all 8; OpenCode re-verified all 8 mutated SHA-256 values via canonical patches | Auditor did not execute PowerShell runtime; P-07 PS variant is file-hash test |
| Canonical patch reproducibility | PASS | All 8 patches apply via `git apply --check` (rc=0) and `git apply` (rc=0); all mutated hashes match independently confirmed values | None |
| Machine-derived process return codes | PASS | Actual `subprocess.CompletedProcess.returncode` captured for all 27 executions; stored in machine-readable JSON records | None |
| Deterministic CSV generation | PASS | CSV SHA-256 `f2db000d...686f71` byte-identical on repeated runs; all values derived from execution records | None |
| P-07 Python evidence | PASS | Separate baseline (rc=0, PASS), mutant (rc=1, FAIL), neutral control (rc=0, PASS) records | None |
| P-07 PS file-hash evidence | PASS | Separate baseline (rc=0, PASS), mutant (rc=1, FAIL), neutral control (rc=0, PASS) records | None |
| Actual PowerShell runtime | NOT EXECUTED | `powershell.exe` v5.1 available but not used; `pwsh` not installed | P-07 PS variant is Python-level hash comparison, not runtime execution |
| Negative-control specificity | PASS | All 9 neutral controls pass (rc=0); no false kills | P-07/P-11 require dependency graph re-pinning for neutral controls |
| Historical/corrected CSV reconciliation | DOCUMENTED | M-ID CSV (5 UNDETECTED + 3 SKIP) vs P-ID CSV (8 VALID_KILL) vs regenerated CSV (9 VALID_KILL) documented | None |
| Official evidence authority | OWNER DECISION REQUIRED | Two options prepared (A: supplemental record, B: versioned package); neither selected by this task | Owner must choose |
| P-06 scope | DOCUMENTED | Helper-level `_default_python_exe()` verification; does not execute full launcher chain | Original acceptance wording determines sufficiency |
| DQ2 membership | PASS | 19/19 cells, 83+64=147 identities, digest pin matches | Separate criterion from mutation kills |
| DQ2 release status | DRAFT | Owner-pending; NOT release-ready | Do not confuse membership verification with release approval |
| AC-9 count reconciliation | PASS | 2 AC-9 pytest nodes + 29 H03/N03 entries = 31 aggregate records | Previously mischaracterized as "31 AC-9 tests" |
| V3.2 full-suite result | PARTIAL | 661 collected; 636 passed; 25 failed (all pre-existing test_package_layout.py infra issues); return code non-zero | 25 failures are `--package-profile`/sidecar issues, not mutation-related |
| Original artifact preservation | PASS | All immutable artifacts verified: audit bundle SHA-256, V3.2 Candidate SHA-256, V3.2 Evidence SHA-256, original source hash, original test hash | None |
| Governance state | UNCHANGED | STOP=ACTIVE, Research=PAUSED, can_run_confirmatory=NOT ALLOW, G-02=BLOCKED, H-09=BLOCKED, owner_approval=false | None |

## Evidence Levels Used

- **Independently verified by external auditor**: Original eight P-ID mutation kills
- **Reproduced by OpenCode**: Canonical patch application, mutated hash verification, execution records, CSV generation, validator tests
- **Verified only from existing logs**: V3.1 hash correction, DQ2 membership (from existing verifier output)
- **Not executed**: PowerShell runtime execution, confirmatory research
- **Blocked**: Official evidence authority (owner decision required)
- **Owner decision required**: F-M02 evidence authority resolution

## Final Status Wording

- **ORIGINAL MUTATION CRITERION — INDEPENDENTLY VERIFIED WITH LIMITATIONS**
- **CANONICAL PATCH REMEDIATION — PASS**
- **EXECUTION-RECORD EVIDENCE PIPELINE — PASS**
- **P-07 VARIANT EVIDENCE — PASS**
- **OFFICIAL EVIDENCE AUTHORITY — OWNER DECISION REQUIRED**
- **D9 — NOT VERIFIED**
- **AC-11 OVERALL — NOT VERIFIED**

## F-M01: Canonical Patch Regeneration

All eight canonical patches created in `canonical_patches/`:
- P-01.patch through P-11.patch (no P-08/P-09/P-10)
- Standard unified diff format, LF line endings, proper headers
- All apply via `git apply --check` and `git apply`
- All mutated SHA-256 values match independently confirmed values
- Original patches preserved unchanged

## F-M02: Evidence Authority Conflict

The official V3.2 Evidence ZIP contains the historical M-ID CSV (5 UNDETECTED + 3 SKIP) alongside a README claiming F-F03-01 is "fixed and verified." This is an internal authority conflict.

Two owner-decision options prepared in `owner_decision_material/F03_OWNER_DECISION_REQUIRED.md`:
- **Option A**: Supplemental authoritative record (designate regenerated CSV)
- **Option B**: New versioned Evidence package

**OWNER DECISION REQUIRED — NOT AUTHORIZED** — This task does not select either option.

## F-M03: Evidence Pipeline

Created execution-record-driven pipeline:
- `evidence_pipeline/capture_execution.py` — captures process results via pytest
- `evidence_pipeline/generate_csv.py` — generates CSV from records (no hard-coded outcomes)
- `evidence_pipeline/validate_records.py` — semantic validator (13/13 adversarial tests PASS)
- `generated_evidence/F03_MUTATION_EVIDENCE_REGENERATED.csv` — deterministic CSV
- `execution_records/` — 27 machine-readable JSON records

All 9 CSV rows classified as VALID_KILL based on actual execution records.

## F-M04: P-07 Variant Evidence

Six separate records captured for P-07:
- Python launcher hash: baseline, mutant, neutral control
- PS launcher file-hash: baseline, mutant, neutral control

The PS variant is a Python-level hash comparison of `bootstrap_launcher.ps1`, NOT PowerShell runtime execution. `powershell.exe` v5.1 is available but was not used.

## Supporting Reconciliations

- **AC-9 count**: 2 AC-9 + 29 H03/N03 = 31 total (corrected from mischaracterized "31 AC-9 tests")
- **P-06 scope**: Helper-level verification of `_default_python_exe()`, not full launcher chain
- **DQ2**: Membership PASS (19/19, 147 identities, digest match); Release status DRAFT (owner-pending)
- **V3.1 hash**: Corrected to `b7243ff8f740eb33203739981bde848c696cc15221210f78ccd09495da7320ac` per independent auditor
- **Historical V3 logs**: Unavailable; recorded as unresolved limitation
- **Full suite**: 661 collected, 636 passed, 25 failed (pre-existing test_package_layout.py infra issues)

## Owner Boundary

The following state remains unchanged:
- STOP = ACTIVE
- Research Status = PAUSED
- can_run_confirmatory = NOT ALLOW
- G-02 = BLOCKED BY OWNER
- H-09 = BLOCKED BY OWNER
- owner_approval = false

No confirmatory research, protected holdout access, production changes, or GitHub publication performed.

## Deliverable Inventory

See `manifests/SHA256_MANIFEST.json` for complete file inventory with SHA-256 values and byte counts.

Total: 188 files, 509,241 bytes across all deliverable directories.
