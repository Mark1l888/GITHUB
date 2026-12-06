# HYBRID 3.0 — STAGE 14: MANIFEST AND GATE PROVENANCE RECONCILIATION

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report:** `D:\ft_userdata\AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md`  
**Package under audit:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Repository:** `Mark1l888/GITHUB`  
**Commit audited:** `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` (Stage 13, current `origin/main`)  
**Blob SHA (Stage 13 doc):** `b40e5cf703ee3ac4b179b3da0e0b56118a267aee`  
**SHA-256 (Stage 13 doc):** `22699A7862134D29AF6BBA7520141327B0B61F39A4F8CEF59178E94CE94E2E1D`  
**Frozen preregistration v1.4.0-AC11:** `AC11_PREREGISTRATION_V1_4_0_AC11.md`  
**SHA-256 (frozen prereg):** `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`  
**RC2 manifest hash (frozen protocol):** `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY independent forensic audit  
**Stop file:** `user_data/autonomous_stop.txt` = `STOP` (6 bytes) — confirmed unmodified  
**Seeds:** `555774268` and `2026112704` — NOT consumed, NOT generated, NOT spent  

---

## 1. Executive Verdict

**No scientifically and technically valid execution path to the original AC-11 PASS under frozen preregistration v1.4.0-AC11 currently exists.** The route remains BLOCKED at multiple independent layers. This Stage 14 audit is forensic and read-only; it does not execute confirmatory calculations, create a Release Lock, change governance, modify code, or adjudicate owner decisions.

### Principal findings

| Erratum | Subject | Determination |
|---|---|---|
| A | Static manifest `_manifest_hash` `28913cf6…` | **VERIFIED reproducible** — the stated formula (sort by filename, concat each hex digest UTF-8 + `b"\0"`, SHA-256) produces exactly `28913cf6…`. Per-file hashes match actual file contents when computed from LF-normalized bytes (CRLF→LF, matching Git blob bytes). Errata A's claimed `32c2afbf…` is NOT reproducible by the stated formula or by CRLF bytes. |
| B | Preregistration binding (both runners) | **CONTRADICTED** — both serial and parallel runners resolve `source_content_hash_preregistration()` to `AC11_PREREGISTRATION_V1_3_0_AC11.md` (v1.3.0), NOT the frozen v1.4.0-AC11. The v1.3.0 preregistration file does not exist in the repository. Gate calls hardcode `data_version="v1.3.0-AC11"`, `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"`, `critic_signoff=None`, `critic_id=None`. |
| C | Critic approval workflow | **NOT IMPLEMENTED** — Gate reads `independent_reviews` from the hypothesis registry, but both runners pass `critic_signoff=None, critic_id=None`. Gate always BLOCKS on the critic check. No hardcoded APPROVED bypass exists; the design is correct but unwired. |
| D | Condition #9 / OD-1 critical path | **Condition #9 SATISFIED.** OD-1 is NOT a normative prerequisite for #9 (Reading B is recorded and honored prospectively). OD-1 remains advisable for provenance clarity only. No binding governance source makes OD-1 mandatory. |
| E | 278 task count | **VERIFIED** — exactly 278 tasks per series (83 negative + 195 positive). Both runners have identical `DGP_SIZE_VALID_CI`. Parallel block spans lines 421–731 (not 550). AC-N12/AC-P10 excluded (Reading B); AC-P9 excluded (descriptive only). |
| F | Condition #6 | **NOT SATISFIED** — no independent self-audit artifact exists. Distinct from §20 #4 (independent critic signoff). Can be produced before confirmatory without consuming seeds. |
| G | Condition #7 | **SCIENTIFICALLY UNCERTAIN** — per-series interpretation is strongest but §16 element 7 is ambiguous. Independent adjudication required before launch. |

**Current overall status: NO-GO.** Confirmatory A/B must NOT be executed under the current state.

---

## 2. Stage 13 GitHub Identity and SHA-256

| Field | Value |
|---|---|
| Repository | `Mark1l888/GITHUB` |
| Remote | `https://github.com/Mark1l888/GITHUB.git` |
| Current `origin/main` SHA | `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` |
| Local clone HEAD | `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` (matches) |
| Stage 13 document | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE13_FINAL_NORMATIVE_RECONCILIATION_AND_PASS_PATH_AUDIT.md` |
| Stage 13 blob SHA | `b40e5cf703ee3ac4b179b3da0e0b56118a267aee` |
| Stage 13 SHA-256 | `22699A7862134D29AF6BBA7520141327B0B61F39A4F8CEF59178E94CE94E2E1D` |
| Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` |
| Frozen prereg SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |

Commit parent chain verified: Stage 10 (`c0937e5a`) → Stage 11 (`ef46cdea`) → Stage 12 (`db67c64`). Stage 13 is the working-tree state at commit `dda4b9f` (not yet published to `origin/main` at the time of Stage 13 writing; the local clone fetched from `origin/main` is at `dda4b9f` which is the current remote HEAD).

---

## 3. Exact Static Manifest Hash Discrepancy and Calculation

### 3.1 The stated formula (Stage 13 §5.3)

> The `_manifest_hash` is computed as:
> 1. Sort the 8 per-file hex digests alphabetically by filename.
> 2. Concatenate each hex digest (UTF-8 encoded) followed by a null byte (`b"\0"`).
> 3. Compute SHA-256 of the resulting byte sequence.

### 3.2 Independent reproduction (VERIFIED)

Using the eight per-file SHA-256 values from RC2 `SHA256_MANIFEST.json`, sorted by filename:

| # | Filename | SHA-256 (per-file) |
|---|---|---|
| 1 | `ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` |
| 2 | `dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` |
| 3 | `dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` |
| 4 | `run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` |
| 5 | `run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` |
| 6 | `run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` |
| 7 | `stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` |
| 8 | `stats_ac_ci.py` | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` |

Computed `_manifest_hash`: `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`  
Recorded `_manifest_hash`:  `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`  
**Match: TRUE — the stated formula is correct and reproducible.**

### 3.3 Byte-level mechanism: CRLF vs LF

The working-tree files in the repository have **CRLF line endings** (`.gitattributes` contains `* text=auto`; `ac11_runner_common.py` has 635 CRLF pairs). The manifest per-file hashes were computed from **LF-normalized bytes** (CRLF→LF, matching Git blob bytes). Verification: computing SHA-256 of each file with CRLF→LF conversion produces exactly the manifest values (all 8 match). Computing SHA-256 of the raw CRLF bytes produces different values (e.g., `ac11_runner_common.py` raw CRLF = `879953268acf9fd0…` vs manifest `df4ca44cd03b13cd…`).

**This is the exact byte-level mechanism:** the manifest hashes are LF-normalized (Git blob) bytes, not raw CRLF working-tree bytes.

### 3.4 Errata A's claimed `32c2afbf…` — NOT reproducible

Errata A states an independent calculation produced `32c2afbf247869e03bd292cc4ca78e7828ae7c0df8a5d22339b28c84074b3567`. This hash was tested against the following methods; NONE produces it:

| Method tested | Result | Matches `32c2afbf…`? |
|---|---|---|
| Stated formula (by filename + null, LF bytes) | `28913cf6…` | NO |
| CRLF-based per-file hashes + null | `c22bd2f0e5dadf5fc6763a994bf00e5e336dde0d8cef89a40bcb59d892b1c66f` | NO |
| Sort by hash value + null | `8267564e256d2a00c29492eefe1d3e92395cd13a4557428f385693db186a87c9` | NO |
| By filename + null + `_manifest_hash` appended | `83763bb51f01530bf17c50c3451e12d5b7d1d0d995f1184619c1106b31af8a9c` | NO |

**Conclusion:** `32c2afbf…` cannot be reproduced by the stated formula or by any tested variant. It remains **NOT VERIFIED** as a valid output of any identified method. The `28913cf6…` hash IS valid and reproducible.

### 3.5 Two distinct manifests exist

| Manifest | Path | `_manifest_hash` | File count | Notes |
|---|---|---|---|---|
| RC2 code manifest | `…/rc2_canonical_code/SHA256_MANIFEST.json` | `28913cf6…` | 8 files | Referenced by frozen prereg §9 and D7. |
| Top-level source manifest | `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` | `e86c052e…` | 9 files (incl. `hypothesis_registry.py`) | Different per-file hashes for 4 of 8 shared files. |

These manifests are **NOT identical**: different `_manifest_hash`, different file counts, different per-file hashes for `ac11_runner_common.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `stats_ac_ci.py`. The `02_SOURCE_CODE/` directory contains different file versions than `rc2_canonical_code/` (verified by direct file hash comparison — all 4 spot-checked files differ). D7's claim that the top-level manifest "matches" `code\SHA256_MANIFEST.json` is **not supported by the actual bytes**.

---

## 4. Authoritative Manifest Generator Determination

### 4.1 `make_manifest.py` (legacy helper)

Path: `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/make_manifest.py`

- Lists only **6 files**: `stats_ac_ci.py`, `dgp_ac.py`, `runner_ac_ci.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `dev_tasks.py`
- Targets a different directory: `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING_REMEDIATED\code\`
- Outputs to `SHA256_MANIFEST_REMEDIATED.json` (not the canonical manifest name)
- Uses the same `_manifest_hash` algorithm (sort by filename, concat + `b"\0"`, SHA-256) at lines 23–28
- **NOT part of the canonical runtime**, not imported by any runner, correctly excluded from the source manifest (per D7)
- `runner_ac_ci.py` is not in the authoritative 8-file set

### 4.2 Authoritative determination

The authoritative manifest generator is **not `make_manifest.py`**. The `SHA256_MANIFEST.json` in `rc2_canonical_code/` is the authoritative source manifest. Its generation method is not separately documented as a standalone script — the manifest itself is the artifact, and its `_manifest_hash` is computed by the formula verified in Section 3.2. The `test_manifest_gate.py` test (Section 5.7 below) independently verifies the manifest against actual files and recomputes `_manifest_hash`.

The manifest generator question is resolved as: **no separate authoritative generator script exists for the RC2 manifest; the manifest is a hand-maintained artifact whose hash formula is verified by `test_manifest_gate.py` and independently reproduced in this audit.**

---

## 5. Static vs Runtime Hash Mechanism Comparison

| Mechanism | Input files/modules | Sort/order | Byte representation | Separators | Paths/filenames included? | `_manifest_hash` excluded? | Invoked by canonical runner? | Tests verifying it |
|---|---|---|---|---|---|---|---|---|
| **A. Per-file SHA-256** | Each of 8 RC2 source files individually | N/A (per file) | Raw file bytes (LF-normalized, CRLF→LF) | None (single hash per file) | No (content only) | N/A | Indirectly (used as inputs to B) | `test_manifest_gate.py::test_manifest_matches_actual_files` |
| **B. Static `_manifest_hash`** | 8 per-file hex digests from `SHA256_MANIFEST.json` | Sorted by filename | Hex digest strings, UTF-8 encoded | `b"\0"` after each digest | No (digests only, no paths) | Yes (field removed before computation) | Not at runtime (static artifact) | `test_manifest_gate.py::test_manifest_matches_actual_files` (recomputes) |
| **C. Runtime `source_content_hash_manifest()`** | 7 modules via `sys.modules`: `ac11_runner_common`, `dgp_ac`, `stats_ac_ci`, `stats_ac`, `dev_tasks`, `run_ac11_confirmatory_parallel`, plus `run_ac11_confirmatory` if in `sys.modules` | Sorted by module name | Raw file bytes (`mod_file` read `"rb"`) | `b"\0"` after each module's content hash | No (content hash only, paths not included in hash) | N/A (returns a single hash, not a manifest dict) | **YES** — called in serial runner `run_confirmation()` (line 903), parallel runner `main()` (line 1579), worker (line 1048), merge validation (line 1294) | `test_manifest_gate.py::test_source_hash_includes_runner_common`, `test_source_hash_detects_runner_common_change`; `test_provenance.py::test_source_hash_covers_all_modules` |
| **D. Runtime `source_content_hash_full()`** | Same 7 modules as C | Sorted by module name | Raw file bytes | `b"\0"` after each module's content hash | **YES** — `manifest[os.path.abspath(mod_file)] = content_hash` (full path is the dict key) | Yes (added as `_manifest_hash` key after computation) | Available but **not called** in the canonical runner's main confirmation path | `test_provenance.py::test_source_hash_covers_all_modules` |
| **E. Runtime `source_content_hash_files()`** | Caller-supplied list of file paths | Sorted by file path | Raw file bytes | `b"\0"` after each file | No (content only) | N/A | Not called in canonical runner | `test_manifest_gate.py` does not test it directly; defined in `ac11_runner_common.py` line 617 |
| **F. Release Lock `source_manifest.sha256`** | `AC11_SOURCE_MANIFEST_SHA256.json` file | N/A | Raw file bytes | None | Yes (the manifest file itself) | N/A | Verified by `verify_release_lock()` (not in runner execution path) | `test_provenance.py::test_release_lock_verifies_ok` |

### Key distinctions

- **A vs B:** A hashes file contents; B hashes the *digest strings* from A. Different inputs, different outputs.
- **B vs C/D:** B uses the static manifest JSON's stored digests (LF-normalized file bytes); C/D re-read the actual imported module files at runtime (raw bytes as they exist on disk at runtime — CRLF if not normalized). These can produce different values if file bytes differ between manifest-creation time and runtime.
- **C vs D:** C returns a single hex string; D returns a dict mapping full file paths to hashes, plus `_manifest_hash`. D includes paths as dict keys (but not in the hash computation itself).
- **F:** The Release Lock records the SHA-256 of the *manifest file* (`AC11_SOURCE_MANIFEST_SHA256.json`), not the `_manifest_hash` field within it. Current lock value: `e86c052e…` (top-level manifest), NOT `28913cf6…` (RC2 manifest).

---

## 6. Serial and Parallel Preregistration Hash Binding Comparison

### 6.1 Serial runner (`run_ac11_confirmatory.py`)

**Function resolution:** `source_content_hash_preregistration()` is **imported from the parallel runner module** (lines 66–67):
```python
from run_ac11_confirmatory_parallel import (
    validate_resume_compatibility,
    source_content_hash_manifest,
    source_content_hash_preregistration,
)
```

**Call sites:**
| Context | Line(s) | Function called |
|---|---|---|
| First execution | 903–904 | `source_hash = source_content_hash_manifest()`, `prereg_hash = source_content_hash_preregistration()` |
| Checkpoint resume | 932–933 | Both passed to `validate_resume_compatibility()` which calls them |
| Checkpoint envelope | 1036 | `"prereg_hash": prereg_hash` stored |
| Gate call | 1146–1164 | Gate arguments (see table below) |

**Preregistration file resolved:** `source_content_hash_preregistration()` (defined in parallel runner line 318–331) resolves:
```python
prereg_path = os.path.join(STAGING_WORKSPACE, "AC11_PREREGISTRATION_V1_3_0_AC11.md")
```
where `STAGING_WORKSPACE = os.path.dirname(STAGING_ROOT)` = parent of `rc2_canonical_code`. The file `AC11_PREREGISTRATION_V1_3_0_AC11.md` **does not exist in the repository** (confirmed via `git ls-tree` — no `V1_3_0_AC11` file found). At runtime this would raise `FileNotFoundError`.

**Gate call (lines 1146–1164):**
```python
verdict = gate.can_run_confirmatory(
    hypothesis_id="AC-11-CI-COVERAGE",
    data_version="v1.3.0-AC11",           # WRONG — should be v1.4.0-AC11
    params={...},
    data_source="synthetic",
    protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md",  # WRONG — should be v1.4.0
    metrics={"primary_metric": "ci_coverage"},
    critic_signoff=None,                  # WRONG — should be "APPROVED"
    critic_id=None,                       # WRONG — should match approved review
    ...
)
```

### 6.2 Parallel runner (`run_ac11_confirmatory_parallel.py`)

**Function definition:** `source_content_hash_preregistration()` at lines 318–331:
```python
def source_content_hash_preregistration():
    prereg_path = os.path.join(STAGING_WORKSPACE, "AC11_PREREGISTRATION_V1_3_0_AC11.md")
    ...
    return _file_content_hash(prereg_path)
```

**Other hash functions:**
- `source_content_hash_manifest()` (lines 268–315): hashes 7 modules via `sys.modules`, sorted by module name, content hash + `b"\0"`. Includes `run_ac11_confirmatory` if in `sys.modules`.
- `source_content_hash_full()` (lines 334–378): same modules, returns dict with full paths as keys + `_manifest_hash`.
- `source_hash()` (lines 243–265, DEPRECATED): path-dependent, includes full paths, only 4 files, mixes `STAGING_ROOT` and `AC2025_CODE` paths.
- `source_content_hash_files()` (imported from `ac11_runner_common` line 47): hashes caller-supplied file paths.

**Call sites:**
| Context | Line(s) | Function called |
|---|---|---|
| First execution (`main()`) | 1579–1580 | `source_hash = source_content_hash_manifest()`, `prereg_hash = source_content_hash_preregistration()` |
| Worker | 1048–1049 | `worker_source_hash = source_content_hash_manifest()`, `worker_prereg_hash = source_content_hash_preregistration()` |
| Merge validation | 1294–1295 | `expected_source_hash = source_content_hash_manifest()`, `expected_prereg_hash = source_content_hash_preregistration()` |
| Gate call | 1894–1912 | Gate arguments (see table below) |

**Gate call (lines 1894–1912):** Identical wrong bindings as serial runner:
```python
data_version="v1.3.0-AC11",
protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md",
critic_signoff=None,
critic_id=None,
```

### 6.3 Comparison table

| Binding | Serial | Parallel | Frozen v1.4.0 requirement | Result |
|---|---|---|---|---|
| Series A seed | `2026112703` (line 126) | `2026112703` (line 153) | `555774268` | **NON-CONFORMANT** (consumed seed) |
| Series B seed | `2026112704` (line 127) | `2026112704` (line 154) | `2026112704` | CONFORMANT |
| code_version | `v1.3.0-AC11-rc1` (line 145) | `v1.3.0-AC11-parallel-rc1` (line 149) | `v1.4.0-AC11` | **NON-CONFORMANT** |
| schema_version | `v1.3.0-AC11-rc2` (line 146) | `v1.3.0-AC11-parallel-rc2` (line 150) | `v1.4.0-AC11` | **NON-CONFORMANT** |
| Gate `data_version` | `"v1.3.0-AC11"` (line 1148) | `"v1.3.0-AC11"` (line 1896) | `"v1.4.0-AC11"` | **NON-CONFORMANT** |
| Gate `protocol` | `"AC11_PREREGISTRATION_V1_3_0_AC11.md"` (line 1154) | `"AC11_PREREGISTRATION_V1_3_0_AC11.md"` (line 1902) | `"AC11_PREREGISTRATION_V1_4_0_AC11.md"` | **NON-CONFORMANT** |
| Prereg hash source file | V1_3_0 (via parallel import, line 326) | `AC11_PREREGISTRATION_V1_3_0_AC11.md` (line 326) | frozen v1.4.0-AC11 | **NON-CONFORMANT; file does not exist** |
| Runtime manifest verification | `source_content_hash_manifest()` called | `source_content_hash_manifest()` called | correct canonical code identity | PARTIAL — hashes 7 modules at runtime, but file bytes at runtime may differ from manifest |
| `critic_signoff` | `None` (line 1156) | `None` (line 1904) | `"APPROVED"` | **NON-CONFORMANT** |
| `critic_id` | `None` (line 1157) | `None` (line 1905) | non-empty, matching approved review | **NON-CONFORMANT** |

**Conclusion: Neither runner binds execution to the frozen v1.4.0 preregistration.** Both bind to v1.3.0 (a non-existent file at runtime), and both pass `None` for critic signoff/id to the Gate.

---

## 7. Correct Critic Approval Workflow

### 7.1 How an independent critic approval is stored

In the hypothesis registry (`02_SOURCE_CODE/hypothesis_registry.py`):
- Each hypothesis entry has an `independent_reviews` field (REGISTRY_FIELDS line 51), a list of review dicts
- Each review dict contains: `critic_id`, `verdict` (APPROVED / REFUTED / REQUIRES_REVISION), `comment`, `at` (timestamp)
- Reviews are added via `HypothesisRegistry.add_review()` (line 364), which calls `update_status()` to append a new immutable version line
- The registry stores entries as JSONL (append-only, never modified); `entry_hash` provides immutability verification
- The registry also stores `data_version` and `pre_registered_params` on each hypothesis entry

### 7.2 How it is retrieved

- `HypothesisRegistry.get_hypothesis(hypothesis_id)` returns the latest version of the hypothesis
- The Gate's `can_run_confirmatory()` retrieves: `hyp = self.registry.get_hypothesis(hypothesis_id)`, then `reviews = hyp.get("independent_reviews", []) or []`
- Approved reviews are filtered: `approved = [r for r in reviews if r.get("verdict") == "APPROVED"]`
- Approved critic IDs: `approved_critic_ids = {r.get("critic_id") for r in approved if r.get("critic_id")}`

### 7.3 Which component supplies `critic_signoff` and `critic_id` to the Gate

**The runner supplies both as arguments** to `gate.can_run_confirmatory()`:
- Serial runner lines 1156–1157: `critic_signoff=None, critic_id=None`
- Parallel runner lines 1904–1905: `critic_signoff=None, critic_id=None`

The Gate does NOT look up the critic signoff itself; it receives them as parameters and validates them against the registry's approved reviews.

### 7.4 Dynamic read from registry vs embedded in runner configuration

**Dynamically read from the registry** for the review verdicts (`independent_reviews`), but **hardcoded as None in runner configuration** for `critic_signoff` and `critic_id`. The correct workflow requires:
1. External critic creates an APPROVED review in the registry (via `add_review()`)
2. Runner supplies `critic_signoff="APPROVED"` and `critic_id=<matching critic_id>` as arguments to the Gate
3. Gate verifies: at least one APPROVED review exists, `critic_signoff == "APPROVED"`, `critic_id` is non-empty, and `critic_id` matches an approved review's `critic_id`

### 7.5 Does any code path allow hardcoded or synthetic approval?

**No.** The Gate code (lines 563–580) requires:
- `bool(approved)` — at least one review with `verdict == "APPROVED"` in the registry
- `(critic_signoff == "APPROVED")` — the argument must be exactly `"APPROVED"`
- `bool(critic_id)` — the argument must be non-empty
- `(critic_id in approved_critic_ids)` — the argument must match an approved review's `critic_id`

There is no code path that sets `critic_signoff = "APPROVED"` internally. Both runners pass `None`. There is no self-approval bypass.

### 7.6 What is required for a real approval record to cause Gate ALLOW

All of the following must hold simultaneously:
1. Hypothesis `AC-11-CI-COVERAGE` is registered in the registry with status in `{REGISTERED, VALIDATION_PENDING}`
2. `independent_reviews` contains at least one review with `verdict == "APPROVED"` and a non-empty `critic_id`
3. Runner calls `can_run_confirmatory()` with `critic_signoff="APPROVED"` and `critic_id=<that critic's ID>`
4. `data_version` matches the hypothesis's registered `data_version`
5. `params` match the hypothesis's registered `pre_registered_params`
6. `metrics` contains `primary_metric`
7. `protocol` is a non-empty string
8. `data_source` is permitted and not holdout

Currently all of these fail: no registry is configured (`self.registry = None` when runners instantiate `ExperimentGate()` with no arguments), `critic_signoff=None`, `critic_id=None`, `data_version="v1.3.0-AC11"` (wrong), `protocol` points to v1.3.0 document (wrong).

### 7.7 Does the review target the exact current frozen protocol or an outdated DRAFT?

The Gate's check 7 (`protocol_approved`) only verifies `protocol.strip() != ""` — it does **not** verify that the protocol matches the frozen v1.4.0-AC11 or any specific document. The runners pass `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` (an outdated/superseded document). The frozen preregistration v1.4.0-AC11 §20 requires "Independent critic signoff = APPROVED" but does not explicitly require the review to be bound to v1.4.0-AC11. However, D9 requires the review to be independent and APPROVED, and the trust architecture recommends binding to the final code and protocol.

### 7.8 Separation of concerns

| Layer | Source | Status |
|---|---|---|
| Frozen §20 requirement | Preregistration v1.4.0-AC11 §20 row 4 | "Independent critic signoff = APPROVED" — PENDING |
| Gate implementation | `experiment_gate.py` `can_run_confirmatory()` | Correct logic; requires registry + APPROVED review + matching critic_id |
| Trust-architecture measures | Owner trust root documents | Additional measures (external critic, code-hash binding, timestamp) not in Gate code |

---

## 8. Condition #9 / OD-1 Critical Path Reconciliation

### 8.1 Frozen protocol references

- **Prereg §4 line 131:** "Reading B is adopted. AC-N12 and AC-P10 are documented statistical limitations (blockers): ALL METHODS SIZE_INVALID or METHOD_INAPPLICABLE. No CI coverage is computed for AC-N12/AC-P10."
- **Prereg §5.3 line 162:** "No CI method achieves valid coverage on AC-N12 at n=300. All methods classified SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 and AC-P10. No CI coverage computed for these DGPs."
- **Prereg §16 element 9 (line 309):** "The Reading B selection for AC-N12/AC-P10 is recorded and honored."
- **Owner Decision D3:** "Option taken: Reading B." (Owner Decisions Log, lines 58–73)

### 8.2 Condition #9 status: SATISFIED

**Reading B is recorded** in three places (§4, §5.3, D3). **Reading B is honored prospectively** — the frozen `DGP_SIZE_VALID_CI` in both runners excludes AC-N12 and AC-P10 entirely (verified by source-level parsing, Section 9). No current frozen task computes CI coverage for AC-N12 or AC-P10.

**OD-1 is NOT a normative prerequisite for #9.** Stage 13 §4 explicitly states: "OD-1 remains advisable for provenance clarity but is not a normative prerequisite for #9." The four historical `ci_coverage` entries for AC-N12/AC-P10 were computed 2026-11-25/26 under v1.1.0-FIXED/v1.3.0-AC11, 3–4 days before Reading B was adopted (2026-11-29). They are historical artifacts from a different protocol, not violations of the frozen v1.4.0-AC11 rule.

### 8.3 OD-1 status: Optional provenance documentation

OD-1 (document Validation A/B `ci_coverage` for AC-N12/AC-P10 as pre-Reading-B deviation) is advisable but optional. No binding governance document independently requires OD-1:
- Frozen prereg §4, §5.3, §16 element 9: require Reading B to be "recorded and honored" — both satisfied
- §20 preconditions: do not mention OD-1
- Owner Decisions Log: OD-1 listed as "Owner decision" but marked as advisable, not mandatory
- D3 (Reading B) is already DONE

**Determination: Remove OD-1 from the mandatory critical path.** It remains as an optional provenance documentation step. Condition #9 remains SATISFIED without it.

---

## 9. Exact 278 Task Count Verification

### 9.1 Source-level parsing

The `DGP_SIZE_VALID_CI` dict was parsed from both runners:

- Serial: `run_ac11_confirmatory.py` lines 237–550
- Parallel: `run_ac11_confirmatory_parallel.py` lines 421–731

**Line range correction:** Stage 13 E6 stated the parallel block extends through approximately line 731, not line 550. **Verified: the parallel `DGP_SIZE_VALID_CI` closing `}` is at line 731.** The serial block closes at line 550. Both blocks contain identical entries.

### 9.2 Verification results

| Check | Serial | Parallel | Match? |
|---|---|---|---|
| DGP cells (entries) | 35 | 35 | YES |
| Entries only in one runner | 0 | 0 | YES |
| AC-N12 present | NO | NO | YES |
| AC-P10 present | NO | NO | YES |
| AC-P9 present | NO | NO | YES |
| Method lists identical | — | — | YES |
| Tasks per series | 278 | 278 | YES |

### 9.3 Task count calculation (278)

**Negative controls (β₁=0, size-valid DGPs only):**

| DGP | Methods | Tasks |
|---|---|---|
| AC-N1 | 11 | 11 |
| AC-N2 | 6 | 6 |
| AC-N3 | 6 | 6 |
| AC-N4 | 9 | 9 |
| AC-N5 | 9 | 9 |
| AC-N6 | 5 | 5 |
| AC-N7 | 6 | 6 |
| AC-N8 | 8 | 8 |
| AC-N9 | 9 | 9 |
| AC-N10 | 6 | 6 |
| AC-N11 | 8 | 8 |
| **Negative subtotal** | | **83** |

**Positive controls (3 effect sizes each: 0.10, 0.20, 0.40):**

| DGP | Methods per effect | ×3 effect sizes | Tasks |
|---|---|---|---|
| AC-P1 | 11 | ×3 | 33 |
| AC-P2 | 6 | ×3 | 18 |
| AC-P3 | 6 | ×3 | 18 |
| AC-P4 | 9 | ×3 | 27 |
| AC-P5 | 9 | ×3 | 27 |
| AC-P6 | 9 | ×3 | 27 |
| AC-P7 | 9 | ×3 | 27 |
| AC-P8 | 6 | ×3 | 18 |
| **Positive subtotal** | | | **195** |

**Grand total: 83 + 195 = 278 tasks per series.**

### 9.4 Exclusions explained

| Exclusion | Rationale | Source |
|---|---|---|
| AC-N12 (1 cell) | ALL METHODS SIZE_INVALID / METHOD_INAPPLICABLE; Reading B blocker | Prereg §4, §5.3 |
| AC-P10 × 3 effect sizes (3 cells) | Maps to AC-N12; ALL METHODS SIZE_INVALID; Reading B blocker | Prereg §4, §5.3 |
| AC-P9 × 3 effect sizes (3 cells) | Regime-switching, descriptive only; coverage acceptance NOT gated | Prereg §2 el.18, §5.4 |

Total DGP×effect cells in prereg §2 element 1: 42. Excluded: 4 (Reading B) + 3 (AC-P9 descriptive) = 7. Remaining: 35 cells. Tasks = sum of size-valid methods across 35 cells = **278**.

### 9.5 No task loss or duplication

- `build_full_compute_list` (`ac11_runner_common.py` line 118) iterates `DGP_SIZE_VALID_CI.items()`, skips AC-P9, includes only methods in `ci_methods` or `hac_methods`
- `build_compute_list` (parallel runner line 1207) uses the same map
- Both runners produce identical key sets and method lists
- `task_identity` uses the canonical 4-tuple `(dgp_id, kind, beta1_true, method_name)` — no silent overwrite
- AC-P9 is skipped both in `DGP_SIZE_VALID_CI` (not present) and in `run_confirmation` (line 894: `if dgp_id == "AC-P9": continue`)
- The full matrix is exactly the v1.4.0-AC11 inventory per prereg §2 element 1 and §5 classifications

---

## 10. Condition #6 Normative and Evidence Assessment

### 10.1 Frozen protocol text

**Preregistration v1.4.0-AC11 §16 element 6 (line 306):**
> "Independent self-audit confirms implementation correctness."

### 10.2 Distinction A vs B vs C

| Layer | Source | What it requires | Status |
|---|---|---|---|
| **A. Frozen minimum for §16 #6** | §16 element 6 | Independent self-audit confirms implementation correctness | **NOT SATISFIED** — no self-audit artifact exists |
| **B. §20 external critic signoff** | §20 row 4 | Independent critic signoff = APPROVED | **PENDING** — Stage 1 critic = NOT APPROVED |
| **C. Trust-architecture recommendations** | Owner trust root docs | Stronger review (code-hash binding, timestamp, external independence) | Recommended, not frozen-mandatory |

A, B, and C are **distinct and must not be merged**. §16 #6 is an internal self-audit; §20 #4 is an external critic approval.

### 10.3 Evidence search results

Exhaustive search conducted across the package:

| Location searched | Result |
|---|---|
| `B_protocols_governance/` | No self-audit artifact found |
| `A_final_documents/` | No self-audit artifact found |
| Previous Stage 1–10 audit reports | No independent implementation self-audit found |
| AC-1 through AC-10 completion evidence | No self-audit artifact found |
| RC2 implementation reviews | No self-audit artifact found |
| Test reports (`test_release_lock.py`, `test_manifest_gate.py`) | Structural tests only; no self-audit of implementation correctness |
| Manifest verification reports | Hash verification only; no self-audit |
| Independent audit records | Stage 1 critic review exists but is NOT APPROVED and wrong target (DRAFT) |

**No file with a dedicated self-audit filename exists** (`self-audit*`, `implementation_audit*`, `code_self_audit*`, etc.). **No qualifying evidence of an independent implementation self-audit exists in any format.**

### 10.4 What must not be conflated

The absence of a particular filename does not by itself prove the absence of qualifying evidence; however, no qualifying evidence exists in any format. The Stage 1 critic review is NOT a substitute: it targets a DRAFT (not v1.4.0-AC11), is NOT APPROVED, and has a SHA-256 identity verification failure.

### 10.5 Missing evidence

A separate self-audit artifact is required that:
- Confirms implementation correctness of the RC2 confirmatory runner (`run_ac11_confirmatory.py` and `run_ac11_confirmatory_parallel.py`)
- Is performed by an independent auditor (party other than the code author)
- Is bound to the final code hash and preregistration SHA
- Documents that statistical methods, acceptance criteria, and thresholds match the frozen preregistration

**Can it be produced before confirmatory execution without consuming seeds?** YES. A self-audit is a source-code and documentation review; it does not require confirmatory computation or seed consumption.

### 10.6 Typo correction

Stage 13 contains the typo `v1.4.0-AC10` (e.g., §8.4 table: "wrong target (DRAFT, not v1.4.0-AC10)"). The correct target version is **v1.4.0-AC11**. This typo is corrected in this Stage 14 document; Stage 13 is NOT edited (read-only restriction).

---

## 11. Condition #7 Interpretation

### 11.1 Relevant protocol text

- **§2 element 19** (line 73): "Two validation series — Confirmatory A AND Confirmatory B both compute CI coverage — neither substitutes for the other"
- **§7** (lines 185–186): Both Confirmatory A and Confirmatory B are "Yes — basis for AC-11 COMPLETED"
- **§16 element 3** (line 303): "Both Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series"
- **§16 element 7** (line 307): "HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination"
- **§19** (line 351): "No declaring CI coverage PASS without both Confirmatory A and B computed"

### 11.2 Interpretations considered

1. **Pooled A/B:** A passing method×DGP in either series satisfies #7 for that combination
2. **Per-series:** Each series must independently have ≥1 passing method×DGP in each family
3. **Hybrid:** Both A and B must compute all required cells; #7 assessed on pooled results

### 11.3 Determination

The text supports interpretation #2 (per-series) most strongly:
- §2 element 19: "neither substitutes for the other" — each series stands independently
- §7: Both A and B are independently "basis for AC-11 COMPLETED"
- §16 element 3: "Both Confirmatory A and Confirmatory B computed — two independent series"
- §19: "No declaring CI coverage PASS without both Confirmatory A and B computed"

However, §16 element 7 does not explicitly state "per series" or "pooled." The phrase "HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination" could be read as applying to the combined confirmatory evidence or to each series separately.

### 11.4 Final classification

**Condition #7: SCIENTIFICALLY UNCERTAIN.**

The text leans toward per-series interpretation but is not conclusive. **Minimum independent adjudication required before confirmatory launch:** the independent critic or owner must confirm whether #7 requires a pass in each series separately or accepts pooled A/B evidence. This cannot be resolved without confirmatory results. Do not predict bootstrap or wild-bootstrap PASS/FAIL.

---

## 12. Corrected §16 and §20 Status Matrices

### 12.1 §16 conditions matrix

| # | Condition | Status | Evidence | Event that changes status | Authority |
|---|---|---|---|---|---|
| 1 | CI coverage computed for HAC + bootstrap + wild-bootstrap on all size-valid DGPs | NOT SATISFIED | Confirmatory A/B not executed (0/278 tasks per series) | Both series complete with all required cells computed | External auditor |
| 2 | All three CI levels within MC CI of nominal for each passing method×DGP | NOT SATISFIED | No confirmatory results exist | Confirmatory results show all passing cells within MC CI bands | External auditor |
| 3 | Both Confirmatory A (555774268) and B (2026112704) computed | NOT SATISFIED | Seeds reserved, unused; execution blocked | Both series executed and complete | Owner (separate authorizations) |
| 4 | Methods and parameters fixed BEFORE confirmatory | SATISFIED | Prereg §2 elements fixed; RC2 code pins v1.4.0-AC11 in protocol text | N/A (fixed in advance) | N/A |
| 5 | SHA-256 fixed BEFORE confirmatory | SATISFIED | SHA-256 `F79AFAF6…` recorded 2026-11-29 UTC before any confirmatory calculation | N/A (fixed in advance) | N/A |
| 6 | Independent self-audit confirms implementation correctness | NOT SATISFIED | No self-audit artifact found (exhaustive search, Section 10) | Independent self-audit report produced | Independent auditor |
| 7 | HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP | SCIENTIFICALLY UNCERTAIN | Depends on unexecuted confirmatory results | Confirmatory results + critic/owner adjudication of series interpretation | Independent critic + owner |
| 8 | Genuine failures documented as blockers with evidence | SATISFIED | Reading B documented in §4/§5; subsampling blocker in §5.2 | N/A (documented) | N/A |
| 9 | Reading B selection for AC-N12/AC-P10 recorded and honored | SATISFIED, subject to normative check | Recorded (§4, §5.3, D3); honored prospectively (`DGP_SIZE_VALID_CI` excludes AC-N12/AC-P10); OD-1 optional not mandatory | N/A (satisfied) | N/A |

**§16 overall: 4 SATISFIED (#4, #5, #8, #9), 3 NOT SATISFIED (#1, #2, #3), 1 SCIENTIFICALLY UNCERTAIN (#7), 1 NOT SATISFIED (#6). PASS not achievable until #1, #2, #3, #6 resolved and #7 determined.**

### 12.2 §20 preconditions matrix

| # | Precondition | Required | Status | Evidence | Event that changes status | Authority |
|---|---|---|---|---|---|---|
| 1 | Research Status lifted from PAUSED | Yes | NOT DONE | Status = PAUSED | Owner/governance lifts PAUSED | Owner/governance |
| 2 | `autonomous_stop.txt` addressed per governance | Yes | NOT DONE | File = `STOP` (6 bytes) | Stop file addressed per governance | Governance |
| 3 | `can_run_confirmatory = ALLOW` | Yes | NOT DONE | Gate returns BLOCK | Gate evaluates ALLOW after all preconditions | Gate (system verdict) |
| 4 | Independent critic signoff = APPROVED | Yes | PENDING | Stage 1 critic = NOT APPROVED | Independent critic produces APPROVED review | Independent critic |
| 5 | Preregistration v1.4.0-AC11 SHA-256 recorded | Yes | DONE | `F79AFAF6…` recorded 2026-11-29 UTC | N/A (recorded) | N/A |
| 6 | Canonical code RC2 designated | Yes | DONE (but remediated code = new identity) | RC2 designated per D1 | Remediated code = new identity requiring OD-2 | Owner |
| 7 | Seed allocation resolved (555774268 A / 2026112704 B) | Yes | DONE | Seeds reserved per D6 | N/A (resolved) | N/A |

**§20 overall: 3 DONE (#5, #6, #7), 3 NOT DONE (#1, #2, #3), 1 PENDING (#4). Gate cannot return ALLOW until all 7 are satisfied.**

**Current overall status: NO-GO.**

---

## 13. Corrected Recovery Graph

One dependency-ordered recovery path with no duplicate steps. OD-1 is NOT on the mandatory path (condition #9 is already SATISFIED; OD-1 is optional provenance clarity only).

| Step | Depends on | Task | Type | Responsible | Expected artifact | Completion criterion | Blocks next? |
|---|---|---|---|---|---|---|---|
| 1 | None | Owner adjudicates release authority for v1.4.0-AC11/RC2 (OD-2); designates remediated RC2 code identity if changed | Owner decision | Owner | Release authority decision; RC2 designation confirmation | Release authority established; RC2 identity confirmed | Yes |
| 2 | Step 1 | RC2 technical remediation (protocol-preserving): re-pin `confirm_A=555774268`, versions → v1.4.0-AC11, Gate `data_version`/`protocol` → v1.4.0-AC11, `critic_signoff` → None→APPROVED (only after OD-3), `critic_id` set | Technical task | OpenCode | Remediated runner source | Seed pins correct; versions correct; gate protocol correct | Yes |
| 3 | Step 2 | Regenerate source manifest (`SHA256_MANIFEST.json`) exactly once after all code modifications; compute new `_manifest_hash`; verify task manifest (278/series); serial/parallel equivalence | Technical task | OpenCode | Updated SHA256_MANIFEST.json; verification report | Manifest regenerated; task count 278; all checks pass | Yes |
| 4 | Step 3 | Independent code/protocol review by external critic; critic signoff = APPROVED (OD-3); review bound to final code hash and preregistration SHA | Independent review | Independent critic (external) | Critic review report; APPROVED signoff | Signoff = APPROVED (not self-issued; bound to reviewed artifact) | Yes |
| 5 | Steps 1–4 | Independent self-audit for §16 #6 completed against the final implementation before confirmatory execution | Independent review | Independent auditor | Self-audit report | Implementation verified against final code hash | Yes |
| 6 | Steps 1–5 | Release Lock generated against final artifact hashes (prereg SHA F79AFAF6…, source manifest new hash, task_count 278) — NOT activated | Release identity | Owner + OpenCode | Release Lock | Lock aligned to frozen prereg + final RC2 manifest | Yes |
| 7 | Step 6 | Release bundle independently verified: manifest hash, task count, seed allocation, no statistical changes | Technical + Owner | OpenCode + owner | Release bundle verification report | Bundle matches frozen prereg + final RC2 manifest | Yes |
| 8 | Steps 1–7 | Owner verifies all §20 preconditions (OD-4, OD-5, OD-6): Research Status lifted, STOP addressed, `can_run_confirmatory=ALLOW`, critic APPROVED, SHA recorded, RC2 designated, seeds resolved | Owner decision | Owner | Governance confirmation | All 7 §20 preconditions met | Yes |
| 9 | Step 8 | Real Gate evaluation (`ExperimentGate.can_run_confirmatory`) | Gate (system) | Gate | Gate verdict | `can_run_confirmatory = ALLOW` | Yes |
| 10 | Step 9 | Separate owner authorization for Confirmatory A (seed 555774268) | Owner authorization | Owner | Authorization record | Owner explicitly authorizes Series A | Yes |
| 11 | Step 10 | Confirmatory A execution (278 tasks, seed 555774268) | A execution | System (after gate ALLOW) | Checkpoint files, per-DGP results | 278 tasks computed; seed consumed | Yes |
| 12 | Step 11 | Separate owner authorization for Confirmatory B (seed 2026112704) | Owner authorization | Owner | Authorization record | Owner explicitly authorizes Series B | Yes |
| 13 | Step 12 | Confirmatory B execution (278 tasks, seed 2026112704) | B execution | System (after gate ALLOW) | Checkpoint files, per-DGP results | 278 tasks computed; seed consumed | Yes |
| 14 | Steps 11–13 | Final independent §16 adjudication against confirmatory results | Technical + Critic | OpenCode + critic | Condition verification report | All conditions assessed against confirmatory results | Yes |
| 15 | Step 14 | Final independent audit (external reviewer); AC-11 COMPLETED only if all 9 §16 conditions satisfied | Final adjudication | External auditor | Final audit report | AC-11 COMPLETED or FAIL | No (terminal) |

### Notes on the graph

- **OD-1 is NOT on the mandatory path.** It is omitted as a mandatory step because condition #9 is already SATISFIED and OD-1's only role is optional provenance clarity.
- **`critic_signoff → None→APPROVED` is NOT expressed as a code edit.** It is expressed as a genuine review-record workflow: external critic creates a real APPROVED review in the registry; registry stores it; runner supplies matching `critic_signoff="APPROVED"` and `critic_id` as Gate arguments.
- **Release Lock is created only after final code and manifest identities are fixed** (step 6, after step 3's manifest regeneration). No Release Lock is generated against a manifest that may subsequently change.
- **No confirmatory execution without Gate ALLOW** (step 9 is a hard gate before steps 10–13).

---

## 14. Updated Owner Decision List

| ID | Source requirement | Exact question to owner | Permissible options | Consequences | Blocks next stage? | OpenCode can execute without decision? |
|---|---|---|---|---|---|---|
| OD-1 | §16 el.9; §4; §5.3 | Document Validation A/B `ci_coverage` for AC-N12/AC-P10 as pre-Reading-B deviation (historical, non-confirmatory, non-creditable) | (a) Document as deviation; (b) decline | (a) #9 remains SATISFIED with provenance clarity; (b) ambiguity remains in artifact record | No (optional provenance clarity) | NO — owner only |
| OD-2 | §20; Trust Root U6 | Establish release authority for v1.4.0-AC11/RC2; align release lock to source manifest (new hash after remediation), prereg `F79AFAF6…`, task_count 278; designate remediated RC2 as new code identity if changed | (a) Align and establish; (b) decline | (a) Enables confirmatory path; (b) path remains blocked | Yes — release authority | NO — owner only |
| OD-3 | §20 row 4 | Appoint independent critic and accept signoff = APPROVED before confirmatory | (a) Appoint + accept; (b) not yet | (a) Required for `can_run_confirmatory=ALLOW`; (b) blocks | Yes | NO — external critic |
| OD-4 | §20 row 1 | Lift Research Status from PAUSED | (a) Lift; (b) keep PAUSED | (a) Required; (b) blocks | Yes | NO — owner/governance |
| OD-5 | §20 row 2 | Address `autonomous_stop.txt = STOP` per governance | (a) Address; (b) keep STOP | (a) Required; (b) `enforce_stop` halts execution | Yes | NO — owner/governance |
| OD-6 | §20 row 3 | Authorize `can_run_confirmatory = ALLOW` after all preconditions met | (a) ALLOW; (b) NOT ALLOW | (a) Gate passes; (b) BLOCK | Yes | NO — gate result after preconditions |
| OD-7 | Multiple Testing Open Decision §6 | Select S-01 mode (descriptive-only / claim-bearing TOST+FWER / simultaneous bands) | (a) Descriptive-only; (b) claim-bearing TOST+FWER; (c) simultaneous bands | (a) No validity claim; (b)/(c) changes acceptance criterion → requires prereg amendment | Yes (if claim-bearing) | NO — owner + methodologist |
| OD-8 | Same doc §6 | Select equivalence margin δ (if TOST+FWER) | (a) Pre-register δ value; (b) not select | (a) Changes acceptance criterion → new prereg version; (b) descriptive-only | Yes (if claim-bearing) | NO — owner + statistical expert |
| OD-9 | Same doc §6 | Establish claim-bearing family F composition + family_size | (a) Define F; (b) not establish | (a) Changes acceptance criterion; (b) descriptive-only | Yes (if claim-bearing) | NO — owner + methodologist |
| OD-10 | M-3/G-3 | Obtain external trusted timestamp (RFC3161 TSA / OpenTimestamps) on preregistration SHA-256 | (a) Obtain timestamp; (b) documented waiver | (a) Strengthens provenance; (b) less evidence | No (not in §20 literally) | NO — owner / external TSA |
| OD-11 | Trust Root E.1–E.11 | Deploy trust-root architecture | (a) Deploy; (b) defer | (a) Required for trusted execution path; (b) statistical route possible without it | No (not §20 literal) | NO — owner |

**Decisions already made (not OpenCode's role):** D1 (RC2 canonical) DONE — but remediated RC2 would be a new identity requiring OD-2; D2 (v1.4.0-AC11 preregistration) DONE; D3 (Reading B adopted) DONE; D4 (12-method set) DONE; D5 (documented blockers) DONE; D6 (seed allocation 555774268 / 2026112704) DONE.

---

## 15. Full Evidence Index

| # | Evidence | Path | SHA-256 / Key | What it confirms |
|---|---|---|---|---|
| E1 | Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | §4 Reading B (line 131); §5.1 classifications (lines 147–152); §5.3 (line 162); §6 matrix (line 175); §7 phases (lines 181–186); §10 multiple testing (lines 211–215); §11 seeds (lines 221–246); §13 checkpoint (lines 255–263); §14 SHA fixation (lines 266–272); §16 conditions (lines 285–309); §19 prohibited (lines 345–358); §20 preconditions (lines 362–372). Document ends at §20, line 376. No §21 exists. |
| E2 | Preregistration SHA record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_SHA256.txt` | `F79AFAF6…` on line 10; file SHA-256 `34EB3E4C6C43EF0BED1053875AF7BE9EE5DAD0C53A5F6E7E183E22E195F7F419` | Date fixed: 2026-11-29 (UTC); SHA recorded before confirmatory; bound to RC2 manifest `28913cf6…`; RC2 ZIP SHA-256 `80b6f12b…` |
| E3 | RC2 serial runner | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` | Lines 2 (v1.1.1-AC11 docstring), 126 (confirm_A=2026112703 WRONG), 127 (confirm_B=2026112704 ✓), 145–146 (versions wrong), 237–550 (DGP_SIZE_VALID_CI, 278/series), 66–67 (imports provenance from parallel runner), 903–904 (provenance called on first execution), 932–933 (provenance called on resume), 1148 (data_version v1.3.0-AC11 WRONG), 1154 (protocol v1.3.0 WRONG), 1156 (critic_signoff=None WRONG), 1157 (critic_id=None WRONG) | RC2 non-conformance to frozen v1.4.0-AC11; 278 tasks per series; provenance binding to v1.3.0 |
| E4 | RC2 source manifest | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json` | Line 2: `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`; lines 3–10: 8 module hashes | RC2 code manifest hash; 8 files; independently verified reproducible |
| E5 | RC2 shared orchestration | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/ac11_runner_common.py` | Lines 49 (TASK_IDENTITY_FIELDS 4-tuple), 617 (`source_content_hash_files`), 118 (`build_full_compute_list`), 139–149 (MANDATORY_CHECKPOINT_FIELDS), 180–261 (`validate_checkpoint_provenance` calls `source_content_hash_manifest()` and `source_content_hash_preregistration()`) | Canonical task identity; fail-closed checkpoint; provenance validation |
| E6 | RC2 parallel runner | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory_parallel.py` | Lines 2 (v1.3.0-AC11-parallel-r1 docstring), 123–160 (CONFIG: confirm_A=2026112703 WRONG, code_version v1.3.0-AC11-parallel-rc1 WRONG), 198 (`_file_content_hash`), 268–315 (`source_content_hash_manifest`), 318–331 (`source_content_hash_preregistration` → v1.3.0 file), 334–378 (`source_content_hash_full`), 421–731 (DGP_SIZE_VALID_CI identical to serial, 278/series), 1048–1049 (worker provenance), 1294–1295 (merge validation provenance), 1579–1580 (main provenance), 1896 (data_version v1.3.0-AC11 WRONG), 1902 (protocol v1.3.0 WRONG), 1904–1905 (critic_signoff=None, critic_id=None WRONG) | Parallel runner identical DGP_SIZE_VALID_CI; same non-conformances; provenance binding to v1.3.0; block ends at line 731 |
| E7 | Legacy manifest helper | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/make_manifest.py` | Lines 5–12 (6 files, different from authoritative 8); lines 23–28 (`_manifest_hash` formation algorithm); line 13 (different target directory) | Legacy helper, NOT canonical runtime; correctly excluded |
| E8 | Experiment Gate | `02_SOURCE_CODE/gate/experiment_gate.py` | Lines 486–728 (`can_run_confirmatory`), lines 563–580 (critic check: `bool(approved) and (critic_signoff == "APPROVED") and bool(critic_id) and (critic_id in approved_critic_ids)`), lines 584–594 (data_version match), lines 596–606 (params match), lines 615–620 (protocol: non-empty only), lines 622–629 (data source) | Gate would BLOCK under current state; no hardcoded-APPROVED bypass; no code-hash or prereg-SHA binding; protocol check is non-empty only |
| E9 | Hypothesis Registry | `02_SOURCE_CODE/hypothesis_registry.py` | Lines 34–57 (REGISTRY_FIELDS incl. `independent_reviews`, `data_version`, `pre_registered_params`), lines 145–226 (`register_hypothesis`), lines 228–237 (`get_hypothesis`), lines 256–319 (`update_status` with `review` param), lines 364–390 (`add_review`: critic_id, verdict, comment, at) | `independent_reviews` schema; review storage and retrieval; append-only immutability |
| E10 | Top-level source manifest | `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` | `_manifest_hash = e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b`; 9 files including `hypothesis_registry.py`; different per-file hashes from RC2 manifest | Separate manifest from RC2; does NOT match RC2 `28913cf6…`; D7's "match" claim not supported by bytes |
| E11 | Release Lock | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK.json` | `code_version: v1.4.1-rc3`; `protocol_version: v1.4.1-RC3-DRAFT`; `preregistration.filename: AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md`; `preregistration.sha256: 92ce9ada…`; `source_manifest.sha256: e86c052e…`; `task_count: 278` | No lock aligns with frozen v1.4.0-AC11/RC2; binds to v1.4.1-RC3-DRAFT |
| E12 | STOP file | `D:\ft_userdata\user_data\autonomous_stop.txt` | Content `STOP`, 6 bytes | STOP enforced; `enforce_stop` raises `StopEnforced` |
| E13 | Independent critic Stage 1 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | NOT APPROVED; DRAFT target (not v1.4.0-AC11); SHA-256 identity verification FAILED | Critic signoff pending; review target not v1.4.0-AC11; identity not verified |
| E14 | Owner decisions log | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_OWNER_DECISIONS_LOG.md` | D1–D9 entries; D3 Reading B adopted; D7 SHA-256; D9 critic signoff PENDING; governance preconditions summary lines 188–201 | Owner decisions recorded; critic PENDING; Research Status PAUSED; can_run_confirmatory NOT ALLOW |
| E15 | Manifest gate test | `06_TESTS/test_manifest_gate.py` | Lines 29–55 (`test_manifest_matches_actual_files`: manifest matches actual files, `_manifest_hash` recomputed excluding itself); lines 77–107 (`test_source_hash_includes_runner_common`); lines 110–132 (`test_source_hash_detects_runner_common_change`); lines 172–203 (`test_experiment_gate_blocks_without_approval`); CODE_DIR = `02_SOURCE_CODE/` (manifest not found there) | Tests verify manifest consistency and gate blocking; tests reference `02_SOURCE_CODE/` which lacks `SHA256_MANIFEST.json` |
| E16 | Provenance test | `06_TESTS/test_provenance.py` | Lines 129–140 (`test_preregistration_sha_pinned`: expects `F79AFAF6…` in CONFIG); lines 146–154 (`test_preregistration_filename_v1_4`: expects v1.4.0 filename); lines 160–166 (`test_data_version_v1_4`: expects v1.4.0-AC11); lines 172–178 (`test_multiplicity_none`: expects `"none"`); lines 202–213 (`test_release_lock_verifies_ok`: uses v1.4.1-rc3, RC3 draft prereg) | CONFIG does NOT contain preregistration fields (verified absent); tests would fail against actual code |
| E17 | Git commit identity | `D:\ft_userdata\GITHUB_CLONE` commit `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` | Parent chain verified; current `origin/main` HEAD | Stage 13 commit; local clone matches remote |

---

## 16. Explicit Read-Only Compliance Confirmation

**Confirmed read-only compliance:**

1. No Confirmatory A/B executed; seeds `555774268` and `2026112704` NOT consumed; no replacement seeds generated.
2. Protected Holdout not opened; Phase G not accessed.
3. `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes).
4. No code edited, created, or modified in `rc2_canonical_code/`, `02_SOURCE_CODE/`, or any other code directory.
5. No Release Lock created, activated, or modified.
6. No Research Status changed; `can_run_confirmatory` not changed.
7. No `critic_signoff` or `critic_id` changed in any runner.
8. No manifest generated, regenerated, or modified.
9. No statistical methods, acceptance criteria, DGP inventory, or thresholds changed.
10. No owner decisions OD-1 through OD-11 made or adjudicated.
11. No confirmatory seeds generated or consumed.
12. No development or confirmatory simulations executed.
13. Stage 8–13 documents NOT edited.
14. Frozen preregistration v1.4.0-AC11 NOT edited.
15. This Stage 14 document is the only new artifact created (separate from Stage 8–13).

---

**End of Stage 14 report.** Original AC-11 PASS under frozen v1.4.0-AC11 remains the objective. No PASS manufactured; no acceptance criteria altered.
