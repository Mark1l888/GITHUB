# MISSING FILES — AC11 REVIEW HANDOFF

This file lists evidence that was expected but could not be obtained, approval records that do not exist, and other gaps. Absence of a file is NOT replaced by an assumption about its content.

## 1. Expected files NOT FOUND

| Expected file | Searched locations | Reason / Notes |
|---------------|-------------------|----------------|
| `requirements.txt` | Project root `D:\ft_userdata\`, `research_staging\` | No project-level requirements.txt found. Dependency versions available only via `research_venv\Lib\site-packages\` (Python virtual environment, not copied — contains third-party libraries only). |
| `pyproject.toml` | Project root `D:\ft_userdata\`, `research_staging\` | No project-level pyproject.toml found. Only third-party package pyproject.toml files exist inside `research_venv\`. |
| `poetry.lock` | Project root `D:\ft_userdata\`, `research_staging\` | Not found. |
| `uv.lock` | Project root `D:\ft_userdata\`, `research_staging\` | Not found. |
| `Pipfile.lock` | Project root `D:\ft_userdata\`, `research_staging\` | Not found. |
| `conftest.py` | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\tests\` | No conftest.py in AC11 test directory. Tests are standalone scripts run via `run_all_tests.py` (subprocess per file), not via pytest collection. |
| `pytest.ini` / `setup.cfg` / `tox.ini` | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\` | No pytest configuration file found. Tests executed via `run_all_tests.py` subprocess runner. |

## 2. Approval records NOT FOUND (do not exist)

| Record | Status | Notes |
|--------|--------|-------|
| Critic approval (`critic_signoff = APPROVED` + `critic_id`) | **NOT FOUND** | Status is PENDING. Independent critic has not signed off. This agent does not and cannot set critic_signoff = APPROVED. |
| `can_run_confirmatory = ALLOW` | **NOT DONE** | Governance gate blocks confirmatory without critic approval. |
| Preregistration freeze (v1.4.1-RC3-DRAFT frozen) | **NOT DONE** | Preregistration remains in DRAFT status, not frozen. SHA-256 recorded but freeze not applied. |
| Research Status lifted from PAUSED | **NOT DONE** | Research Status = PAUSED remains in effect. |
| Owner approval for confirmatory execution | **NOT FOUND** | Owner decisions are PROPOSED/PENDING, not approved. |

## 3. Timestamp

| Item | Status | Notes |
|------|--------|-------|
| External trusted timestamp (TSA/OpenTimestamps) for v1.4.1-RC3 | **NOT OBTAINED** | `AC11_TIMESTAMP_PROOF.md` states: NO external TSA/OpenTimestamps claimed. Local timestamp recorded only. Timestamp from v1.4.0 must NOT be used as proof for v1.4.1. |

## 4. Confirmatory execution

| Item | Status | Notes |
|------|--------|-------|
| Confirmatory A execution results | NOT EXECUTED | Blocked by governance (no critic approval, can_run_confirmatory not ALLOW, Research Status PAUSED). |
| Confirmatory B execution results | NOT EXECUTED | Same as above. |
| Checkpoint files from confirmatory runs | NOT FOUND | No confirmatory runs have been performed. |
| Result inventory directories (confirmatory output) | NOT FOUND | No confirmatory output exists. |

## 5. Runtime / dependency files not available as project manifests

| Item | Status | Notes |
|------|--------|-------|
| Project-level dependency manifest (requirements.txt, pyproject.toml, etc.) | NOT FOUND | Only the `research_venv\` virtual environment exists with installed packages. No lock file at project level. |
| Python version info from project config | NOT FOUND | Must be obtained from runtime environment (`research_venv\python.exe`). |

## 6. Other evidence not obtainable

| Item | Status | Notes |
|------|--------|-------|
| `AC11_RELEASE_NOTES.md` for RC3 | NOT FOUND | RC3 release notes not present in RC3 directory (present for v1.3.0-AC11 releases only). |
| `AC11_SOURCE_MANIFEST_SHA256.json` from __audit_bundle | Different version | The __audit_bundle copy is RC2-based; the RC3 copy is from `code/` directory and was included. |
| Test runner stdout/stderr log (last run) | NOT FOUND | `run_all_tests.py` exists but no captured stdout/stderr log from the last run was found in the RC3 directory. |

---

**Note:** All 67 files listed in `AC11_REVIEW_HANDOFF_INDEX.md` have been verified: SHA-256 of original and copy match for every file. No source code, preregistration, seed, or governance file was modified during this handoff preparation.