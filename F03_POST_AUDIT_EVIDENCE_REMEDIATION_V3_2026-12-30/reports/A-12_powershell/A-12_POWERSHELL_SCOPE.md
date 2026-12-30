# A-12 PowerShell Wording — Scope Clarification

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_2026-12-30`
**Finding:** A-12 — PowerShell wording
**Date:** 2026-12-30

## 1. Mandatory Separation

Per A-12, two categories are strictly distinguished and results are never
transferred between them:

| Category | Description | Runtime used? | Status field |
|---|---|---|---|
| **P-07 PS variant** | Python-level `.ps1` file-hash comparison (`bootstrap_launcher.ps1` hash vs `ps_launcher_sha256` pin in bootstrap trust JSON) | NO — PowerShell runtime NOT executed | `EXECUTED_AND_VERIFIED` (file-hash) |
| **H03/N03 PowerShell 5.1 runtime tests** | Separate runtime tests exercising `powershell.exe` v5.1 | YES — PowerShell 5.1 runtime | `NOT_EXECUTED` / `NOT_VERIFIED` (this environment) |

## 2. P-07 PS Variant — What It Is

The P-07 `ps_launcher_file_hash` variant validates, at Python level, the SHA-256
file hash of `bootstrap_launcher.ps1`. It does **not** launch, invoke, or execute
PowerShell. It is a file-integrity check performed by the Python evidence
pipeline (`capture_execution.py` / `validate_records.py`).

- `powershell.exe` availability: Windows PowerShell 5.1 is present on the host.
- PowerShell runtime execution performed for P-07 PS variant: **NO**.
- P-07 PS variant described as a runtime test: **NO** — correctly described as a
  file-hash test.
- Execution record: `execution_records/` contains
  `baseline_ps_launcher_file_hash`, `mutant_ps_launcher_file_hash`,
  `neutral_control_ps_launcher_file_hash` records. The mutant is classified
  `VALID_KILL` (rc=1, behavioural failure signature present).

## 3. H03/N03 PowerShell 5.1 Runtime Tests

The test `adversarial_tests/test_validator_rejection.py` and the Candidate
suite `regression/v32_clean_extract/tests/test_h03_powershell_51_runtime.py`
reference PowerShell 5.1 runtime behaviour. In this environment:

- `powershell.exe` v5.1: available on host.
- PowerShell 5.1 runtime tests executed as part of this V3 task: **NO**.
- No runtime result claimed, no result fabricated.

Status: **`NOT_EXECUTED` / `NOT_VERIFIED`** — explicitly documented as a
limitation, not transferred to the P-07 PS variant result.

## 4. Status Summary

| Item | Status | Basis |
|---|---|---|
| P-07 PS variant (file-hash) | `EXECUTED_AND_VERIFIED` | Python-level hash comparison; record `VALID_KILL` |
| PowerShell 5.1 runtime tests | `NOT_EXECUTED` / `NOT_VERIFIED` | Runtime not invoked in this task |

**A-12: ADDRESSED.** P-07 PS variant results are NOT transferred to PowerShell
runtime tests, and vice versa. Each category carries its own explicit status.
