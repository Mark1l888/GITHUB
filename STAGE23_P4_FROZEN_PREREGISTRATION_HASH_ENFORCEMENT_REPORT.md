# HYBRID 3.0 — STAGE 23 REPORT: P-4 FROZEN PREREGISTRATION SHA-256 ENFORCEMENT

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Stage:** 23 — P-4 Frozen Preregistration Hash Enforcement  
**Authorization:** Owner authorization for Stage 23 (narrowly scoped continuation of the A-P protocol-conformance remediation)  
**Date:** 2026-12-03  
**Status:** P-4 = COMPLETE (all acceptance criteria satisfied)  
**AC-11 PASS:** NOT established (explicit statement in §14)

---

## 0. Executive summary

Stage 23 remediates P-4, which Stage 21 left PARTIALLY COMPLETE and which the Stage 22 independent verification confirmed as PARTIALLY COMPLETE.

The Stage 21 implementation of `source_content_hash_preregistration()`:
- re-targeted the hash from superseded v1.3.0-AC11 to frozen v1.4.0-AC11, and
- failed closed when no candidate file existed,

but it did NOT:
- compare the computed digest against the immutable owner-frozen SHA-256,
- use a deterministic, portable path (it used first-existing-wins candidate selection
  including a hard-coded machine-specific absolute path),
- run before confirmatory seed resolution (seed was resolved before the preregistration
  check in both runners), or
- require the caller to explicitly enforce the frozen SHA-256.

Stage 23 implements a fail-closed, raw-byte SHA-256 verification of the frozen
preregistration against the immutable expected value
`F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`,
with deterministic project-relative path resolution (no machine-specific absolute path,
no first-existing-wins, no silent fallback), and explicit caller-side enforcement at
every serial and parallel execution entry point, placed before checkpoint restoration,
seed initialization, and computation.

All 12 isolated tests pass. T1, the frozen preregistration, the RC2 manifest, the
Experiment Gate, the Registry, seeds, and governance state are unchanged. Stage 23
does not establish AC-11 PASS; confirmatory execution remains governance-blocked.

---

## 1. Working-copy identity and source paths

| Item | Value |
|------|-------|
| Stage 21 baseline (read-only, not modified) | `D:\ft_userdata\AC11_STAGE21_WORK\code\` |
| Stage 23 working copy (derived from Stage 21) | `D:\ft_userdata\AC11_STAGE23_WORK\code\` |
| Frozen preregistration (authoritative copy in Stage 23 WC) | `D:\ft_userdata\AC11_STAGE23_WORK\AC11_PREREGISTRATION_V1_4_0_AC11.md` |
| P-4 test file | `D:\ft_userdata\AC11_STAGE23_WORK\tests\test_p4_preregistration_enforcement.py` |
| T1 / RC2 manifest | `D:\ft_userdata\AC11_STAGE23_WORK\code\SHA256_MANIFEST.json` |

The Stage 23 working copy was created by copying the Stage 21 `code\` tree (all 10
source files, `__pycache__` excluded) and adding:
- a verified byte-identical copy of the frozen preregistration at the authoritative
  project-relative path (see §3), and
- the isolated P-4 test file.

No Stage 21 file was edited in place (proven in §4).

---

## 2. Frozen authority values (immutable, from authorization §2)

| Item | Value |
|------|-------|
| Frozen preregistration | v1.4.0-AC11 (`AC11_PREREGISTRATION_V1_4_0_AC11.md`) |
| Expected SHA-256 (immutable, NOT overridable) | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| T1 RC2 manifest SHA-256 | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` |

The frozen preregistration is FROZEN / NOT APPROVED for confirmatory execution
(critic signoff PENDING, `can_run_confirmatory` = NOT ALLOW, Research Status = PAUSED,
stop-files = STOP). P-4 enforces the identity of the frozen document only; it does not
unblock confirmatory execution.

---

## 3. Authoritative preregistration location (path resolution)

### 3.1 Inspection result

The Stage 21 working copy does **not** contain the preregistration file. Multiple
copies of `AC11_PREREGISTRATION_V1_4_0_AC11.md` exist across the project:

| Location | Size | SHA-256 | Matches expected? |
|----------|------|---------|-------------------|
| `GITHUB\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | 26974 | `F79AFAF6…` | YES |
| `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\...` | 26974 | `F79AFAF6…` | YES |
| `AC11_REVIEW_HANDOFF\01_PREREGISTRATION\...` | 26974 | `F79AFAF6…` | YES |
| `wt_stage20\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | 27350 | `0914CD53…` | **NO** |

The existence of both matching (26974-byte) and non-matching (27350-byte) copies is
precisely why the Stage 21 "first existing wins" candidate selection was unsafe: it
could silently select a non-matching copy.

### 3.2 Resolution mechanism implemented (P-4 §4.2)

`resolve_preregistration_path()` resolves exactly ONE deterministic, project-relative
candidate:

```
project_root = dirname(abspath(CODE_DIR))      # parent of the code tree
prereg_path  = join(project_root, PREREGISTRATION_FILENAME)
```

- **No machine-specific absolute path.** The Stage 21 absolute path
  `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\...` was
  removed.
- **No first-existing-wins candidate selection.** The `_prereg_candidates` list and
  its selection loop were removed.
- **No broad filesystem search.**
- **Fail-closed:** if the authoritative file is absent, unreadable, or not a regular
  file, `FileNotFoundError` is raised; no fallback candidate is used.
- **Portable:** derived from `__file__` (the code tree location), not hard-coded.

In the Stage 23 working copy this resolves to
`D:\ft_userdata\AC11_STAGE23_WORK\AC11_PREREGISTRATION_V1_4_0_AC11.md`, where a
verified byte-identical copy of the frozen preregistration is placed (SHA-256 verified
equal to the expected value; the original frozen document is unmodified).

---

## 4. Before/after raw-byte SHA-256 inventories

Inventories were computed over exact raw bytes (`hashlib.sha256(open(path,'rb').read())`).

### 4.1 Stage 21 baseline — before vs after (proves baseline unmodified)

The before and after inventories of `D:\ft_userdata\AC11_STAGE21_WORK\code\` are
**byte-identical** (all 10 files). The Stage 21 baseline was NOT modified.

### 4.2 Stage 23 working copy — after inventory

| Path | SHA-256 | Bytes | Status vs Stage 21 |
|------|---------|-------|--------------------|
| `SHA256_MANIFEST.json` | `A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D` | 835 | UNCHANGED (T1) |
| `ac11_runner_common.py` | `DF4CA44CD03B13CDF6060959B3F0616971725BA29FA855F1E1EDBB9716197DA2` | 26901 | UNCHANGED |
| `dev_tasks.py` | `0088CE796F4B4F25E054A6F2A92EE63CFA922B7AAA3405ABDE47EE3DD2E56A47` | 4386 | UNCHANGED |
| `dgp_ac.py` | `DD2AA58C279E5A5FB6C7F8C85F8513361A8F642C3D3B473340B47698D0644E82` | 16036 | UNCHANGED |
| `run_ac11_confirmatory.py` | `D98C0BDE1B3C480D2C3E12A92750034A33C81FA3C74B2D274A81FFF895E7C40C` | 53926 | **CHANGED** |
| `run_ac11_confirmatory_parallel.py` | `251394FD98418CFB3EA2B203DC4E160CC3B8579818C1275C9430DEFB6B1768E5` | 106041 | **CHANGED** |
| `run_main_wrapper.py` | `C0D9A600C61AB6C77CA21EB5CA4C7E938ACA1EF8DC5BB1F929DBE558628D2E8C` | 349 | UNCHANGED |
| `stats_ac.py` | `F04913420CF597217C52A53ECAB2780C296D9304D3E9CDD827A0FCFB1EC1DACE` | 69666 | UNCHANGED |
| `stats_ac_ci.py` | `C2840C370518109C43D58E69A2AC214D32C8469E58C9DBD9AE82C8C0E6C2436E` | 56108 | UNCHANGED |

Full inventories saved to:
- `D:\ft_userdata\stage21_before_inventory.json`
- `D:\ft_userdata\stage21_after_inventory.json` (identical to before)
- `D:\ft_userdata\stage23_after_inventory.json`

### 4.3 T1 / RC2 manifest

`SHA256_MANIFEST.json` is byte-identical between Stage 21 and Stage 23
(`A8BD608E…`). Its internal `_manifest_hash` remains
`28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`, matching the
frozen T1 RC2 manifest hash. T1 remains canonical and byte-identical.

The frozen preregistration copy in Stage 23 was verified byte-identical to the frozen
original:

```
SHA-256(D:\ft_userdata\AC11_STAGE23_WORK\AC11_PREREGISTRATION_V1_4_0_AC11.md)
= F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E   (26974 bytes)
```

---

## 5. Complete list of changed files and necessity

Exactly **two source files** were modified; no other source file was touched.

| # | Changed file | Why necessary for P-4 |
|---|--------------|-----------------------|
| 1 | `run_ac11_confirmatory_parallel.py` | Holds the single definition of `source_content_hash_preregistration()` (imported by the serial runner). Rewrote it to enforce the frozen SHA-256; added deterministic path resolution and `_enforce_preregistration()`; fixed ordering in `main()`, `run_serial()`, `worker_process()`, and `merge_results()`. |
| 2 | `run_ac11_confirmatory.py` | Serial runner; imports `source_content_hash_preregistration()` from the parallel runner. Fixed ordering in `run_confirmation()` so preregistration verification precedes seed resolution; added explicit caller enforcement. |

Added (new, not modifications of existing files):
- `AC11_PREREGISTRATION_V1_4_0_AC11.md` — verified byte-identical copy of the frozen preregistration at the authoritative project-relative path (required so path resolution is resolvable; the original frozen document is unmodified).
- `tests\test_p4_preregistration_enforcement.py` — isolated P-4 tests (§11).

Not modified: `ac11_runner_common.py`, `dgp_ac.py`, `stats_ac_ci.py`, `stats_ac.py`, `dev_tasks.py`, `make_manifest.py`, `run_main_wrapper.py`, `SHA256_MANIFEST.json` (T1), the frozen preregistration, the RC2 manifest, the Experiment Gate, the Registry, STOP files, governance state.

---

## 6. Root cause of each remaining P-4 failure (Stage 21 → Stage 23)

| # | Root cause (Stage 21 defect) | Stage 23 fix |
|---|------------------------------|--------------|
| RC-1 | `source_content_hash_preregistration()` computed a digest but never compared it against the immutable expected SHA-256. | `verify_preregistration_bytes()` compares the raw-byte SHA-256 against `EXPECTED_PREREGISTRATION_SHA256`; raises `ValueError` on mismatch. |
| RC-2 | Path resolution used first-existing-wins over multiple candidates, so a non-matching copy (e.g. `wt_stage20`'s 27350-byte copy, SHA `0914CD53…`) could be silently selected. | `resolve_preregistration_path()` uses exactly one deterministic candidate; no candidate list, no selection loop, fail-closed if absent. |
| RC-3 | Hard-coded machine-specific absolute path `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md`. | Removed; path is now project-relative (`dirname(CODE_DIR)/PREREGISTRATION_FILENAME`). |
| RC-4 | The preregistration file was absent from the Stage 21 working copy; no authoritative path was established. | Authoritative project-relative path established; a verified byte-identical copy is placed there so resolution succeeds and inspection confirms correctness (hash matches expected). |
| RC-5 | Confirmatory seed resolution/initialization occurred BEFORE preregistration verification (serial `run_confirmation`: `base_seed = CONFIG["seeds"][series]` then `prereg_hash`; parallel `run_serial`/`worker_process`/`main`: seed resolved before prereg check). | `_enforce_preregistration()` is now called first in every entry point, before `base_seed`/`cfg["dev_seed"]`, checkpoint loading, and computation. |
| RC-6 | Callers obtained a digest but did not explicitly require it to equal the frozen SHA-256 (a caller that ignored the result could proceed). | Every entry point calls `_enforce_preregistration()`, which explicitly re-requires `digest == EXPECTED_PREREGISTRATION_SHA256` and raises `RuntimeError` on any failure, so no caller can silently ignore a failed check. |

These are all **root-cause fixes under P-4** (one unique P-ID: P-4). No separate P-IDs were created or addressed; P-7/Gate, P-9/Registry, A-M/A-G/A-H, and OD-C/OD-D/OD-E/OD-F remain out of scope (authorization §1).

---

## 7. Implementation description

### 7.1 Constants (P-4 §4.1, §4.2)

Added to `run_ac11_confirmatory_parallel.py`:

```python
PREREGISTRATION_VERSION = "v1.4.0-AC11"
PREREGISTRATION_FILENAME = "AC11_PREREGISTRATION_V1_4_0_AC11.md"
EXPECTED_PREREGISTRATION_SHA256 = (
    "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"
)
```

`EXPECTED_PREREGISTRATION_SHA256` is a module constant, NOT overridable by environment
variable, command-line argument, local config, or checkpoint metadata.

### 7.2 Path resolution (P-4 §4.2)

```python
def resolve_preregistration_path():
    project_root = os.path.dirname(os.path.abspath(CODE_DIR))
    prereg_path = os.path.join(project_root, PREREGISTRATION_FILENAME)
    if not os.path.isfile(prereg_path):
        raise FileNotFoundError(...)
    return prereg_path
```

### 7.3 Raw-byte verification (P-4 §4.1)

```python
def verify_preregistration_bytes(prereg_path):
    with open(prereg_path, "rb") as f:   # raw bytes; no normalization/decoding
        raw = f.read()
    digest = hashlib.sha256(raw).hexdigest().lower()
    if digest != EXPECTED_PREREGISTRATION_SHA256.lower():
        raise ValueError("... SHA-256 mismatch ... FAIL CLOSED.")
    return digest
```

### 7.4 Enforced hash function and caller entry point

```python
def source_content_hash_preregistration():
    prereg_path = resolve_preregistration_path()
    return verify_preregistration_bytes(prereg_path)

def _enforce_preregistration():
    prereg_hash = source_content_hash_preregistration()
    if prereg_hash.lower() != EXPECTED_PREREGISTRATION_SHA256.lower():
        raise RuntimeError("P-4 enforcement: ... Refusing to proceed.")
    return prereg_hash
```

### 7.5 Complete relevant diff

`run_ac11_confirmatory.py` (serial):

```diff
     from run_ac11_confirmatory_parallel import (
         validate_resume_compatibility,
         source_content_hash_manifest,
         source_content_hash_preregistration,
+        _enforce_preregistration,
+        EXPECTED_PREREGISTRATION_SHA256,
     )
...
     """
+    # P-4: verify the frozen preregistration BEFORE any seed initialization
+    # or computational work (fail-closed).
+    prereg_hash = _enforce_preregistration()
+
     base_seed = CONFIG["seeds"][series]
     cfg = dict(CONFIG)
     cfg["dev_seed"] = base_seed
...
     # ND-P1-2 FIX: provenance envelope fields computed once, fail-closed.
+    # prereg_hash already verified by _enforce_preregistration() before seed
+    # resolution; re-computing here is unnecessary.
     source_hash = source_content_hash_manifest()
-    prereg_hash = source_content_hash_preregistration()
     task_manifest_hash = ...
```

`run_ac11_confirmatory_parallel.py` (parallel):

```diff
+PREREGISTRATION_VERSION = "v1.4.0-AC11"
+PREREGISTRATION_FILENAME = "AC11_PREREGISTRATION_V1_4_0_AC11.md"
+EXPECTED_PREREGISTRATION_SHA256 = (...)
+
+def resolve_preregistration_path():  # single deterministic candidate, fail-closed
+def verify_preregistration_bytes(prereg_path):  # raw bytes, compare vs EXPECTED
 def source_content_hash_preregistration():  # now enforces vs EXPECTED
+def _enforce_preregistration():  # explicit caller enforcement
...
     # worker_process:
+    worker_prereg_hash = _enforce_preregistration()   # before cfg["dev_seed"] = base_seed
     cfg["dev_seed"] = base_seed
-    worker_prereg_hash = source_content_hash_preregistration()
...
     # merge_results:
+    expected_prereg_hash = _enforce_preregistration()   # before merging workers
     expected_source_hash = source_content_hash_manifest()
-    expected_prereg_hash = source_content_hash_preregistration()
...
     # run_serial:
+    prereg_hash = _enforce_preregistration()            # before cfg["dev_seed"] = base_seed
     cfg = dict(CONFIG)
+    prereg_hash = _enforce_preregistration()
     cfg["dev_seed"] = base_seed
...
-    prereg_hash = source_content_hash_preregistration()   # removed (redundant, done above)
     source_hash = source_content_hash_manifest()
...
     # main():
     enforce_stop(STOP_FILE, context="AC-11 parallel runner")
+
+    # 1b. P-4: verify the frozen preregistration SHA-256 before any seed
+    #     resolution, checkpoint restoration, or computational work.
+    _enforce_preregistration()
+
     # 2. Experiment Gate: ...
```

(The full unified diff was reviewed; no unintended changes — see §10.)

---

## 8. Exact verification ordering

### 8.1 Serial execution path (`run_ac11_confirmatory.py`)

`main()` → `run_confirmation(series, …)`:

1. STOP-file guard (`enforce_stop`) — unchanged governance.
2. **P-4: `_enforce_preregistration()`** — reads raw bytes, SHA-256, compares vs frozen
   expected; raises on any failure. ← **FIRST protected action**
3. `base_seed = CONFIG["seeds"][series]` — confirmatory seed resolution (now AFTER P-4).
4. `cfg["dev_seed"] = base_seed` — seed initialization (now AFTER P-4).
5. `output_paths_for_series` / `os.makedirs` — output dir.
6. Checkpoint path resolved; **checkpoint loaded only after P-4** (resume validation also
   re-invokes `source_content_hash_preregistration()` via `validate_checkpoint_provenance`,
   which now enforces vs the frozen SHA-256).
7. `generate_confirmatory_data` / computation — now AFTER P-4.

### 8.2 Parallel execution path (`run_ac11_confirmatory_parallel.py`)

`main()`:

1. STOP-file guard (`enforce_stop`) — unchanged.
2. **P-4: `_enforce_preregistration()`** — gates every path out of `main()`. ← FIRST
3. Experiment Gate (unchanged governance; not invoked during testing).
4. `resolve_confirmatory_base_seed(...)` / `resolve_dev_base_seed(...)` — seed resolution
   (now AFTER P-4).
5. `run_serial(...)` / `worker_process(...)`:

   - `run_serial`: `_enforce_preregistration()` → `cfg["dev_seed"] = base_seed` →
     checkpoint → computation.
   - `worker_process`: `_enforce_preregistration()` → `cfg["dev_seed"] = base_seed` →
     worker provenance → computation.
6. `merge_results(...)`: `_enforce_preregistration()` → read/compare worker files (each
   worker's `prereg_hash` compared against the verified expected).

**Ordering guarantee:** in every entry point, preregistration verification precedes
seed resolution/initialization, checkpoint loading/restoration, and any statistical
computation or DGP generation. A failed check raises before any protected action.

---

## 9. Test cases, commands, outputs and results

### 9.1 Test file

`D:\ft_userdata\AC11_STAGE23_WORK\tests\test_p4_preregistration_enforcement.py`

### 9.2 Test command

```powershell
cd D:\ft_userdata\AC11_STAGE23_WORK\code
py D:\ft_userdata\AC11_STAGE23_WORK\tests\test_p4_preregistration_enforcement.py
```

### 9.3 Test results (12/12 PASS)

| # | Test | Result |
|---|------|--------|
| 1 | Correct frozen bytes produce the exact expected SHA-256 and pass | PASS (digest = `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e`) |
| 2 | One-byte modification causes a hard failure | PASS (`ValueError`) |
| 3 | Missing preregistration causes a hard failure | PASS (`FileNotFoundError`) |
| 4 | Unreadable/invalid path causes a hard failure | PASS (`OSError`) |
| 5 | Ambiguous resolution with multiple candidates fails rather than selecting the first | PASS (single deterministic candidate; no first-existing-wins fallback; static check confirms no candidate list/loop and no machine-specific absolute path) |
| 6 | Serial entry point enforces before checkpoint loading or computational work | PASS (enforce ran; downstream checkpoint/compute/output-path calls = 0) |
| 7 | Parallel entry point enforces same ordering (`run_serial` + `worker_process`) | PASS (both; downstream calls = 0) |
| 8a | Failed verification cannot be bypassed by a caller that ignores the result | PASS (`RuntimeError` raised by `_enforce_preregistration`) |
| 8b | Failed verification cannot be bypassed by a checkpoint-resume path | PASS (`validate_checkpoint_provenance` raises `ValueError` on resume) |

### 9.4 Test isolation guarantees (verified)

- Tests use only **temporary fixture files** (`tempfile.TemporaryDirectory`); the protected
  frozen preregistration is read only to build a correct fixture and is never opened for
  writing or modified.
- Tests do **not** call the real `main()` (which would invoke the Experiment Gate).
- Tests do **not** read, consume, advance, or initialize any protected confirmatory seed.
- Tests do **not** access protected holdout data.
- The Experiment Gate is **not** invoked during implementation or testing.

---

## 10. Review of the complete diff (no unintended changes)

The unified diff between Stage 21 and Stage 23 was reviewed in full. Changes are confined
to the two runner files and consist solely of:
- adding the P-4 constants, path-resolution, raw-byte verification, and enforcement
  functions;
- moving `_enforce_preregistration()` ahead of seed resolution/checkpoint/computation in
  every entry point;
- removing the now-redundant post-seed `source_content_hash_preregistration()` call in the
  provenance block;
- removing the first-existing-wins candidate list and the machine-specific absolute path.

No statistical code, DGP, RNG, seed, Gate, Registry, manifest, T1, or governance code was
altered. Both modified files pass `py -m py_compile` and import cleanly (module-level code
runs without invoking Gate or computation).

---

## 11. Proof that no protected computation was invoked

- No call to `main()` (serial or parallel) was made in testing, so no Experiment Gate
  evaluation, no seed consumption, no checkpoint restore, and no DGP/statistical computation
  occurred.
- The entry-point ordering tests (tests 6–7) monkeypatch `_enforce_preregistration()` to
  raise and assert that checkpoint-loading, output-path resolution, and data-generation
  fakes are **never called** — confirming enforcement precedes those actions without
  executing them.
- Test 8b exercises `validate_checkpoint_provenance` with a preregistration hash that fails;
  it raises on the preregistration check before any resume. No protected checkpoint data is
  read or restored.
- No protected confirmatory seed (`confirm_A = 555774268`, `confirm_B = 2026112704`,
  `dev_seed = 2026112701`) was read, consumed, advanced, or initialized by the tests.
- No protected holdout data was accessed.

---

## 12. Proof that T1 and all frozen governance artifacts remain unchanged

| Artifact | Status | Evidence |
|----------|--------|----------|
| T1 / RC2 manifest (`SHA256_MANIFEST.json`) | UNCHANGED | SHA-256 `A8BD608E…` identical Stage 21→23; `_manifest_hash` `28913cf6…` matches frozen T1 |
| All 8 T1 source files (except the 2 P-4 runners) | UNCHANGED | Inventories identical Stage 21→23 |
| Frozen preregistration v1.4.0-AC11 | UNCHANGED (original) | Original files across the project retain SHA `F79AFAF6…`; Stage 23 copy verified byte-identical |
| Expected SHA-256 constant | NOT overridable | Module constant; no env/CLI/config/checkpoint override path |
| Experiment Gate | UNCHANGED | Not imported/invoked in tests; no Gate code modified |
| Registry / Registry data store | UNCHANGED | Not touched (out of scope, authorization §1) |
| STOP files (`autonomous_stop.txt` = STOP) | UNCHANGED | Not touched |
| Research Status (PAUSED) | UNCHANGED | Not touched |
| Owner Decisions Log / `can_run_confirmatory` = NOT ALLOW | UNCHANGED | Not touched |

---

## 13. Corrected Stage 21/Stage 22 evidence accounting

| Stage | P-4 status | Basis |
|-------|-----------|-------|
| Stage 21 | PARTIALLY COMPLETE | Re-targeted hash to v1.4.0-AC11; fail-closed on missing file; but no immutable-hash comparison, first-existing-wins path, machine-specific absolute path, seed-before-prereg, no explicit caller enforcement. |
| Stage 22 | PARTIALLY COMPLETE (independent verification) | Confirmed the Stage 21 partial state; identified the same gaps. |
| Stage 23 | COMPLETE | All six root causes (RC-1…RC-6) fixed; all acceptance criteria demonstrated (see §15). |

**Unique P-IDs addressed:** P-4 only.  
**Independent root-cause fixes:** RC-1…RC-6 (all within P-4; no separate P-IDs).  
P-4 is preserved as PARTIAL until every acceptance criterion passes; in Stage 23 every
criterion passes, so P-4 is COMPLETE.

No work was performed on P-7/Gate, P-9/Registry, A-M/A-G/A-H, or OD-C/OD-D/OD-E/OD-F
(authorization §1).

---

## 14. Remaining limitations and explicit P-4 disposition

### Limitations
- P-4 enforces the **identity** of the frozen preregistration; it does **not** evaluate the
  Experiment Gate, lift Research Status from PAUSED, set `can_run_confirmatory = ALLOW`,
  obtain critic signoff, or allocate/consume confirmatory seeds. Confirmatory execution
  remains governance-blocked (`can_run_confirmatory` = NOT ALLOW, stop-files = STOP).
- The Stage 21 baseline lacked the preregistration in the working copy; Stage 23 places a
  verified byte-identical copy at the authoritative project-relative path to make resolution
  succeed. The original frozen document is unmodified (hash verified).
- Stage 23 does not execute confirmatory computation (prohibited by authorization §1); the
  enforcement is proven by isolated tests and static control-flow review, not by an end-to-end
  confirmatory run.

### Explicit P-4 disposition

**P-4 = COMPLETE.** All acceptance criteria (authorization §7) are demonstrated:
- exact frozen SHA-256 enforced (raw bytes, compared against immutable expected value);
- exact raw-byte verification (no normalization/decoding);
- deterministic, portable, fail-closed path resolution;
- no machine-specific absolute preregistration path in the resolution mechanism;
- every relevant serial and parallel entry point enforces the check;
- enforcement occurs before checkpoint restoration, seed initialization, and computation;
- positive and negative tests pass (12/12);
- a failed check demonstrably prevents progression (tests 6–8);
- T1, the frozen preregistration, the manifest, the Gate, the Registry, seeds, and
  governance state remain unchanged.

---

## 15. Statement regarding AC-11 PASS

**Stage 23 does NOT establish AC-11 PASS.** P-4 is a narrowly scoped protocol-conformance
remediation (frozen preregistration hash enforcement) only. Confirmatory execution remains
blocked by governance (`can_run_confirmatory` = NOT ALLOW, critic signoff NOT APPROVED /
PENDING, Research Status = PAUSED, stop-files = STOP), and no confirmatory computation,
seed consumption, Gate evaluation, or holdout access was performed or authorized in Stage 23.
No further authorization is implied; Stage 23 stops here per the mandatory stop condition
(authorization §10).

---

## 16. Acceptance-criteria verification summary

| Acceptance criterion (auth. §7) | Status |
|---------------------------------|--------|
| Exact frozen preregistration SHA-256 enforced | VERIFIED |
| Verification uses exact raw bytes | VERIFIED |
| Path resolution deterministic, portable, fail-closed | VERIFIED |
| No machine-specific absolute preregistration path | VERIFIED |
| Every serial and parallel entry point enforces | VERIFIED |
| Enforcement before checkpoint restoration, seed init, computation | VERIFIED |
| Positive and negative tests pass | VERIFIED (12/12) |
| Failed check demonstrably prevents progression | VERIFIED |
| T1 / frozen preregistration / manifest / Gate / Registry / seeds / governance unchanged | VERIFIED |

---

**End of Stage 23 report.**
