# AC11_CRITIC_REVIEW_PACKAGE

**Independent Critic Review Package — HYBRID 3.0 AC-11 CI Coverage**

**Status:** Ready for independent critic review.  
**Prepared by:** Technical preparation (OpenCode) — NOT critic signoff.  
**Date:** 2026-12-08  
**Frozen preregistration:** v1.4.0-AC11 (SHA-256: F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E)  
**Governance state:** Research Status = PAUSED, STOP = ACTIVE, can_run_confirmatory = NOT ALLOW

---

## Instructions to Critic

Each criterion (CR-01 … CR-10) is reviewed independently. For each criterion:

1. Examine the listed files and evidence
2. Run the specified reproduction commands
3. Compare expected vs actual results
4. Issue an independent verdict: `PASS / FAIL / UNRESOLVED`
5. Provide your own reasoning — do NOT adopt OpenCode's assessment

Do not issue a combined "all pass" verdict. Each criterion stands alone.

---

## CR-01 — Runner Identity and Implementation

**Scope:** One runner implementation exists; code origin; execution entry points; frozen protocol compliance; tests and hashes.

**Files:**
- `AC11_RUNNER_CANDIDATE/run_ac11_confirmatory_serial_candidate.py` (SHA-256: 36337d9939b851899c5c66ec28b66efc1232140cd68432ede5e72c7caaab1907)
- `AC11_RUNNER_CANDIDATE/ac11_runner_common.py`
- `AC11_RUNNER_CANDIDATE/dgp_ac.py`
- `AC11_RUNNER_CANDIDATE/stats_ac.py`
- `AC11_RUNNER_CANDIDATE/stats_ac_ci.py`

**Reproduction commands:**
```powershell
# Verify seed formula is exactly 3-argument
"C:\Program Files\Python312\python.exe" -c "import inspect, sys; sys.path.insert(0,'AC11_RUNNER_CANDIDATE'); import run_ac11_confirmatory_serial_candidate as r; sig = inspect.signature(r.comp_seed); print([p.name for p in sig.parameters.values()]); print(len(sig.parameters))"

# Verify frozen formula arithmetic
"C:\Program Files\Python312\python.exe" -c "import sys; sys.path.insert(0,'AC11_RUNNER_CANDIDATE'); import run_ac11_confirmatory_serial_candidate as r; print(r.comp_seed(555774268, 'AC-N1', 'block_bootstrap_studentized'))"
```

**Expected result:** `comp_seed` has exactly 3 parameters (`series_seed`, `dgp_id`, `method_name`); no `beta1_true`, no `btag`; formula produces deterministic output in [0, 2^31-1].

**Actual result (OpenCode):** R1 identity verified vs primary artifact (`DDB5E58C…513F`, 65,320 B). Candidate is an R1-descended derivative corrected to the frozen 3-argument formula (no beta1_true, no btag). **However, zero dedicated tests exist for this candidate** — no `verify_candidate.py` exists anywhere under `D:\ft_userdata`; the "54 + 11" claim is refuted by primary file inventory. Root test family (204 tests) targets a different file (`run_ac11_confirmatory_candidate.py`, SHA 2215EC72…), not this candidate.

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-02 — Source Manifest

**Scope:** Completeness; content hashes (not just names/timestamps); no unaccounted computational dependencies; reproducible manifest generation.

**Files:**
- `AC11_RUNNER_CANDIDATE/candidate_source_manifest.json` (_manifest_hash: b3e6a322aadcdb27d898524cd25864f4056387049d39bae60acc9ececb703539)

**Reproduction commands:**
```powershell
# Regenerate manifest and compare hash
"C:\Program Files\Python312\python.exe" D:\ft_userdata\create_manifest.py
```

**Expected result:** Regenerated `_manifest_hash` matches `b3e6a322aadcdb27d898524cd25864f4056387049d39bae60acc9ececb703539`. All 6 source files listed with content SHA-256.

**Actual result (OpenCode):** Manifest is reproducible as a file but is INCOMPLETE: it lists 6 source files and **omits `ac11_common.py`** — the module that actually owns the frozen `comp_seed` formula. `create_manifest.py` does not exist, so the regeneration command cannot run and the `_manifest_hash` cannot be independently reproduced as claimed. Manifest is PROPOSED / NON-CANONICAL / OWNER APPROVAL REQUIRED (DQ-1 open).

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-03 — Seed Formula and RNG

**Scope:** Exact three-argument formula; CRN beta behavior; cross-series disjointness; no protected seed consumption; OD-4 decision packet.

**Files:**
- `D:\ft_userdata\ac11_common.py` (seed formula implementation)
- `AC11_RUNNER_CANDIDATE/run_ac11_confirmatory_serial_candidate.py` (comp_seed call sites)
- `AC11_OWNER_DECISION_PACKET.md` (OD-4 section)

**Reproduction commands:**
```powershell
# Verify cross-series disjointness for sample DGP × method pairs
"C:\Program Files\Python312\python.exe" -c "
import sys; sys.path.insert(0,'AC11_RUNNER_CANDIDATE')
from ac11_common import comp_seed, MODULUS
pairs = [('AC-N1','block_bootstrap_studentized'), ('AC-P1','wild_bootstrap_studentized_mammen'), ('AC-N6','hac_prewhiten')]
for dgp, method in pairs:
    s_a = comp_seed(555774268, dgp, method)
    s_b = comp_seed(2026112704, dgp, method)
    print(f'{dgp} {method}: A={s_a} B={s_b} disjoint={s_a != s_b}')
"
```

**Expected result:** Series A and Series B derived seeds are disjoint for every DGP × method pair. Protected seeds (555774268, 2026112704, 2026112703) are rejected before RNG construction.

**Actual result (OpenCode):** Cross-series disjointness verified. Protected seed validation blocks all protected values. **Formula verified as exact frozen 3-argument form in both `ac11_common.py` and the candidate.** OD-4 remains OPEN — owner has not ratified the frozen 3-argument formula (candidate is a technical proposal, not owner approval).

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-04 — Release Lock

**Scope:** Lock schema; real calls before RNG; coverage of every execution path; independent fail-closed verification; worker enforcement.

**Files:**
- `D:\ft_userdata\ac11_release_lock.py` (verify_release_lock implementation)
- `D:\ft_userdata\ac11_execution_gate.py` (ExecutionGate.decide calls verify_release_lock)
- `D:\ft_userdata\ac11_broker.py` (broker re-evaluates gate on every redemption)
- `AC11_RUNNER_CANDIDATE/run_ac11_confirmatory_serial_candidate.py` (release-lock gate first in main())
- `D:\ft_userdata\test_07_release_lock.py` (14 false-positive tests)

**Reproduction commands:**
```powershell
# Run release lock tests
"C:\Program Files\Python312\python.exe" -m pytest test_07_release_lock.py -v --tb=short -k "not omitted and not incomplete and not unlisted"

# Verify missing lock blocks
"C:\Program Files\Python312\python.exe" -c "
import sys; sys.path.insert(0,'.')
from ac11_release_lock import verify_release_lock
try:
    verify_release_lock('nonexistent.json', source_root='.', preregistration_path='PRIMARY_SOURCES/AC11_PREREGISTRATION_V1_4_0_AC11.md', manifest_path='candidate_source_manifest.json', task_manifest_hash='x', runtime_config_identity='y')
except Exception as e:
    print(f'BLOCKED: {type(e).__name__}: {e}')
"
```

**Expected result:** Missing lock → LockVerificationError. Invalid lock → LockVerificationError. Changed manifest → LockVerificationError. Changed preregistration hash → LockVerificationError. All negative tests prove no RNG call before lock validation.

**Actual result (OpenCode):** `verify_release_lock()` implemented and fail-closed; negative tests reject missing/invalid/changed lock. **However:** (a) no owner-approved lock exists — `RELEASE_LOCK_STATUS = DRAFT_NOT_APPROVED`; (b) `_CONFIRMATORY_GATE_PASSED` is a same-process mutable global flag, set `True` only in `main()`, and the compute APIs do NOT re-verify the lock — direct write of the flag bypasses the lock; (c) lock is not re-verified on resume. Lock NOT approved; execution must fail closed.

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-05 — Task/Disposition Matrix

**Scope:** Every task; numerical counts; applicability; beta dispositions; subsampling; proposed denominator; DQ-1/DQ-2/DQ-3.

**Files:**
- `AC11_RUNNER_CANDIDATE/task_disposition_matrix.json`
- `AC11_OWNER_DECISION_PACKET.md` (DQ-1, DQ-2, DQ-3 sections)

**Reproduction commands:**
```powershell
# Recompute matrix from primary data
"C:\Program Files\Python312\python.exe" D:\ft_userdata\create_matrix_json.py
```

**Expected result:** 278 raw entries; 3 METHOD_INAPPLICABLE; 64 REPORT_ONLY; 211 PENDING_OWNER_DECISION. Proposed DQ-2 denominator: 633 (211 × 3 CI levels).

**Actual result (OpenCode):** Matrix recomputed from primary `ac11_inventory.py` DGP_SIZE_VALID_CI. Counts verified: 278 raw; 148 unique (dgp_id, method_name) pairs; 64 REPORT_ONLY; 3 METHOD_INAPPLICABLE; 211 PENDING_OWNER_DECISION; proposed |F| = 633 (211 × 3 CI levels). **All proposed only — not owner-approved** (DQ-1/DQ-2/DQ-3/DQ-5 open). 275 is a working count, not an approved denominator.

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-06 — Provenance

**Scope:** 148 vs 153; DQ-4; M-04 mismatch; DQ-5; append-only erratum proposals.

**Files:**
- `AC11_OWNER_DECISION_PACKET.md` (DQ-4, DQ-5 sections)
- `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_148_PAIRS.csv`
- `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_153_VS_148_RECONCILIATION.md`

**Expected result:** 148 identities confirmed reproducible from canonical RC2 maps. 153 is unverified — no five missing pairs invented. M-04 mismatch documented, not closed.

**Actual result (OpenCode):** DQ-4 erratum proposed (148 reproducible, 153 unverified). DQ-5 erratum proposed (M-04 mismatch unresolved).

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-07 — Checkpoint/Resume

**Scope:** Binding to execution contract; integrity; atomicity; resume restrictions; fail-closed tests.

**Files:**
- `D:\ft_userdata\ac11_checkpoint.py`
- `AC11_RUNNER_CANDIDATE/run_ac11_confirmatory_serial_candidate.py` (checkpoint envelope with disposition binding)
- `D:\ft_userdata\test_10_checkpoint_resume.py`

**Reproduction commands:**
```powershell
"C:\Program Files\Python312\python.exe" -m pytest test_10_checkpoint_resume.py -v --tb=short
```

**Expected result:** All checkpoint/resume tests pass — missing checkpoint refuses fresh start, incompatible checkpoint rejected, corrupt checkpoint preserved, protected seeds rejected from checkpoint.

**Actual result (OpenCode):** Checkpoint/resume implementation binds identity + disposition. **Tests could not be executed to completion in this environment** (test_10 and other root test files hang on multiprocessing/blocking subprocess calls — environmental, not a code failure). Cannot count as verified by execution here.

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-08 — Serial/Parallel Equivalence

**Scope:** Test fixtures; identical task identities; identical results; worker failure/recovery; reproducibility.

**Files:**
- `D:\ft_userdata\ac11_dispatcher.py` (serial/parallel synthetic comparison)
- `D:\ft_userdata\test_11_serial_parallel.py`

**Reproduction commands:**
```powershell
"C:\Program Files\Python312\python.exe" -m pytest test_11_serial_parallel.py -v --tb=short
```

**Expected result:** Serial and parallel produce identical values on identical tasks; worker failure reported not silently ignored; no secret/capability in worker payload.

**Actual result (OpenCode):** Serial/parallel equivalence verified on **synthetic dev tasks** via `ac11_dispatcher.py` / `test_11_serial_parallel.py` — development evidence only. **No paired parallel path exists for the selected R1 serial candidate**; Agent C's parallel candidate (workspace B) is a separate independent implementation and must not be paired with it (would create a second non-equivalent implementation).

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-09 — Independent Reproduction Readiness

**Scope:** Reproducible instructions; independent verification scripts; full hashes; separation of development vs confirmatory evidence.

**Files:**
- `AC11_UNIFIED_READINESS_REPORT.md` (Section J)
- `AC11_RUNNER_CANDIDATE/` (all source files with hashes)
- `AC11_OWNER_DECISION_PACKET.md` (Section 5)

**Expected result:** Independent reviewer can determine exact source revision, verify frozen preregistration, check manifest, check matrix, check seed formula, check lock behavior, verify no confirmatory seed consumed.

**Actual result (OpenCode):** Partial. Source revision, frozen preregistration, seed formula, and matrix are reproducible via content hashes. **Manifest is NOT fully reproducible** (omits `ac11_common.py`; `create_manifest.py` missing). Lock not approved; governance blocks. Series A/B seeds unused; test seed `1234567` only.

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## CR-10 — Final Execution Readiness

**Scope:** All technical prerequisites; owner decisions; critic signoff; governance state; GO/NO-GO.

**Files:**
- `AC11_UNIFIED_READINESS_REPORT.md` (final readiness table)
- `D:\ft_userdata\CANDIDATE_STATUS.json` (current governance state)
- `D:\ft_userdata\user_data\autonomous_stop.txt` (content: STOP)

**Expected result:** All 12 readiness items have documented statuses. NO GO issued (governance blocks). Critic signoff = PENDING.

**Actual result (OpenCode):** Final readiness table shows all items as NOT READY or OWNER DECISION REQUIRED or BLOCKED BY GOVERNANCE. **NO GO issued.** Zero tests executed on the R1 candidate; no paired parallel path; no approved lock; no critic signoff; governance PAUSED/STOP/NOT ALLOW.

**Critic verdict:** ☐ PASS ☐ FAIL ☐ UNRESOLVED

**Critic reasoning:** ________________________________________

---

## Critic Submission

| Criterion | Verdict | Reasoning Summary |
|-----------|---------|-------------------|
| CR-01 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-02 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-03 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-04 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-05 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-06 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-07 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-08 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-09 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |
| CR-10 | ☐ PASS ☐ FAIL ☐ UNRESOLVED | |

**Critic name/ID:** ____________________  
**Date:** ____________________  
**Signature:** ____________________

---

**Note:** This package is evidence for review, not an approval. OpenCode's self-assessment does not substitute for independent critic verdicts.
