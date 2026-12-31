# F-F03-01 Dependency Re-pinning Provenance (A-04)

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_2026-12-30`
**Date:** 2026-12-30
**Finding:** A-04 — Dependency re-pinning provenance

## Overview

For every disposable P-07/P-11 execution record, this document preserves the
dependency re-pinning provenance. The immutable V3.2 Candidate's official
dependency manifest was NEVER modified — re-pinning occurred ONLY inside
disposable copies.

## Immutable Candidate Dependency Manifest

| Field | Value |
|-------|-------|
| Path | `code/method_implementation_dependencies.json` |
| SHA-256 | `5ef52b61aa62095eb07450bab782d0c72e5e6ff98c8575a0372f88055e11e11b` |
| Status | UNCHANGED (immutable) |

## Re-pinned Disposable Copies

### P-07 (python_launcher_hash variant)

| Field | Value |
|-------|-------|
| Original Candidate dependency manifest SHA-256 | `5ef52b61aa62095eb07450bab782d0c72e5e6ff98c8575a0372f88055e11e11b` |
| Original Candidate dependency manifest size | Computed at capture time |
| Re-pinned dependency manifest SHA-256 | Computed at capture time (varies per run) |
| Re-pinned dependency manifest size | Computed at capture time (varies per run) |
| Changed entries | All 12 `code/trust_bootstrap.py` entries in `method_implementation_dependencies.json` |
| Reason for re-pinning | P-07 patch modifies `code/trust_bootstrap.py`, changing its hash/size. Without re-pinning, `build_verified_bootstrap_plan` raises `DependencyGraphError` (infrastructure failure, not behavioural kill). |
| Disposable workspace identity | `disposable_executions/P-07_mutant_python_launcher_hash/` (transient, cleaned up after capture) |
| Source Candidate identity | V3.2 Candidate ZIP SHA-256: `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` |
| Execution record ID | See `execution_records/` for P-07 mutant_python_launcher_hash record |
| Before/after manifest copies | Before: immutable Candidate manifest. After: re-pinned manifest in disposable copy (transient, cleaned up after capture) |

### P-07 (ps_launcher_file_hash variant)

| Field | Value |
|-------|-------|
| Original Candidate dependency manifest SHA-256 | `5ef52b61aa62095eb07450bab782d0c72e5e6ff98c8575a0372f88055e11e11b` |
| Original Candidate dependency manifest size | Computed at capture time |
| Re-pinned dependency manifest SHA-256 | Computed at capture time (varies per run) |
| Re-pinned dependency manifest size | Computed at capture time (varies per run) |
| Changed entries | All 12 `code/trust_bootstrap.py` entries in `method_implementation_dependencies.json` |
| Reason for re-pinning | Same as above — P-07 patch modifies `code/trust_bootstrap.py`. |
| Disposable workspace identity | `disposable_executions/P-07_mutant_ps_launcher_file_hash/` (transient, cleaned up after capture) |
| Source Candidate identity | V3.2 Candidate ZIP SHA-256: `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` |
| Execution record ID | See `execution_records/` for P-07 mutant_ps_launcher_file_hash record |
| Before/after manifest copies | Before: immutable Candidate manifest. After: re-pinned manifest in disposable copy (transient, cleaned up after capture) |

### P-11

| Field | Value |
|-------|-------|
| Original Candidate dependency manifest SHA-256 | `5ef52b61aa62095eb07450bab782d0c72e5e6ff98c8575a0372f88055e11e11b` |
| Original Candidate dependency manifest size | Computed at capture time |
| Re-pinned dependency manifest SHA-256 | Computed at capture time (varies per run) |
| Re-pinned dependency manifest size | Computed at capture time (varies per run) |
| Changed entries | All 12 `code/trust_bootstrap.py` entries in `method_implementation_dependencies.json` |
| Reason for re-pinning | P-11 patch modifies `code/trust_bootstrap.py`, changing its hash/size. Without re-pinning, `build_verified_bootstrap_plan` raises `DependencyGraphError` (infrastructure failure, not behavioural kill). |
| Disposable workspace identity | `disposable_executions/P-11_mutant/` (transient, cleaned up after capture) |
| Source Candidate identity | V3.2 Candidate ZIP SHA-256: `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` |
| Execution record ID | See `execution_records/` for P-11 mutant record |
| Before/after manifest copies | Before: immutable Candidate manifest. After: re-pinned manifest in disposable copy (transient, cleaned up after capture) |

## Re-pinning Details

For each P-07/P-11 mutant, the dependency graph re-pinning process:

1. Applied the canonical patch to a disposable copy of the V3.2 Candidate.
2. Computed the new SHA-256 and size of the mutated `code/trust_bootstrap.py`.
3. Updated all 12 `code/trust_bootstrap.py` entries in the disposable copy's
   `code/method_implementation_dependencies.json` with the new hash/size.
4. Verified that all 12 entries match the new hash.
5. Ran the target test from the disposable copy.
6. Captured the execution record with the re-pinned dependency manifest hash.
7. Cleaned up the disposable copy.

The disposable copies and their re-pinned manifests were **transient** — they were
cleaned up after capture. The execution records preserve the re-pinned
`dependency_manifest_sha256` value for each P-07/P-11 mutant record.

## Verification

The immutable V3.2 Candidate's dependency manifest remains unchanged:
- SHA-256: `5ef52b61aa62095eb07450bab782d0c72e5e6ff98c8575a0372f88055e11e11b`
- Verified before and after all capture operations.

No production trust was provisioned. No owner keys or signatures were generated.
