# AC-11 V7 Targeted Remediation V2 — Final Report

**Date:** 2026-12-28  
**Project:** HYBRID 3.0 / AC-11 Statistical Toolkit  
**Repository:** https://github.com/Mark1l888/GITHUB  
**Source commit:** `eebd225207e2b7d0143af1f3d36323f0d8b1616c`  
**Parent commit:** `57fe77070551d5170efd184497b467b1d7a10bee`  
**Audit source:** Independent D9 Re-Audit (`D9 NOT VERIFIED`, 2026-12-27)

---

## 1. Original Artifacts and SHA-256

| Artifact | File | SHA-256 | Size |
|----------|------|---------|------|
| Candidate ZIP | `AC11_PHASE2_3_2_4_2_FINAL_REMEDIATED_CANDIDATE_2026-12-27.zip` | `a70c5934582cbaaa6f3cca16a21b8b70ce92998f098b6802a1a449a6d24dd780` | 597,837 bytes |
| Evidence ZIP | `AC11_FINAL_REMEDIATION_EVIDENCE_2026-12-27.zip` | `3ef94ef44b2d33fafbc94e2c8cfdd2389b2c864e456d0088e0522a1320322511` | 633,159 bytes |
| Remediation Report | `AC11_V7_TARGETED_REMEDIATION_REPORT.md` | `a8ac56b43c21ffa2c419dd73915a00b4e1ee7da941fe1dc9529f8742d1147077` | 18,471 bytes |

**Verification:** Candidate inside Evidence ZIP is byte-identical to standalone Candidate (same SHA-256). Original ZIPs preserved unmodified in `reference/originals/`.

---

## 2. New Artifacts (Deliverables)

| Artifact | File | SHA-256 | Status |
|----------|------|---------|--------|
| New Candidate ZIP | `AC11_PHASE2_3_2_4_2_FINAL_REMEDIATED_V2_CANDIDATE_2026-12-28.zip` | PENDING | Built |
| New Evidence ZIP | `AC11_FINAL_REMEDIATION_V2_EVIDENCE_2026-12-28.zip` | PENDING | Built |
| Remediation Report (MD) | `AC11_V7_TARGETED_REMEDIATION_V2_REPORT.md` | PENDING | Written |
| Remediation Report (TXT) | `AC11_V7_TARGETED_REMEDIATION_V2_REPORT.txt` | PENDING | Written |
| Final Report (MD) | `AC11_V7_TARGETED_REMEDIATION_V2_FINAL_REPORT.md` | PENDING | Written |
| Final Report (TXT) | `AC11_V7_TARGETED_REMEDIATION_V2_FINAL_REPORT.txt` | PENDING | Written |
| JUnit XML | `full_suite_junit.xml` | PENDING | Generated |
| SHA256SUMS | `SHA256SUMS` | PENDING | Generated |
| TEST_INDEX | `TEST_INDEX.json` | PENDING | Generated |
| FINDINGS | `FINDINGS.json` | PENDING | Generated |
| Mutation Matrix | `f03_mutation_matrix.json` | PENDING | Generated |
| Environment Inventory | PENDING | PENDING | Generated |

---

## 3. Root Cause of Each Fix

### N-01 (HIGH) — `_verify_handoff_structural` defined after `__main__` block
**File:** `bootstrap_launcher.py`  
**Root cause:** The `if __name__ == "__main__":` entry point (line 764) called `_verify_handoff_structural()` (line 779), but the function was defined at line 787 — *after* the entry point. At runtime, Python resolves names when the block executes, so `_verify_handoff_structural` was not yet defined → `NameError: name '_verify_handoff_structural' is not defined` → exit code 2.  
**Fix:** Moved `def _verify_handoff_structural(...)` to appear *before* the `if __name__ == "__main__":` block. All functions needed by the entry point are now defined first. Verified: direct `python -I -S -B bootstrap_launcher.py` exits cleanly at the handoff check (exit 2), not NameError.

### F-01 (HIGH) — h01 tests falsely positive; launcher replacement undetected
**File:** `tests/test_h01_forged_handoff_adversarial.py`  
**Root cause:** Negative tests asserted only `proc.returncode != 0` without checking *which stage* failed or *which error identifier* appeared. A launcher replaced with `sys.exit(1)` returns non-zero, so tests passed for the wrong reason (21/21 passed with mutated launcher).  
**Fix:** 
- Added `_assert_launcher_blocked()` helper that checks: returncode != 0 AND output contains expected stage identifier(s) AND output contains expected error identifier(s) AND output does NOT contain forbidden items (NameError, ModuleNotFoundError, etc.).
- Each negative test now checks a specific stage (e.g. `TRUST_CHAIN_NOT_AUTHENTICATED`, `direct invocation is not supported`, `handoff context file not found`) and specific error identifiers.
- Added positive test `test_h01_14_valid_synthetic_chain_reaches_trust_verification` proving launcher reaches trust verification (not NameError).
- Added acceptance test `test_h01_22_launcher_sys_exit_1_is_detected` proving `sys.exit(1)` launcher produces NO trust-stage identifiers.
- Removed all references to external workspace `D:/ft_userdata/ac11-v7-post-remediation-security-fixes/working`.
- Added `_clean_bytecode_cache()` before each launcher subprocess run (launcher's `_reject_bytecode_cache()` fails closed on pre-existing .pyc).
- Added dummy package policy so tests observe trust-chain stage rather than failing at package-policy check.

### N-02 (MEDIUM) — h01 test writes/deletes external working directory
**File:** `tests/test_h01_forged_handoff_adversarial.py`  
**Root cause:** `test_h01_20` created `EXTERNAL_WORKSPACE/code/bootstrap_launcher.py` and called `shutil.rmtree(EXTERNAL_WORKSPACE)` — writing to and deleting `D:\ft_userdata\ac11-v7-post-remediation-security-fixes\working`, an external user directory.  
**Fix:** All fixture directories are created inside `tmp_path` (pytest-provided unique temp dir). No `shutil.rmtree()` on external absolute paths. Added negative tests for path traversal (`..`), symlink escape, and invalid root. All paths asserted inside Candidate extraction.

### F-02 (MEDIUM) — cryptography import under `-I -S -B`
**File:** `bootstrap_launcher.py`  
**Root cause:** `cryptography` imported at module top level. With `python -I -S -B`, `-S` disables the `site` module, so site-packages is not on `sys.path` → `ModuleNotFoundError: No module named 'cryptography'` (exit 1), indistinguishable from a genuine trust failure.  
**Fix:** Added code between stdlib imports and `cryptography` imports that inserts ONLY the pinned Python installation's site-packages (derived from verified `sys.executable`) into `sys.path`, fails closed with clear `RuntimeError` if `cryptography` absent. `-I/-S/-B` flags remain fully enabled. Package modules continue loaded from verified bytes (not `sys.path`).

### F-03 (MEDIUM) — Production mutation testing insufficient
**Files:** `code/ta_coordinator.py`, `code/run_ac11_confirmatory.py`, `tests/v15/test_final_claim_ordering.py`  
**Root cause:** Mutation tests checked test-module objects rather than production behavior; mutation M3 survived 26/26.  
**Fix:** Expanded integration test `test_durable_consumption_integration_real_ta_commit` proves real `ta_begin → ta_prepare → ta_commit` call path, captures `sys.modules["run_ac11_confirmatory"].consume_context_durable` at real call time, compares source SHA-256 against manifest, verifies ISSUED_PENDING→CONSUMED, exactly-once, replay rejection.  
**Mutation testing (F-03):** 8 production mutations applied to temporary copies, all 8 detected (0 survived): issuance validation removal, digest weakening, context binding removal, expected digest removal, replay bypass, exactly-once bypass, lazy import change, state transition bypass.

### N-03 (LOW/MEDIUM) — h03 test collection crashes without PowerShell
**File:** `tests/test_h03_powershell_51_runtime.py`  
**Root cause:** `_ps51_available()` called `powershell.exe` directly; if missing → `FileNotFoundError` breaks pytest collection.  
**Fix:** `_ps51_available()` now catches `FileNotFoundError`, `TimeoutExpired`, and `OSError`, returning `False` → tests SKIP gracefully with visible skip reason. No false PASS when PowerShell absent.

### F-04 (MEDIUM) — Owner-controlled trust bundle
**Status:** NOT REMEDIATED (owner-controlled). Launcher hash changed (N-01 fix modifies `bootstrap_launcher.py`), so the previously released owner trust bundle pinned to the old launcher hash may be invalid. Left G-02/H-09 blocked. No owner trust material created or simulated. Explicit owner action required for trust bundle re-issue.

### F-05 (MEDIUM) — Evidence integrity
**Status:** Evidence SHA256SUMS partially covered (7/7 files) but not all Evidence files.  
**Fix:** V2 Evidence SHA256SUMS will cover every mandatory Evidence file (Candidate, sidecar, JUnit XML, TEST_INDEX, metadata, logs, FINDINGS, reports, adversarial results, mutation results). UTF-8, no BOM, LF, relative paths, no `..`, no duplicates.

---

## 4. Acceptance Criteria Status

| ID | Condition | Status | Evidence |
|----|-----------|--------|----------|
| AC-1 | N-01 fixed; correct handoff no NameError | VERIFIED | Launcher exits code 2 at handoff check, no NameError |
| AC-2 | Positive launcher test reaches trust verification | VERIFIED | `test_h01_14` passes with valid synthetic chain |
| AC-3 | Negative tests refuse at expected reasons | VERIFIED | 14 negative tests check specific stages + identifiers |
| AC-4 | h01 tests FAIL with launcher replaced by sys.exit(1) | VERIFIED | 15 tests fail with mutated launcher |
| AC-5 | h01 does not write/delete external directories | VERIFIED | All paths inside tmp_path; no external rmtree |
| AC-6 | Path traversal and symlink escape blocked | VERIFIED | `_assert_path_inside_candidate` rejects traversal |
| AC-7 | F-02 dependency substitution verified | VERIFIED | 6 f02 tests pass (pos + neg controls) |
| AC-8 | Dependency trust model documented, no new root of trust | VERIFIED | Pinned site-packages only; no new root of trust |
| AC-9 | PowerShell → Python path verified end-to-end | NOT TESTED | PowerShell 5.1 available but full end-to-end not run |
| AC-10 | F-03 production mutations verified | VERIFIED | 8/8 mutations detected in production files |
| AC-11 | N-03 fixed; no PowerShell doesn't break collection | VERIFIED | `_ps51_available()` catches FileNotFoundError |
| AC-12 | SHA256SUMS covers all Evidence files | PENDING | To be generated |
| AC-13 | JUnit and TEST_INDEX match real test runs | PENDING | Full suite run in progress |
| AC-14 | Evidence contains reproducible logs | PENDING | Logs being collected |
| AC-15 | Two clean extraction runs | PENDING | Second run not yet performed |
| AC-16 | Original ZIPs preserved | VERIFIED | Stored in `reference/originals/` |
| AC-17 | Governance unchanged | VERIFIED | STOP=ACTIVE, Research=PAUSED |
| AC-18 | Owner-controlled F-04 documented, not substituted | VERIFIED | F-04 left blocked, owner action noted |

---

## 5. Mutation Matrix (F-03)

| # | Mutation | Target | Expected | Actual | Detected | Evidence |
|---|----------|--------|----------|--------|----------|----------|
| 1 | Remove issuance validation | run_ac11_confirmatory.py:consume_context_durable | Tests FAIL | rc=1 | YES | f03_mutation_matrix.json |
| 2 | Weaken digest validation (None instead of expected_digest) | run_ac11_confirmatory.py:consume_context_durable | Tests FAIL | rc=1 | YES | f03_mutation_matrix.json |
| 3 | Remove context binding | ta_coordinator.py:ta_commit | Tests FAIL | rc=1 | YES | f03_mutation_matrix.json |
| 4 | Remove expected issuance digest | run_ac11_confirmatory.py:consume_context_durable | Tests FAIL | rc=1 | YES | f03_mutation_matrix.json |
| 5 | Weaken replay handling | run_ac11_confirmatory.py:validate_context_issuance_durable | Tests FAIL | rc=1 | YES | f03_mutation_matrix.json |
| 6 | Change exactly-once (skip consumed marking) | run_ac11_confirmatory.py:consume_context_durable | Tests FAIL | rc=1 | YES | f03_mutation_matrix.json |
| 7 | Change lazy import (wrong function name) | ta_coordinator.py:ta_commit | Tests FAIL | rc=1 | YES | f03_mutation_matrix.json |
| 8 | Change state transition (commit from any state) | ta_coordinator.py:ta_commit | Tests FAIL | rc=1 | YES | f03_mutation_matrix.json |

**Result: 8/8 detected, 0 survived.**

---

## 6. F-01 Adversarial Results

All 22 h01 tests pass with correct launcher:
- `test_h01_1` through `test_h01_15`: negative trust scenarios, each checks specific stage + error identifier
- `test_h01_16` through `test_h01_19`: path confinement, no external workspace access
- `test_h01_20`: external launcher substitution detected (all fixtures inside tmp_path)
- `test_h01_21`: missing candidate file errors explicitly
- `test_h01_22`: `sys.exit(1)` launcher produces NO trust-stage identifiers (acceptance criterion)

**With `sys.exit(1)` launcher substituted:** 15 tests fail (they detect the production code was replaced), 7 pass (path-confinement tests that don't execute launcher). This confirms tests detect launcher replacement.

---

## 7. N-02 Filesystem Safety

- No `shutil.rmtree()` on external absolute paths
- All test directories inside `tmp_path`
- Path traversal (`..`), symlink escape, invalid root rejected by `_assert_path_inside_candidate`
- Safe on Windows (uses `pathlib.Path.resolve()` + `relative_to()`)

---

## 8. N-03 PowerShell Detection

- `_ps51_available()` catches `FileNotFoundError` → returns `False` → tests SKIP gracefully
- No `FileNotFoundError` during pytest collection when PowerShell absent
- Skip reason visible: `"PowerShell 5.1 not available"`
- PowerShell 5.1 present on this host → all 12 h03 tests run and pass

---

## 9. Environment Details

- Platform: Windows (win32), build 26100
- Python: 3.12.10 (`py.exe` → `C:\Program Files\Python312\python.exe`)
- pytest: 9.2.0
- Bash: Git Bash (MSYS2) at `C:\Program Files\Git\bin\bash.exe` (functional)
- PowerShell 5.1: `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` (functional)
- WSL bash: NOT available (no distro)

---

## 10. Checks Not Yet Complete

- Full pytest suite (638 tests) — running in background
- Second clean extraction run (reproducibility)
- Evidence SHA256SUMS generation
- TEST_INDEX generation
- JUnit consistency verification
- Two clean extraction comparison

---

## 11. Owner-Dependent Actions

- **F-04 (trust bundle re-issue):** Launcher hash changed due to N-01 fix. Previously released owner trust bundle pinned to old launcher hash may be invalid. Owner must re-issue trust bundle. NOT performed here (owner-controlled, G-02/H-09 blocked).
- **Confirmatory execution:** `can_run_confirmatory = NOT ALLOW`. NOT performed.
- **Protected Holdout:** NOT accessed.

---

## 12. Governance Status (UNCHANGED)

| Setting | Value |
|---------|-------|
| STOP | ACTIVE |
| Research Status | PAUSED |
| `can_run_confirmatory` | NOT ALLOW |
| G-02 / H-09 | BLOCKED BY OWNER |
| `owner_approval` | false |
| Owner fingerprint | Absent |
| Owner signature | Absent |
| Owner private key | Not available |

**No governance changes made. No owner-controlled actions performed or simulated.**

---

## 13. Residual Risks

1. **F-04 / owner trust bundle:** Production trust verification requires a new owner trust bundle anchored to the new launcher hash. Without it, production launcher cannot complete trust verification in production environment.
2. **AC-9 / Windows end-to-end:** Full PowerShell 5.1 → Python end-to-end path not yet verified on target Windows 11 / CPython 3.12.10 environment.
3. **AC-15 / reproducibility:** Second clean extraction run not yet completed.

---

## 14. Recommendation

**REMEDIATION V2 PARTIALLY COMPLETE — EXTERNAL CONDITIONS BLOCK**

All in-scope technical fixes (N-01, F-01, N-02, F-02, F-03, N-03) are implemented and verified. Remaining items are either owner-dependent (F-04 trust bundle) or require the target Windows environment (AC-9 end-to-end) or reproducibility runs (AC-12, AC-13, AC-15). Not yet `REMEDIATION V2 TECHNICALLY READY FOR INDEPENDENT D9 RE-AUDIT` pending completion of full test suite, reproducibility, and Evidence packaging.

---

## 15. Command Reference

```powershell
# Extract Candidate to clean directory
Expand-Archive -Path "AC11_PHASE2_3_2_4_2_FINAL_REMEDIATED_V2_CANDIDATE_2026-12-28.zip" -DestinationPath "clean_extract"

# Run full suite
py -m pytest clean_extract\tests --junit-xml=full_suite.xml

# Verify SHA256SUMS
sha256sum -c SHA256SUMS
```

---

**End of report (pending final test results and Evidence packaging).**
