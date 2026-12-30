# F-M04 / P-07 / P-11 Behavioural Evidence Report (V2)

## Overview

This document reports on the regeneration of P-07 and P-11 behavioural evidence.
The previous records for P-07 Python, P-07 PS, and P-11 failed through
`DependencyGraphError` (not the intended behavioural assertions) because the
dependency graph authenticates `trust_bootstrap.py`'s hash/size and was not
re-pinned inside the disposable copy. This V2 report documents the corrected
procedure and results.

## Procedure applied (§5.1), per affected mutant

For every affected mutant (P-07 ×2 variants, P-11):

1. Created a fresh disposable copy of the immutable V3.2 Candidate.
2. Applied the intended mutation (canonical patch).
3. Re-pinned the dependency manifest ONLY inside that disposable copy, using
   the exact resulting source bytes (all `code/trust_bootstrap.py` entries in
   `method_implementation_dependencies.json` updated to the new hash/size).
4. Verified the dependency graph before execution (all 12 entries match).
5. Ran the exact target test.
6. Confirmed the test fails for the intended behavioural reason.
7. Ran the corresponding neutral control using the same dependency-graph
   preparation; confirmed it passes.
8. Preserved the exact source, patch, manifest, logs, JUnit XML, and hashes.

The official V3.2 Candidate dependency manifest remains UNCHANGED
(SHA-256: `5ef52b61aa62095eb07450bab782d0c72e5e6ff98c8575a0372f88055e11e11b`).
Re-pinning occurs only inside disposable copies.

## P-11 — valid behavioural kill

| Record type | Result | rc | Notes |
|-------------|--------|----|-------|
| Baseline | PASS | 0 | Import shadowing not present; `build_verified_bootstrap_plan` succeeds |
| Mutant | FAIL | 1 | Import shadowing check disabled by P-11.patch; shadow module at package root not detected; `pytest.raises(BootstrapTrustError)` → `DID NOT RAISE` → FAIL |
| Neutral control | PASS | 0 | Import shadowing guard intact; clean root passes |

P-11 is a **valid behavioural kill**. The dependency graph was re-pinned before
execution so that `DependencyGraphError` does not mask the intended
import-shadowing behaviour.

## P-07 — NOT a valid behavioural kill (documented limitation)

| Record type | Variant | Result | rc | Notes |
|-------------|---------|--------|----|-------|
| Baseline | python_launcher_hash | PASS | 0 | Launcher check enforced; tampered pin → `BootstrapTrustError` → caught |
| Mutant | python_launcher_hash | PASS | 0 | Launcher check disabled → passes → import-shadowing guard raises `BootstrapTrustError` (root `trust_bootstrap.py` ≠ `code/trust_bootstrap.py`) → `pytest.raises` catches → PASS |
| Neutral control | python_launcher_hash | PASS | 0 | Import shadowing guard intact |
| Baseline | ps_launcher_file_hash | PASS | 0 | As above (PS pin) |
| Mutant | ps_launcher_file_hash | PASS | 0 | Launcher check disabled → import-shadowing masks → PASS |
| Neutral control | ps_launcher_file_hash | PASS | 0 | Import shadowing guard intact |

**P-07 is NOT a valid behavioural kill in this environment.**

Root cause: the V3.2 Candidate contains a root-level `trust_bootstrap.py`
(SHA-256 `5f670cf9...`) that differs from `code/trust_bootstrap.py`
(SHA-256 `31ada485...`). `build_verified_bootstrap_plan`'s import-shadowing
guard (`assert_no_import_shadowing`, line 1357) detects this root-level shadow
and raises `BootstrapTrustError`. The P-07 target test wraps
`build_verified_bootstrap_plan` in `pytest.raises(BootstrapTrustError)`, so
this error is caught and the test PASSES — masking the launcher-check
disablement. Baseline and mutant both pass (rc=0), so there is no differential
behavioural failure.

This is a pre-existing V3.2 characteristic unrelated to the dependency graph.
The dependency graph was correctly re-pinned for P-07; the masking is caused by
the import-shadowing guard, not the dependency graph.

## P-07 separation (§5.2)

The two P-07 variants are independently isolated:
- Python launcher hash validation (`test_python_launcher_hash_mismatch_rejected`)
- PowerShell launcher file-hash validation (`test_ps_launcher_hash_mismatch_rejected`)

Each has its own baseline, mutant, neutral control, patch, source hash,
dependency-manifest hash, execution record, and target node. Neither variant is
a valid behavioural kill (both masked by import-shadowing).

## P-07 PowerShell runtime (§5.3)

The P-07 PS variant is a **Python-level file-hash comparison** of
`bootstrap_launcher.ps1` (verifying the `ps_launcher_sha256` pin in the
bootstrap trust JSON). It does **not** launch or execute PowerShell.

| Property | Value |
|----------|-------|
| `powershell.exe` | Available (Windows PowerShell 5.1) |
| `pwsh` (PowerShell Core) | NOT installed |
| PowerShell runtime execution performed | NO |
| P-07 PS variant described as runtime test | NO — correctly described as file-hash test |

No PowerShell runtime was installed, no system configuration was changed, and no
claim is made that P-07 PS variant execution occurred via PowerShell runtime.
Runtime behaviour is retained as **`NOT EXECUTED` / `NOT VERIFIED`**. No
runtime result was fabricated and no acceptance criterion was changed.

## Canonical patch note (§6)

For P-07 and P-11, the canonical patch itself does **not** include
dependency-manifest re-pinning. The separate disposable-copy re-pinning evidence
is preserved in `disposable_executions/` (transient, removed after capture) and
documented in the execution records (`dependency_manifest_sha256` fields and the
manifest). The original patches and their historical hashes are unaltered.
