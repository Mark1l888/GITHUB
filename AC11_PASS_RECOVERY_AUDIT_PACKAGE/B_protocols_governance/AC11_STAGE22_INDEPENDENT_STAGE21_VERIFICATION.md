# AC-11 Stage 22 — Independent Stage 21 Verification Report

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Stage:** 22 (Independent Verification of Stage 21 Remediation)  
**Mode:** READ-ONLY — no source code, governance state, or manifest modified  
**Date:** 2026-12-03  
**Auditor:** Independent technical auditor (Stage 22)  
**Classification:** VERIFIED / PARTIALLY VERIFIED / NOT VERIFIED — see §11

---

## 1. Verification Scope and Exact Source Paths

This audit independently verifies the Stage 21 A-P remediation claim against raw local bytes. No Stage 21 report, self-review, or PASS statement was treated as proof.

### 1.1 Canonical T1 (RC2)

`D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`

Eight files:

| # | Relative path |
|---|---|
| 1 | `ac11_runner_common.py` |
| 2 | `dev_tasks.py` |
| 3 | `dgp_ac.py` |
| 4 | `run_ac11_confirmatory.py` |
| 5 | `run_ac11_confirmatory_parallel.py` |
| 6 | `run_main_wrapper.py` |
| 7 | `stats_ac.py` |
| 8 | `stats_ac_ci.py` |

Frozen eight-file manifest aggregate SHA-256:
`28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`

### 1.2 Stage 21 Working Copy

`D:\ft_userdata\AC11_STAGE21_WORK\code\`

Same eight files, same relative paths.

### 1.3 Frozen Preregistration

`D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md`

Frozen SHA-256: `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`

Independently verified: actual SHA-256 of the local file = `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` — MATCH.

### 1.4 Stage 21 Report — NOT FOUND LOCALLY

The published Stage 21 report at
`AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE21_BOUNDED_PROTOCOL_CONFORMANCE_REMEDIATION_REPORT.md`

was searched for across the entire `D:\ft_userdata` filesystem. It does NOT exist at the specified path, nor was any file matching `*STAGE21*REMEDIATION_REPORT*` found anywhere on the local filesystem. The report is referenced by the task but is not available for local byte-level verification. Its GitHub blob SHA and content SHA-256 could not be independently computed from local bytes.

Stage 21 commit referenced: `21926bef747fc39d5bd78b0c12e8a31abcf4c08c`
Stage 20 parent referenced: `6cdd5bfcd6afa9cc6b3954985738598b16d07d9d`

No `.git` directory exists under `D:\ft_userdata`, so Git history verification is not possible from the local filesystem.

---

## 2. Independently Computed SHA-256 Table

Hashing method: **PowerShell `Get-FileHash -Algorithm SHA256`** on raw file bytes. No line-ending normalization was applied (the frozen manifest does not require it). Each hash is exactly 64 hexadecimal characters.

| # | Relative path | T1 SHA-256 | Working-copy SHA-256 | 64 hex chars? | File changed? | T1 hash matches frozen manifest? |
|---|---|---|---|---|---|---|
| 1 | `ac11_runner_common.py` | `DF4CA44CD03B13CDF6060959B3F0616971725BA29FA855F1E1EDBB9716197DA2` | `DF4CA44CD03B13CDF6060959B3F0616971725BA29FA855F1E1EDBB9716197DA2` | Yes | No | Yes |
| 2 | `dev_tasks.py` | `0088CE796F4B4F25E054A6F2A92EE63CFA922B7AAA3405ABDE47EE3DD2E56A47` | `0088CE796F4B4F25E054A6F2A92EE63CFA922B7AAA3405ABDE47EE3DD2E56A47` | Yes | No | Yes |
| 3 | `dgp_ac.py` | `DD2AA58C279E5A5FB6C7F8C85F8513361A8F642C3D3B473340B47698D0644E82` | `DD2AA58C279E5A5FB6C7F8C85F8513361A8F642C3D3B473340B47698D0644E82` | Yes | No | Yes |
| 4 | `run_ac11_confirmatory.py` | `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` | `ECE7F8DE9F306666FC2CCFDB2DE371C45206DE9287B02A21663D56DE70BF1820` | Yes | **Yes** | Yes |
| 5 | `run_ac11_confirmatory_parallel.py` | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | `328075E2EDDB47C09E7DB8E58AD381BAA9B0D1824504E9AE98E5F6F8FD074089` | Yes | **Yes** | Yes |
| 6 | `run_main_wrapper.py` | `52D234BE034C2B639C5CDF941F3E6058B0A6C2C5DC17AEB04E6B8D22872C8345` | `C0D9A600C61AB6C77CA21EB5CA4C7E938ACA1EF8DC5BB1F929DBE558628D2E8C` | Yes | **Yes** | Yes |
| 7 | `stats_ac.py` | `F04913420CF597217C52A53ECAB2780C296D9304D3E9CDD827A0FCFB1EC1DACE` | `F04913420CF597217C52A53ECAB2780C296D9304D3E9CDD827A0FCFB1EC1DACE` | Yes | No | Yes |
| 8 | `stats_ac_ci.py` | `C2840C370518109C43D58E69A2AC214D32C8469E58C9DBD9AE82C8C0E6C2436E` | `C2840C370518109C43D58E69A2AC214D32C8469E58C9DBD9AE82C8C0E6C2436E` | Yes | No | Yes |

All hashes are exactly 64 hexadecimal characters. All T1 hashes match the frozen `SHA256_MANIFEST.json`.

---

## 3. Exact Changed-File Inventory

**Three files changed** between T1 and the Stage 21 working copy:

1. `run_ac11_confirmatory.py` — T1: `F9601335…`, WC: `ECE7F8DE…`
2. `run_ac11_confirmatory_parallel.py` — T1: `88E1D4F4…`, WC: `328075E2…`
3. `run_main_wrapper.py` — T1: `52D234BE…`, WC: `C0D9A600…`

**Five files unchanged:** `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `stats_ac.py`, `stats_ac_ci.py`.

**Verification of Stage 21's claim:** Stage 21 claims exactly three files changed: `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`. This claim is **CONFIRMED** by independent byte-level hashing. No additional file changed.

---

## 4. Complete Actual Unified Diff

The complete reproducible unified diffs between T1 and the Stage 21 working copy are below. No ellipses, omitted fragments, or hand-written approximations.

### 4.1 `run_ac11_confirmatory.py`

```
--- a/run_ac11_confirmatory.py (T1)
+++ b/run_ac11_confirmatory.py (Stage 21 working copy)
@@ -5,7 +5,7 @@
   Computes empirical CI coverage using STUDENTIZED bootstrap-t CI
   (per v1.1.1-AC11 preregistration) on size-valid DGPs with constant β₁.

   Two independent confirmation series:

-  Confirmatory A: seed 2026112703
+  Confirmatory A: seed 555774268

    Confirmatory B: seed 2026112704

@@ -113,7 +113,7 @@
 # Configuration (v1.1.1-AC11 preregistration)

 # ---------------------------------------------------------------------------

 CONFIG = {

-    "phase": "AC-11 CI-only confirmatory validation (v1.1.1-AC11)",
+    "phase": "AC-11 CI-only confirmatory validation (v1.4.0-AC11)",

     "n_rep": 10000,

@@ -123,7 +123,7 @@
     "ci_levels": [0.90, 0.95, 0.99],
     "batch_size": 10,         # Reduced from 25 for memory efficiency (Mammen distribution creates large arrays)
     "seeds": {

-        "confirm_A": 2026112703,
+        "confirm_A": 555774268,

         "confirm_B": 2026112704,

@@ -142,8 +142,8 @@
     "hac_methods": ["hac_fixed_lag", "hac_andrews", "hac_prewhiten"],

     # Output directory
     "output_dir": os.path.join(STAGING_ROOT, "results"),

-    "code_version": "v1.3.0-AC11-rc1",
-    "schema_version": "v1.3.0-AC11-rc2",
+    "code_version": "v1.4.0-AC11-rc2",
+    "schema_version": "v1.4.0-AC11-rc2",

 }

@@ -1145,13 +1145,13 @@
     gate = ExperimentGate()

     verdict = gate.can_run_confirmatory(

         hypothesis_id="AC-11-CI-COVERAGE",

-        data_version="v1.3.0-AC11",
+        data_version="v1.4.0-AC11",

         params={"n_rep": 10000, "n": 300, "alpha": 0.05,

                 "block_len": 11, "subsample_b": 6,

                 "ci_methods": list(CONFIG["ci_methods"]),

                 "hac_methods": list(CONFIG["hac_methods"])},

         data_source="synthetic",

-        protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md",
+        protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",

         metrics={"primary_metric": "ci_coverage"},
```

### 4.2 `run_ac11_confirmatory_parallel.py`

```
--- a/run_ac11_confirmatory_parallel.py (T1)
+++ b/run_ac11_confirmatory_parallel.py (Stage 21 working copy)
@@ -121,7 +121,7 @@
 # Configuration (v1.3.0-AC11, b=6 corrected)

 # ---------------------------------------------------------------------------

 CONFIG = {

-    "phase": "AC-11 CI-only confirmatory validation (parallel, v1.3.0-AC11-parallel-r1)",
+    "phase": "AC-11 CI-only confirmatory validation (parallel, v1.4.0-AC11)",

     "n_rep": 10000,

@@ -130,7 +130,8 @@
     "subsample_b": 6,  # CORRECTED: floor(300^(1/3)) = 6 per v1.3.0-AC11 §2 element 8
     "ci_levels": [0.90, 0.95, 0.99],
     "batch_size": 10,

-    # Development seed only — NOT confirmatory seeds 2026112703/2026112704
+    # Development seed only — dev_seed (2026112701) is never a confirmatory
+    # seed; confirmatory seeds are confirm_A=555774268, confirm_B=2026112704.

     "dev_seed": 2026112701,

@@ -146,11 +147,11 @@
     "hac_methods": ["hac_fixed_lag", "hac_andrews", "hac_prewhiten"],
     "output_dir": os.path.join(STAGING_ROOT, "results"),
     "parallel_workers": 4,

-    "code_version": "v1.3.0-AC11-parallel-rc1",
-    "schema_version": "v1.3.0-AC11-parallel-rc2",
+    "code_version": "v1.4.0-AC11-rc2",
+    "schema_version": "v1.4.0-AC11-rc2",

     # Confirmatory series seeds (preregistration). dev_seed is NOT a confirmatory seed.
     "seeds": {

-        "confirm_A": 2026112703,
+        "confirm_A": 555774268,

         "confirm_B": 2026112704,

@@ -322,8 +323,21 @@
     Computed dynamically from the preregistration file — NOT hardcoded

     (HYD-03). FAIL-CLOSED: raises FileNotFoundError if the file is missing.

     """

-    # Locate preregistration v1.3.0-AC11 in the staging workspace.
-    prereg_path = os.path.join(STAGING_WORKSPACE, "AC11_PREREGISTRATION_V1_3_0_AC11.md")

+    # Locate frozen preregistration v1.4.0-AC11 (candidate locations, first existing wins).
+    _prereg_candidates = [

+        os.path.join(STAGING_WORKSPACE, "AC11_PREREGISTRATION_V1_4_0_AC11.md"),

+        r"D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md",

+    ]
+    prereg_path = None
+    for _candidate in _prereg_candidates:

+        if os.path.exists(_candidate):

+            prereg_path = _candidate

+            break
+    if prereg_path is None:

+        raise FileNotFoundError(

+            "source_content_hash_preregistration: frozen preregistration v1.4.0-AC11 "

+            "not found in any candidate location: " + "; ".join(_prereg_candidates)

+        )

     if not os.path.exists(prereg_path):

         raise FileNotFoundError(

             f"source_content_hash_preregistration: preregistration file missing: {prereg_path}"

@@ -1807,9 +1821,9 @@

     Resolve the base seed for a CONFIRMATORY run.


-    Per preregistration v1.3.0-AC11 §6 and §13, confirmatory series seeds
-    come EXCLUSIVELY from CONFIG["seeds"][series]:
-      confirm_A = 2026112703, confirm_B = 2026112704.

+    Per frozen preregistration v1.4.0-AC11 §2 element 14 and §13,
+    confirmatory series seeds come EXCLUSIVELY from CONFIG["seeds"][series]:
+      confirm_A = 555774268, confirm_B = 2026112704.

     dev_seed (2026112701) is NEVER a confirmatory seed.

@@ -1893,13 +1907,13 @@
         gate = ExperimentGate()

         verdict = gate.can_run_confirmatory(

             hypothesis_id="AC-11-CI-COVERAGE",

-            data_version="v1.3.0-AC11",
+            data_version="v1.4.0-AC11",

             params={"n_rep": 10000, "n": 300, "alpha": 0.05,

                     "block_len": 11, "subsample_b": 6,

                     "ci_methods": list(CONFIG["ci_methods"]),

                     "hac_methods": list(CONFIG["hac_methods"])},

             data_source="synthetic",

-            protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md",
+            protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",

             metrics={"primary_metric": "ci_coverage"},
```

### 4.3 `run_main_wrapper.py`

```
--- a/run_main_wrapper.py (T1)
+++ b/run_main_wrapper.py (Stage 21 working copy)
@@ -1,6 +1,8 @@
 """Wrapper to run run_ac11_confirmatory.main()."""

 import sys

-sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')

-sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')

+import os

+# Add the directory containing this wrapper (the canonical RC2 code dir) so the
+# staged runner is imported from this tree, not from an external workspace.
+sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

 import run_ac11_confirmatory

 run_ac11_confirmatory.main()
```

---

## 5. P-1 Through P-10 Audit Matrix

| P-ID | Claim | Status | Evidence |
|------|-------|--------|----------|
| P-1 | Version pins corrected in both runners | COMPLETE | `code_version` and `schema_version` updated from `v1.3.0-AC11-rc1`/`v1.3.0-AC11-rc2` (serial) and `v1.3.0-AC11-parallel-rc1`/`v1.3.0-AC11-parallel-rc2` (parallel) to `v1.4.0-AC11-rc2`/`v1.4.0-AC11-rc2` in both runners. `phase` field updated from `(v1.1.1-AC11)` / `(parallel, v1.3.0-AC11-parallel-r1)` to `(v1.4.0-AC11)` / `(parallel, v1.4.0-AC11)`. |
| P-2 | Confirmatory seeds: A=555774268, B=2026112704, 2026112703 consumed | COMPLETE | `CONFIG["seeds"]["confirm_A"]` changed from `2026112703` to `555774268` in both runners. `confirm_B` remains `2026112704`. Docstrings updated accordingly. Seed `2026112703` no longer appears as an active confirm_A value. |
| P-3 | Gate `protocol` = `AC11_PREREGISTRATION_V1_4_0_AC11.md` | COMPLETE | Both runner Gate call sites updated from `AC11_PREREGISTRATION_V1_3_0_AC11.md` to `AC11_PREREGISTRATION_V1_4_0_AC11.md`. Static verification only; Gate not invoked. |
| P-4 | `source_content_hash_preregistration()` enforces frozen SHA-256 | **PARTIALLY COMPLETE** | Function updated to use candidate paths with V1.4.0 filename, but does NOT compare computed hash against frozen `F79AFAF6…`. No fail-closed on content mismatch. First-existing-wins means an incorrect first candidate blocks the correct file. Hard-coded local path reduces portability. Caller does not check returned hash against frozen value before computation/checkpoint resume. |
| P-5 | Gate `data_version` = `v1.4.0-AC11` | COMPLETE | Both runner Gate call sites updated from `data_version="v1.3.0-AC11"` to `data_version="v1.4.0-AC11"`. Static verification only; Gate not invoked. |
| P-6 | Wrapper resolves runner from `__file__` | COMPLETE | `run_main_wrapper.py` now uses `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))` instead of hardcoded external paths. However, `AC2025_CODE` remains hardcoded in both runners and is inserted into `sys.path` before `CODE_DIR` (then `CODE_DIR` is inserted at position 0, so CODE_DIR ends up first). `stats_ac.py` is imported from `AC2025_CODE` (not the staging tree), which was also true in T1. |
| P-7 | Gate/Registry wiring — static state confirmed | **NOT COMPLETE (deferred)** | Static analysis shows Gate call sites reference correct protocol/data_version. OD-D remains deferred. No actual Gate verdict claimed — cannot be claimed without separately authorized evaluation. `can_run_confirmatory = NOT ALLOW` per Owner Decisions Log. |
| P-8 | Serial/parallel version pin parity | COMPLETE (consequence of P-1) | Both runners now have `code_version: "v1.4.0-AC11-rc2"` and `schema_version: "v1.4.0-AC11-rc2"` — they match. P-8 is not an independent defect; it is a direct consequence of the P-1 version pin correction applied to both runners. Counting P-1 and P-8 separately would double-count the same underlying source correction. |
| P-9 | Runtime provenance closure — manifest coverage | **NOT COMPLETE** | `source_content_hash_manifest()` covers: `ac11_runner_common`, `dgp_ac`, `stats_ac_ci`, `stats_ac`, `dev_tasks`, `run_ac11_confirmatory_parallel`, and conditionally `run_ac11_confirmatory`. NOT covered: `run_main_wrapper.py`, Experiment Gate module, Registry, Registry data store. P-9 is explicitly deferred (OD-D, A-M, A-G). |
| P-10 | Legacy `source_hash()` — diagnostic only | **VERIFIED (no fix needed)** | `source_hash()` exists only in the parallel runner. Called once at `print(f"Source hash: {source_hash()[:16]}...")` — purely diagnostic output. Does NOT influence validation, checkpointing, or any execution decision. Not called in serial runner. |

### P-8 Counting Methodology

P-8 (serial/parallel equality of version pins) is **not an independent defect** from P-1. Both `code_version` and `schema_version` were updated in both runners as part of the same version pin correction. The diff shows the exact same change pattern (rc1→rc2, parallel-rc1→rc2) in both files. Counting P-1 and P-8 as two separate corrected defects would double-count one correction. P-8 is a *verification property* (parity between runners) that is satisfied as a consequence of P-1 being correctly applied to both runners.

---

## 6. P-4 Enforcement Analysis

### 6.1 `source_content_hash_preregistration()` Implementation (Working Copy)

```python
def source_content_hash_preregistration():
    _prereg_candidates = [
        os.path.join(STAGING_WORKSPACE, "AC11_PREREGISTRATION_V1_4_0_AC11.md"),
        r"D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md",
    ]
    prereg_path = None
    for _candidate in _prereg_candidates:
        if os.path.exists(_candidate):
            prereg_path = _candidate
            break
    if prereg_path is None:
        raise FileNotFoundError(...)
    if not os.path.exists(prereg_path):
        raise FileNotFoundError(...)
    return _file_content_hash(prereg_path)
```

### 6.2 P-4 Determination Questions

| # | Question | Answer |
|---|----------|--------|
| 1 | Which candidate path has priority? | First candidate: `STAGING_WORKSPACE/AC11_PREREGISTRATION_V1_4_0_AC11.md`. First existing file wins; iteration stops at first match. |
| 2 | Is the selected file verified against frozen SHA-256? | **No.** The function only computes `_file_content_hash(prereg_path)` and returns it. It does NOT compare against `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`. |
| 3 | Can a different/modified preregistration be accepted? | **Yes.** If the first candidate exists with any content, it is used. No content validation occurs. |
| 4 | Does an existing incorrect first candidate prevent selection of the correct frozen file? | **Yes.** First-existing-wins means if the staging-workspace copy exists but has wrong content, the audit-package copy is never checked. |
| 5 | Does the function fail closed when the expected file is missing or content is wrong? | **Partially.** Fails closed (FileNotFoundError) when NO candidate exists. Does NOT fail closed when a candidate exists but has wrong content — the wrong content is silently accepted. |
| 6 | Is behavior portable to the authorized execution environment? | **No.** The second candidate is a hard-coded local path `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\...` which is environment-specific. |
| 7 | Does the caller check the returned hash against the frozen value before computation/checkpoint resume? | **No.** The caller computes `prereg_hash = source_content_hash_preregistration()` and stores it in the checkpoint envelope, but never compares it against `F79AFAF6…` before computation or checkpoint resume. |

### 6.3 P-4 Classification: PARTIALLY COMPLETE

The function was updated to reference the correct preregistration filename (V1.4.0-AC11) and uses fail-closed behavior when the file is entirely missing. However, it does **not** enforce the frozen SHA-256, does **not** reject a modified preregistration, and the caller does **not** verify the returned hash against the frozen value. A one-time observation that the function returned `F79AFAF6…` is not sufficient proof of enforcement.

---

## 7. Serial/Parallel Static Parity Findings

| Element | Serial (T1) | Serial (WC) | Parallel (T1) | Parallel (WC) | Match? |
|---------|-------------|-------------|---------------|---------------|--------|
| `ci_methods` | 9 bootstrap/wild/subsampling | Same | 9 bootstrap/wild/subsampling | Same | Yes |
| `hac_methods` | hac_fixed_lag, hac_andrews, hac_prewhiten | Same | hac_fixed_lag, hac_andrews, hac_prewhiten | Same | Yes |
| `n_rep` | 10000 | Same | 10000 | Same | Yes |
| `n` | 300 | Same | 300 | Same | Yes |
| `block_len` | 11 | Same | 11 | Same | Yes |
| `subsample_b` | 6 | Same | 6 | Same | Yes |
| `ci_levels` | [0.90, 0.95, 0.99] | Same | [0.90, 0.95, 0.99] | Same | Yes |
| `n_bootstrap` | 2000 | Same | 2000 | Same | Yes |
| DGP inventory | 22 entries (12 negative + 10 positive, AC-N12/P10 omitted) | Same | Same | Same | Yes |
| Size-validity map | Same DGP_SIZE_VALID_CI | Same | Same DGP_SIZE_VALID_CI | Same | Yes |
| Seed derivation | comp_seed = (series_seed × 1000003 + dtag × 1000 + mtag) mod (2³¹−1) | Same | Same | Same | Yes |
| Output/checkpoint schema | provenance envelope with source_content_hash, prereg_hash, task_manifest_hash, configuration_hash | Same | Same provenance envelope | Same | Yes |
| Version fields (code_version) | v1.3.0-AC11-rc1 | v1.4.0-AC11-rc2 | v1.3.0-AC11-parallel-rc1 | v1.4.0-AC11-rc2 | Yes (both updated to rc2) |
| Version fields (schema_version) | v1.3.0-AC11-rc2 | v1.4.0-AC11-rc2 | v1.3.0-AC11-parallel-rc2 | v1.4.0-AC11-rc2 | Yes (both updated to rc2) |
| Shared statistical imports | stats_ac_ci, stats_ac | Same | stats_ac_ci, stats_ac | Same | Yes |

**Static parity finding:** Serial and parallel runners are statically consistent on all statistical parameters, DGP inventory, seed derivation, and output schema. The only version-field differences between serial and parallel in T1 (rc1 vs parallel-rc1) were resolved by both being updated to rc2 in the working copy.

**Important caveat:** Static parity does NOT constitute numerical equivalence. The numerical-equivalence benchmark (exact float match, rtol=1e-12, atol=1e-15 per §15) remains unexecuted.

---

## 8. Corrections to Stage 21 Evidence

### 8.1 Defect Count Correction

Stage 21 report claims: "8 of 10 defects corrected." Its list names P-1, P-2, P-3, P-4, P-5, P-6, and P-8 — **seven unique P-IDs**, not eight.

P-4 is described as "partially corrected" in the narrative but its table marks it as "corrected."

**Correct defect count and status:**

| P-ID | Corrected? | Status | Notes |
|------|------------|--------|-------|
| P-1 | Yes | COMPLETE | Version pins updated in both runners |
| P-2 | Yes | COMPLETE | Seeds updated: confirm_A=555774268, confirm_B=2026112704 |
| P-3 | Yes | COMPLETE | Gate protocol=V1_4_0 |
| P-4 | **Partially** | PARTIALLY COMPLETE | No frozen SHA-256 enforcement |
| P-5 | Yes | COMPLETE | Gate data_version=v1.4.0-AC11 |
| P-6 | Yes | COMPLETE | Wrapper uses `__file__` |
| P-7 | No | NOT COMPLETE (deferred) | OD-D deferred; no Gate verdict claimed |
| P-8 | Yes | COMPLETE (consequence of P-1) | Not an independent defect |
| P-9 | No | NOT COMPLETE (deferred) | Wrapper/Gate/Registry not in provenance hash |
| P-10 | N/A | VERIFIED (no fix needed) | Diagnostic-only, confirmed correct |

**Correct count:** 7 unique P-IDs were addressed (P-1, P-2, P-3, P-4, P-5, P-6, P-8). Of these, P-4 is PARTIALLY COMPLETE, not fully corrected. P-7 and P-9 were NOT addressed (explicitly deferred). P-10 required no fix.

Stage 21's claim of "8 of 10 corrected" is **incorrect**: it double-counts (P-8 is not independent from P-1), overstates P-4 (partial, not complete), and omits P-7/P-9 from the correction list while implicitly counting them as done.

### 8.2 Invalid Work-Copy SHA-256

Stage 21 reports this hash for modified `run_main_wrapper.py`:
`c0d9a600c61ab6c77ca21eb5ca4c7e938aca1ef8dc5bb1f929dbe558d2e8c`

This value contains **61 hexadecimal characters**, not the required 64 for SHA-256.

**Actual SHA-256 from local working-copy file:**
`C0D9A600C61AB6C77CA21EB5CA4C7E938ACA1EF8DC5BB1F929DBE558628D2E8C` (64 characters)

**Determination:** The published value is a **transcription error** — it is missing `62` (two characters near the end: `...58d2e8c` published vs `...58628d2e8c` actual), reducing it from 64 to 61 characters. The underlying hash record is invalid. The actual hash `C0D9A600C61AB6C77CA21EB5CA4C7E938ACA1EF8DC5BB1F929DBE558628D2E8C` matches the T1 manifest entry position correctly (the file DID change, as confirmed by the different hash from T1's `52D234BE…`).

### 8.3 Incomplete Diff

Stage 21 describes its section 6 as a complete unified diff, but the published content contained ellipses and omitted fragments.

**Confirmation:** The Stage 21 presentation was abbreviated. The complete reproducible diffs are provided in Section 4 of this report. All three changed files are shown in full with no omissions.

### 8.4 Stage 21 Report Hashes

The Stage 21 report file does not exist locally at any path searched. Its GitHub blob SHA and content SHA-256 could not be computed from local bytes. No `.git` directory exists under `D:\ft_userdata`, so Git history and blob verification are not possible from the local filesystem.

---

## 9. §14 and §15 Reconciliation Against Frozen Preregistration

### §14 — SHA-256 Fixation (preregistration and code)

Frozen text (§14, lines 266-272):

> SHA-256 of this preregistration document (v1.4.0-AC11) is computed and recorded **before** any confirmatory calculation, stored in the execution manifest (`AC11_PREREGISTRATION_SHA256.txt`) and in the SHA-256 manifest.
>
> The code SHA-256 manifest (`code\SHA256_MANIFEST.json`) matches the actual RC2 source files (verified by `test_manifest_gate.py`). The top-level `AC11_SOURCE_MANIFEST_SHA256.json` is consistent with `code\SHA256_MANIFEST.json` (RC2 fixed the residual DEFECT-015). All 8 executable modules are covered, including `ac11_runner_common.py` and both runners.
>
> A proof of timestamp is recorded in `AC11_TIMESTAMP_PROOF.md` (generated at fixation, before any confirmatory calculation). **No external fixation is claimed without real confirmation.**

| §14 Requirement | Status | Lifecycle Position | Evidence |
|-----------------|--------|-------------------|----------|
| Preregistration SHA-256 computed and recorded before confirmatory calculation | VERIFIED | Done (frozen) | `AC11_PREREGISTRATION_SHA256.txt` contains `F79AFAF6…`, date fixed 2026-11-29 |
| Code SHA-256 manifest matches actual RC2 source files | VERIFIED | Done (frozen) | Independent SHA-256 of all 8 T1 files matches `SHA256_MANIFEST.json` |
| All 8 executable modules covered | VERIFIED | Done (frozen) | `SHA256_MANIFEST.json` lists all 8 files |
| Top-level manifest consistent with code manifest | VERIFIED | Done (frozen) | Per Owner Decision D7 |
| Proof of timestamp recorded | VERIFIED | Done (frozen) | `AC11_TIMESTAMP_PROOF.md` exists, dated 2026-11-29 |
| External pre-results timestamp | NOT CLAIMED | Explicitly disclaimed | §14: "No external fixation is claimed without real confirmation" |

### §15 — Independent Reproduction Rules

Frozen text (§15, lines 276-281):

> - Full source SHA-256 manifest recorded; per-DGP checkpointing; independent recomputation of aggregates from per-DGP files.
> - Confirmatory B is the confirmation run of Confirmatory A (neither substitutes).
> - Clean-room independent reproduction by a separate reviewer/auditor (different model provider — ChatGPT/OpenAI); external pre-results timestamp on the preregistration; independent re-verification.
> - Serial vs parallel equivalence verified (exact float match, rtol=1e-12, atol=1e-15).

| §15 Requirement | Status | Lifecycle Position | Evidence |
|-----------------|--------|-------------------|----------|
| Full source SHA-256 manifest recorded | VERIFIED | Done (frozen) | `code\SHA256_MANIFEST.json` |
| Per-DGP checkpointing | VERIFIED (static) | Implemented in code | Checkpoint after each computation, fail-closed resume |
| Independent recomputation of aggregates from per-DGP files | NOT EXECUTED | Future operation | Not yet performed |
| Confirmatory B as confirmation of A (neither substitutes) | STATICALLY ENFORCED | Code enforces separate series | Both runners compute Series A and Series B independently |
| Clean-room independent reproduction (different model provider) | NOT EXECUTED | Future operation — requires owner authorization | PENDING independent critic signoff |
| External pre-results timestamp on preregistration | NOT CLAIMED | Future operation | §14 disclaims external fixation without real confirmation |
| Independent re-verification | NOT EXECUTED | Future operation | Stage 22 is the first independent verification |
| Serial vs parallel equivalence (exact float match, rtol=1e-12, atol=1e-15) | NOT EXECUTED | Future operation | Numerical-equivalence benchmark remains unexecuted |

**Critical distinction:** The existence of the frozen §15 protocol obligation is SEPARATE from the technical or owner authorization needed to perform a future operation. All §15 requirements are frozen protocol obligations. None have been executed yet. Stage 22 does not perform any §15 activity.

**§14 vs §15 timestamp distinction:** §14 provides a local timestamp proof (`AC11_TIMESTAMP_PROOF.md`, generated at fixation). §15 requires an external pre-results timestamp — a separate, not-yet-performed operation.

---

## 10. Governance-State Verification

| Governance Element | Required State | Actual State | Verified? |
|-------------------|---------------|--------------|-----------|
| Frozen preregistration v1.4.0-AC11 | Unchanged | SHA-256 `F79AFAF6…` matches frozen value | Yes |
| Frozen preregistration SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | Confirmed by independent hash | Yes |
| Canonical T1 | RC2 code directory | All 8 file hashes match `SHA256_MANIFEST.json` | Yes |
| Eight-file manifest aggregate | `28913cf6…` | Matches `SHA256_MANIFEST.json` `_manifest_hash` | Yes |
| Reserved Series A seed | `555774268` | `CONFIG["seeds"]["confirm_A"] = 555774268` in both runners | Yes |
| Reserved Series B seed | `2026112704` | `CONFIG["seeds"]["confirm_B"] = 2026112704` in both runners | Yes |
| Consumed seed `2026112703` | Prohibited from reuse | No longer used as confirm_A in either runner | Yes |
| External Gate and Registry | Not modified | Not accessible from read-only audit | N/A |
| Registry data store | Not modified | Not accessible from read-only audit | N/A |
| STOP file | `STOP` | `user_data/autonomous_stop.txt` contains "STOP" | Yes |
| Research Status | PAUSED | PAUSED per preregistration and Owner Decisions Log | Yes |
| `can_run_confirmatory` | NOT ALLOW | NOT ALLOW per Owner Decisions Log line 200 | Yes |
| Independent critic signoff | PENDING | PENDING per Owner Decisions Log line 180 | Yes |
| Release authority | BLOCKED | BLOCKED per governance state | Yes |
| Release Lock for remediated code identity | Absent | Release Locks exist for RC3 (`v1.4.1-rc3`) and RC4 (`v1.4.1-rc4`), but NOT for the remediated `v1.4.0-AC11-rc2` code identity | Yes |

**Key finding:** No Release Lock exists for the remediated Stage 21 code identity (`v1.4.0-AC11-rc2`). Release Locks exist only for RC3 and RC4 (different code versions and preregistrations).

---

## 11. Overall Conclusion

### Classification: PARTIALLY VERIFIED

**VERIFIED elements:**
- Exactly 3 files changed (matching Stage 21's claim): `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`
- P-1 (version pins): COMPLETE in both runners
- P-2 (seeds): COMPLETE — confirm_A=555774268, confirm_B=2026112704, 2026112703 no longer active
- P-3 (Gate protocol): COMPLETE — `AC11_PREREGISTRATION_V1_4_0_AC11.md` in both runners
- P-5 (Gate data_version): COMPLETE — `v1.4.0-AC11` in both runners
- P-6 (wrapper paths): COMPLETE — uses `__file__`, no hardcoded external paths
- P-8 (serial/parallel parity): COMPLETE — both runners at `v1.4.0-AC11-rc2`
- P-10 (source_hash diagnostic): VERIFIED — diagnostic only, no fix needed
- All 5 unchanged files match T1 hashes exactly
- Frozen preregistration SHA-256 verified
- Governance state verified (STOP, PAUSED, NOT ALLOW, critic PENDING, no Release Lock for remediated identity)

**NOT VERIFIED / PARTIALLY COMPLETE elements:**
- P-4 (preregistration hash enforcement): PARTIALLY COMPLETE — no frozen SHA-256 comparison, caller does not verify returned hash
- P-7 (Gate/Registry wiring): NOT COMPLETE — OD-D deferred, no actual Gate verdict
- P-9 (provenance closure): NOT COMPLETE — wrapper, Gate, Registry not in manifest hash

**Stage 21 report errors documented:**
1. Defect count: claims "8 of 10 corrected" but lists only 7 P-IDs; P-4 marked complete in table but partially complete in reality
2. Invalid SHA-256: published 61-char hash for `run_main_wrapper.py`; actual is 64 chars
3. Incomplete diff: published diff contained ellipses/omissions

---

## 12. Limitations and Unavailable Evidence

1. **Stage 21 report not available locally:** The published Stage 21 report does not exist at the specified path or anywhere on the local filesystem. Its GitHub blob SHA and content SHA-256 could not be computed.

2. **No Git history:** No `.git` directory exists under `D:\ft_userdata`. Stage 21 commit `21926bef747fc39d5bd78b0c12e8a31abcf4c08c` and Stage 20 parent `6cdd5bfcd6afa9cc6b3954985738598b16d07d9d` cannot be verified from local Git history.

3. **Gate not invoked:** No actual Gate runtime verdict was obtained. `can_run_confirmatory = NOT ALLOW` per governance state, but this is a static observation, not a runtime verdict.

4. **External systems not accessible:** External Gate, Registry, and Registry data store were not accessed (read-only audit).

5. **Numerical equivalence not tested:** Serial/parallel static parity confirmed, but numerical equivalence (rtol=1e-12, atol=1e-15 per §15) remains unexecuted.

6. **P-4 enforcement untested at runtime:** Source-level tracing confirms no frozen SHA-256 comparison in `source_content_hash_preregistration()`, but runtime behavior was not executed (read-only constraint).

---

## 13. Precise Owner Decision Needed for Next Stage

The following owner decision is required before any further execution stage (OD-C, OD-D, OD-E, Release Lock, Gate evaluation, Confirmatory A/B):

**P-4 remediation decision:** The `source_content_hash_preregistration()` function must be enhanced to enforce the frozen SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`. Specifically:
- Compare the computed hash against the frozen expected value
- Fail closed (raise error) if the computed hash does not match
- Remove or de-prioritize the hard-coded local audit-package path for portability
- Have the caller verify the returned hash against the frozen value before any computation or checkpoint resume

Until P-4 is fully enforced, the preregistration hash integrity guarantee claimed in §14 is not technically backed by code enforcement.

**No automatic progression to OD-C, OD-D, OD-E, Release Lock creation, Gate evaluation, Confirmatory execution, or numerical-equivalence benchmarking is authorized by this report.** Stage 22 is read-only and stops after publishing this report.

---

## 14. Publication Record

Report path: `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE22_INDEPENDENT_STAGE21_VERIFICATION.md`

This is a newly created file. No existing files were modified, replaced, deleted, or renamed.
