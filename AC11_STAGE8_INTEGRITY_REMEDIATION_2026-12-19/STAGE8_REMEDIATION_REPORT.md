# HYBRID 3.0 — AC-11 Stage 8: Task Manifest Integrity and Test Validity Remediation
## Final Report

**Status:** Remediation complete (bounded integrity fix). NOT canonical, NOT approved, NOT authorized
for confirmatory execution. AC-11 is NOT launch-ready.

---

## 1. Initial Git state and exact base commit

* `D:\ft_userdata` is not a git repository.
* The published package mirror `D:\ft_userdata\gh_mark1l888_github` is a git remote of
  `https://github.com/Mark1l888/GITHUB.git`.
* Base commit: `a87395820c706857856067ede5153c9c8259d488`
  ("Publish AC-11 Final Review Remediation Package 2026-12-19"); working tree clean.
* Directory `AC11_FINAL_REVIEW_REMEDIATION_2026-12-19/` (the local candidate) was compared
  byte-for-byte against the GitHub mirror: all 19 files identical. The published package itself
  is verified; the candidate remains NOT CANONICAL / NOT APPROVED / NOT AUTHORIZED.

---

## 2. Exact files changed

All changes are inside `AC11_FINAL_REVIEW_REMEDIATION_2026-12-19/` and were also synced to the
test target `AC11_CANDIDATE_STAGING/` (byte-identical copies).

Source:
1. `corrected_candidate/ac11_common.py` — added `canonical_task_manifest_semantic_hash()` + `__all__` export.
2. `corrected_candidate/ac11_runner_common.py` — `verify_release_lock()` now independently verifies the task-manifest file and semantic identities (new params `task_manifest_path`, `task_manifest_file_sha256`, `task_manifest_semantic_hash`).
3. `corrected_candidate/run_ac11_confirmatory_serial_candidate.py` — `main()` and `run_confirmation()` resume recompute the file + semantic identities from the actual manifest and forward them to `verify_release_lock()`/`authorize_execution()`, before any RNG/computation.

Manifests / package metadata:
4. `manifests/candidate_source_manifest.json` — refreshed `source_hashes` for the three edited modules and recomputed `_manifest_hash`.
5. `manifests/AC11_SOURCE_MANIFEST_SHA256.json` — refreshed module hashes and `_manifest_hash`.
6. `manifests/AC11_RELEASE_LOCK.json` — versioned correction to `lock_schema: AC11_RELEASE_LOCK_v2`; added `task_manifest_file_sha256` and `task_manifest_semantic_hash`; refreshed `source_manifest.sha256` / `source_manifest.file_sha256`. Legacy `task_manifest_hash` retained but not used for verification.
7. `SHA256SUMS.txt` — refreshed checksums for all 18 package files.
8. `README.md` — targeted hash-value updates only (narrative and conclusions unchanged).

Tests:
9. `tests/test_ac11_remediation.py` — rewritten: 13 production-path tests (replaces the 4 weak tests and adds the required mutation/fail-closed coverage).

Untouched (by design): `candidate_task_manifest.json` (unapproved 188/23 proposal), the frozen
preregistration, both Owner Decisions Logs, all STOP/governance state files.

---

## 3. Root cause of each corrected defect

### Defect A — Task Manifest hash integrity
`runner main()` read the manifest's **embedded** `task_manifest_hash` (a self-declared value) and
passed it to `verify_release_lock()`, which merely compared it with the lock's copy of the same
declared value. Neither side independently recomputed anything from the actual file bytes or the
actual task records. Consequence: a tampered manifest whose embedded hash field was left unchanged
passed verification (trust-the-declared-value, effectively circular). No independent file-hash or
semantic-task-set binding existed.

### Defect B — Replace weak tests with production-path tests
`test_series_a_b_same_task_set_identity()` assigned `series_a_hash = series_b_hash = tm_hash` and
compared a value to itself; `test_applicable_compute_set_empty_when_manifest_unapproved()` and
`test_manifest_hash_stable_and_nonempty()` only compared stored strings / read the embedded field;
`test_task_manifest_hash_bound_in_release_lock()` compared two copies of the same declared value.
None exercised `verify_release_lock()`, `canonical_task_manifest_semantic_hash()`, or
`validate_checkpoint_provenance()`.

### Defect C — Test reproducibility
Tests hardcoded the absolute path `D:\ft_userdata\AC11_CANDIDATE_STAGING`, so they could silently
import an unrelated local candidate while claiming to test the published package.

---

## 4. Description of the chosen manifest hashing model

Two **independent** identities are bound in the release lock (v2), both recomputed from the actual
manifest at verification time:

1. **Structural / file identity** — `task_manifest_file_sha256` = SHA-256 of the raw manifest file
   bytes (`ac11_common.file_sha256`). Catches ANY byte modification, including a stale embedded
   hash left unchanged, whitespace-only edits, and field-only edits.
2. **Semantic task-set identity** — `task_manifest_semantic_hash` =
   `ac11_common.canonical_task_manifest_semantic_hash(records)`. Each record is normalized to
   `(dgp_id, kind, beta1_true, method_name)` with the disposition taken from
   `task_disposition()` (the authoritative source), not from any claim embedded in the manifest.
   Records are canonically serialized (sorted) via `canonical_task_manifest_hash`, so the result is
   invariant to record order and whitespace, but sensitive to missing / duplicate / altered task
   identities (incomplete or unexpected identity sets).

Three concepts are kept distinct (per requirement B):
* **Structural identity of the proposed manifest** — the file hash above (computable now).
* **Owner-approved execution manifest** — does not exist (DQ-1 OPEN); not established here.
* **Approved APPLICABLE execution set** — does not exist (DQ-1 OPEN); not established here.

`canonical_task_manifest_hash()` remains the strict hash for already-validated/approved manifests
(it rejects the unapproved proposal because its APPLICABLE/BLOCKER_REPORTING dispositions are not
authorized); the new semantic hash normalizes to authoritative dispositions so the current
proposal's task-set identity can still be bound without forging approval.

---

## 5. Before/after hash bindings

Release lock (`AC11_RELEASE_LOCK.json`):

| Field | Before | After |
|---|---|---|
| `lock_schema` | `AC11_RELEASE_LOCK_v1` | `AC11_RELEASE_LOCK_v2` |
| `task_manifest_hash` (legacy, not used for verification) | `65137700…2a6a` | unchanged `65137700…2a6a` |
| `task_manifest_file_sha256` | (absent) | `5fec19ab…564f` |
| `task_manifest_semantic_hash` | (absent) | `941143d6…2b62` |
| `source_manifest.sha256` (content hash) | `6faf6600…0b294c` | `a3890031…fcfa27` |
| `source_manifest.file_sha256` (raw bytes) | `c709cddd…901a2d` | `925fd724…11c8` |

Independent recomputation confirms every binding above (file hash, content hash, and semantic hash
all match the actual files/records).

Source manifest (`candidate_source_manifest.json`): `_manifest_hash` `6faf6600…` → `a3890031…`;
module hashes for `ac11_common.py`, `ac11_runner_common.py`, `run_ac11_confirmatory_serial_candidate.py`
refreshed (other modules unchanged).

---

## 6. Complete test list and results

Command: `py -m pytest "D:\ft_userdata\AC11_FINAL_REVIEW_REMEDIATION_2026-12-19\tests\test_ac11_remediation.py" -q`
Environment: Windows PowerShell, Python 3.12.10 (`C:\Program Files\Python312\python.exe`),
pytest 9.2.0. Tests resolve all paths relative to the test file (published package), never an
absolute staging path. `main()` is never invoked; no RNG/Monte Carlo/confirmatory computation.

| # | Test | Result |
|---|---|---|
| 1 | `test_tested_source_identity_is_explicit` | PASS |
| 2 | `test_correct_manifest_passes_structural_integrity` | PASS |
| 3 | `test_changed_task_record_preserving_embedded_hash_is_rejected` | PASS |
| 4 | `test_changed_embedded_hash_preserving_records_is_rejected` | PASS |
| 5 | `test_removing_a_task_is_rejected` | PASS |
| 6 | `test_adding_duplicate_task_is_rejected` | PASS |
| 7 | `test_changing_a_disposition_is_rejected_without_authorized_decision` | PASS |
| 8 | `test_reordering_records_preserves_semantic_identity` | PASS |
| 9 | `test_whitespace_only_change_affects_raw_not_semantic_identity` | PASS |
| 10 | `test_stale_release_lock_is_rejected` | PASS |
| 11 | `test_series_a_b_same_task_set_identity_through_production_builder` | PASS |
| 12 | `test_checkpoint_resume_rejects_task_set_hash_mismatch` | PASS |
| 13 | `test_runner_fails_closed_before_rng_under_stop_dq1_governance_paused` | PASS |

**13 passed.** These cover all 12 required Defect B cases plus explicit source identity (Defect C).

---

## 8. Evidence that mutation tests reject altered manifests

All six mutation tests (items 3–8 above) exercise the production `verify_release_lock()` and
`canonical_task_manifest_semantic_hash()`:

* Task record changed, embedded hash preserved → rejected (raw file hash changes; embedded hash is not the basis).
* Embedded hash changed, records preserved → rejected (raw file hash changes).
* Task removed → rejected (file + semantic hash change).
* Duplicate task added → rejected (semantic hash un-computable; production function rejects).
* Disposition changed (no authorized decision) → rejected (raw file hash changes).
* Reordering → semantic identity unchanged (canonical sort) but raw file identity changes → rejected against stale lock.
* Whitespace-only → raw file identity changes, semantic identity unchanged → rejected against stale lock.

A stale Release Lock (corrupted `task_manifest_file_sha256`) is also rejected (item 10).

---

## 9. Evidence that no RNG, Monte Carlo or confirmatory computation occurred

* `main()` is never called in any test.
* Test 13 monkeypatches `ac11_common.comp_seed` to record (and refuse) invocations; the recorded
  call list is empty after the full pre-computation verification chain (release lock + STOP +
  DQ-1 validation), proving no RNG is reached before gating.
* No protected/consumed/reserved seeds (`2026112703`, `555774268`, `2026112704`) are used; only
  test-local deterministic values.
* No Monte Carlo, Series A/B, or confirmatory workload is executed.

---

## 10. Confirmation that STOP and governance state were not changed

* `user_data/autonomous_stop.txt` unmodified (SHA-256 `61178bce…d796`).
* Governance state files, Research Status, `can_run_confirmatory`, Experiment Gate, and critic
  status untouched.
* Status markers verified at runtime: `CANONICAL=False`, `MANIFEST_APPROVED=False`,
  `RELEASE_LOCK_APPROVED=False`, `RELEASE_LOCK_STATUS=DRAFT_NOT_APPROVED`,
  `CONFIRMATORY_EXECUTION_ENABLED=False`, `CANDIDATE_STATUS=DEVELOPMENT_CANDIDATE`.
* DQ-1–DQ-5 all remain OPEN.

---

## 11. Remaining owner and critic blockers

* DQ-1 (approved task manifest and exact hash): OPEN — no owner-approved manifest exists; the
  current 188/23 proposal is explicitly NOT approved and the runner refuses execution.
* DQ-2 (multiplicity denominator), DQ-3 (report-only / METHOD_INAPPLICABLE treatment),
  DQ-4 (148 vs 153), DQ-5 (M-04 supporting-record provenance): OPEN.
* Independent critic signoff (D9): PENDING.
* Research Status: PAUSED (not lifted); `can_run_confirmatory`: NOT ALLOW; STOP file: STOP.
* Canonical runner identity / canonical RC2 manifest / authoritative release lock: OPEN (OD-1/OD-2/OD-3).

This stage is integrity and verification only; it does not resolve any of the above.

---

## 12. Full SHA-256 values for all changed source and manifest files

(From `SHA256SUMS.txt`, verified self-consistent against all package files.)

`corrected_candidate/ac11_common.py`: 4ceffe3e18571973e3f595bf0208a6fcc66723c85a130ce68613207692ba1987
`corrected_candidate/ac11_runner_common.py`: faf420d12d2b8f691378ed9e310e422b276be107f8cd029de593aa1895ddc530
`corrected_candidate/run_ac11_confirmatory_serial_candidate.py`: fbd6dbeb01953d83a3f81f81fa47a91e733fd38b6ef1e0bc67980f83d4969905
`manifests/candidate_source_manifest.json`: 925fd7243eb5eb77ce213045e5417cd989500cfe2389789cf3f4c5dcbf1911c8
`manifests/AC11_SOURCE_MANIFEST_SHA256.json`: 5618bdd8f45d9ff72d9cf7d0a40a94cc098bf369913211e4872d47ed88d6217b
`manifests/AC11_RELEASE_LOCK.json`: 4262ddf9be2998e74085f0f78818925669dfe45e93a1e5ff47e6331798b9649b
`manifests/candidate_task_manifest.json` (unchanged): 5fec19abecf75260d24bf9e1b9629d8de07ec4cc258bfadf3f3df6b7ef60564f
`manifests/AC11_PREREGISTRATION_V1_4_0_AC11.md` (unchanged): f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e
`tests/test_ac11_remediation.py`: 8b373eb12abfa173de8790e5623759fce96cf33f950b3884379359fbf01ad7db
`README.md`: fcc695197e9bfbefcb9a1de7fca03ce10b1ee4f29a27619b933a57b58fedd966
`SHA256SUMS.txt`: refreshed (self-verified)

---

## 13. Unresolved limitations, explicitly stated

* This is an integrity/verification remediation only; it does not authorize AC-11 execution, does
  not designate a canonical runner/manifest/release lock, and does not close DQ-1–DQ-5.
* The current candidate remains blocked by DQ-1 (open), STOP (active), Research Status PAUSED,
  and missing critic signoff. No confirmatory computation is possible under current governance.
* The release-lock correction binds the manifest's file and semantic identity, but the lock
  file's own integrity still relies on its sidecar / provenance chain (pre-existing design;
  out of scope for this bounded stage).
* `canonical_task_manifest_hash()` (strict) still rejects the unapproved proposal; the semantic
  hash binds task-set identity via authoritative dispositions but does not constitute owner
  approval. A future approved manifest would require a new owner decision (DQ-1) and a new
  lock binding — that approval is not fabricated here.
* Tests target the published package (paths resolved relative to the test file); they do not
  cover the separate `ac11_release_lock.py` Group-14 test infrastructure at the repo root,
  which is out of scope.

---

**Conclusion:** Defects A, B, and C are remediated with deterministic regression coverage; all
13 tests pass; all hash bindings verified consistent; STOP/DQ/governance blocks remain fully
effective. AC-11 remains NOT launch-ready.
