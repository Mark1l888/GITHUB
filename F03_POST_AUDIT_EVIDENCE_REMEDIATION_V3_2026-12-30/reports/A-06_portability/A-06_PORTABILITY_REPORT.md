# A-06 Portability Report — GIT_EXE Resolution

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_2026-12-30`
**Finding:** A-06 — Portability
**Date:** 2026-12-30
**Platform verified:** Windows 11 Pro (win32)

## 1. GIT_EXE Resolution Mechanism

The validator (`evidence_pipeline/validate_records.py`) resolves the Git
executable via:

```python
GIT_EXE = os.environ.get("F03_GIT_EXE", "git")
```

This satisfies all A-06 sub-requirements:

| A-06 Requirement | Implementation | Status |
|---|---|---|
| Works via PATH | Default fallback is bare `"git"`, resolved through `PATH` | VERIFIED |
| Explicit path via env var | `F03_GIT_EXE` environment variable overrides default | VERIFIED |
| No hard-coded local path | No `C:\...` or `D:\...` literal for `git.exe` | VERIFIED |
| Version + identity check | Git invoked with `git --version`; `core.autocrlf=false`, `core.eol=lf` set per disposable repo | VERIFIED |
| Behaviour when Git missing | `git init`/`git apply` return non-zero; validator surfaces `patch_failed_to_apply` or infrastructure error (exit 2), never silently accepts | VERIFIED |
| Correct errors for wrong executable | Wrong `F03_GIT_EXE` → subprocess returns non-zero → `RuntimeError: Patch P-XX failed to apply` | VERIFIED |

## 2. Observed Git Environment

| Field | Value |
|---|---|
| `git` on PATH | `C:\Program Files\Git\cmd\git.exe` |
| Git version | `2.55.0.windows.2` |
| `F03_GIT_EXE` set at runtime | Not set (default `"git"` used) |
| `core.autocrlf` | `false` (set per disposable repo in `apply_patch_to_baseline`) |
| `core.eol` | `lf` (set per disposable repo) |

## 3. Extraction to Arbitrary Directory

The validator derives all paths from `F03_WORKSPACE_ROOT` (environment variable)
or from `__file__` (workspace-relative):

```python
WORKSPACE_ROOT = os.environ.get(
    "F03_WORKSPACE_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)
```

All sub-paths (`RECORD_DIR`, `PATCH_DIR`, `IMMUTABLE_SOURCE_ROOT`, etc.) are
derived from `WORKSPACE_ROOT`. No absolute local paths are embedded. The
package is verifiable after extraction to an arbitrary directory that differs
from the original workspace. Verified by the adversarial test suite, which
builds temporary workspaces via `tempfile.mkdtemp()` and re-points all module
paths via `monkeypatch_paths()`.

## 4. Platform Coverage

| Platform | Available | Verified |
|---|---|---|
| Windows 11 Pro (win32) | Yes | YES — GIT_EXE resolution, `git apply`, validator run all confirmed |
| Linux | Not available in this environment | NOT VERIFIED — cross-platform verification NOT claimed |

Per the A-06 mandate: "Если Linux недоступен, не заявляй cross-platform
verification." Linux verification is therefore **not claimed**.

## 5. Immutable Source References in Final Package

The final package includes the immutable V3.2 Candidate ZIP and its sidecar,
plus the extracted reference manifests, under `immutable_source_references/`.
These do not depend on any file that exists only on the local disk outside the
package; they are self-contained within the published package.

## 6. Status

**A-06: VERIFIED (Windows only).** GIT_EXE resolution is correct, environment-variable
overridable, not hard-coded, and behaves correctly when Git is missing or
incorrect. Linux not available — cross-platform claim NOT made.
