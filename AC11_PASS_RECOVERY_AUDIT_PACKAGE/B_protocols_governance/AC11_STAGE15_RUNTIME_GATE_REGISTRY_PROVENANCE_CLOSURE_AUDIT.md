# HYBRID 3.0 — STAGE 15: RUNTIME GATE, REGISTRY & PROVENANCE CLOSURE AUDIT

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report:** `D:\ft_userdata\AC11_STAGE15_RUNTIME_GATE_REGISTRY_PROVENANCE_CLOSURE_AUDIT.md`  
**Package under audit:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Repository:** `Mark1l888/GITHUB` (local clone: `D:\ft_userdata\GITHUB_CLONE\`)  
**Frozen preregistration v1.4.0-AC11:** `AC11_PREREGISTRATION_V1_4_0_AC11.md`  
**Frozen preregistration SHA-256:** `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`  
**RC2 static manifest hash:** `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY independent forensic audit  
**Stop file:** `user_data/autonomous_stop.txt` = `STOP` (6 bytes) — confirmed unmodified  
**Seeds:** `555774268` and `2026112704` — NOT consumed, NOT generated, NOT spent  

---

## Executive Verdict

**No valid confirmatory execution path exists under the current runtime configuration.** The audit establishes twelve findings, of which ten are CONTRADICTED or NOT VERIFIED and two are UNKNOWN. The system does NOT fail closed cleanly in all cases; instead, it raises `SystemExit` at the governance guard before any computation, but this occurs because critical dependencies (Gate module, Hypothesis Registry, source manifest) cannot be located at their resolved paths — not because they were verified and rejected.

**Core finding:** The RC2 runners resolve their Gate and Registry module paths to directories that do not exist (`D:\research_platform\...` for the `02_SOURCE_CODE/` runners; `D:\ft_userdata\GITHUB_CLONE\research_platform\...` for the `rc2_canonical_code/` runners). The actual implementation files exist at `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` and `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py`, but the runners do not look there. Consequently:

- `load_real_experiment_gate()` returns `(None, "gate module not found at ...")` → `SystemExit`
- `load_real_hypothesis_registry()` returns `None` → `SystemExit`
- The `AC-11-CI-COVERAGE` hypothesis is NOT present in `hypotheses.jsonl`
- `AC11_SOURCE_MANIFEST_SHA256.json` does NOT exist in `02_SOURCE_CODE/` or `rc2_canonical_code/`
- The runtime source hash is never compared against the pinned RC2 manifest

**Overall status: NO-GO.** Confirmatory A/B must NOT be executed under the current state. All twelve required assessment answers are documented below with evidence.

---

## 1. Scope and Immutable Constraints

This audit is strictly read-only. No code was edited, created, or modified. No confirmatory seeds were consumed or generated. No Release Lock was created, activated, or modified. No critic review was created. No owner decision was made. The frozen preregistration v1.4.0-AC11 (SHA-256: `F79AFAF6…`) was not edited. No §16 acceptance condition was changed.

**Immutable constraints honored:**
- Research Status: PAUSED (unchanged)
- `autonomous_stop.txt`: STOP (unchanged, 6 bytes)
- `can_run_confirmatory`: NOT ALLOW (unchanged)
- Independent critic signoff: PENDING (unchanged)
- Condition #6: NOT SATISFIED (unchanged)
- Condition #7: SCIENTIFICALLY UNCERTAIN (unchanged — not adjudicated)
- Condition #9: SATISFIED, subject to Stage 14 normative assessment (unchanged)
- Confirmatory A seed `555774268`: reserved and unused
- Confirmatory B seed `2026112704`: reserved and unused
- Historical seed `2026112703`: consumed and prohibited

---

## 2. Repository State and Branch Position

### 2.1 Current HEAD vs origin/main

| Reference | SHA | Description |
|---|---|---|
| Local `main` HEAD | `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` | Stage 13 commit |
| `origin/main` HEAD | `2d5c5b80b2359c63eca35df8f3cc045f4883d295` | Stage 14 commit |

`origin/main` has **advanced one commit** past local `main`. The intervening commit `2d5c5b8` adds only the Stage 14 report (`AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md`); no source code files in `02_SOURCE_CODE/` or `rc2_canonical_code/` were changed between `dda4b9f` and `2d5c5b8` (verified via `git diff --stat dda4b9f 2d5c5b8 -- 02_SOURCE_CODE/` — no output).

### 2.2 Stage 14 file verification

The Stage 14 file exists at:
- Local: `D:\ft_userdata\AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md`
- GitHub (`origin/main` at `2d5c5b8`): `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md` (verified via `git ls-tree -r --name-only origin/main`)

The Stage 14 report was read completely before beginning this audit.

---

## 3. Audit A — Exact Runtime Gate Resolution

### A1. Gate import path resolution in both RC2 runners

Both runner versions (`02_SOURCE_CODE/` and `rc2_canonical_code/`) construct `_GATE_MODULE_PATH` identically:

```python
_GATE_MODULE_PATH = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                 "research_platform", "experiment_engine", "experiment_gate.py")
)
```

#### `02_SOURCE_CODE/` runners (tracked in GitHub `main`)

Runner file: `D:\ft_userdata\GITHUB_CLONE\02_SOURCE_CODE\run_ac11_confirmatory.py`  
Runner file: `D:\ft_userdata\GITHUB_CLONE\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py`

Path resolution (serial runner example):
- `__file__` = `D:\ft_userdata\GITHUB_CLONE\02_SOURCE_CODE\run_ac11_confirmatory.py`
- `os.path.dirname(os.path.abspath(__file__))` = `D:\ft_userdata\GITHUB_CLONE\02_SOURCE_CODE`
- `..` = `D:\ft_userdata\GITHUB_CLONE`
- `../..` = `D:\ft_userdata`
- `../../..` = `D:\`
- **Resolved `_GATE_MODULE_PATH` = `D:\research_platform\experiment_engine\experiment_gate.py`**

| Check | Result |
|---|---|
| Path exists? | **NO** — `Test-Path "D:\research_platform\experiment_engine\experiment_gate.py"` = False |
| `D:\research_platform` exists? | **NO** — `Test-Path "D:\research_platform"` = False |
| Is directory? | N/A (path does not exist) |
| Tracked by Git repository? | N/A (outside repository; path does not exist) |

The direct `importlib.util.spec_from_file_location` path is **unavailable**. The fallback `from research_platform.experiment_engine.experiment_gate import ...` would also fail because `D:\research_platform` does not exist as a directory or Python package.

#### `rc2_canonical_code/` runners (audited by Stage 14)

Runner file: `D:\ft_userdata\GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py`  
Runner file: `.../rc2_canonical_code/run_ac11_confirmatory_parallel.py`

Path resolution:
- `__file__` = `.../rc2_canonical_code/run_ac11_confirmatory.py`
- dirname = `.../rc2_canonical_code`
- `..` = `.../D_code_technical`
- `../..` = `.../AC11_PASS_RECOVERY_AUDIT_PACKAGE`
- `../../..` = `D:\ft_userdata\GITHUB_CLONE`
- **Resolved `_GATE_MODULE_PATH` = `D:\ft_userdata\GITHUB_CLONE\research_platform\experiment_engine\experiment_gate.py`**

| Check | Result |
|---|---|
| Path exists? | **NO** — `Test-Path "D:\ft_userdata\GITHUB_CLONE\research_platform"` = False |
| Tracked by Git repository? | N/A (outside repository; path does not exist) |

**Conclusion:** Neither runner version's `_GATE_MODULE_PATH` resolves to an existing file. The actual Gate implementation file exists at `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (SHA-256: `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`), but **no runner looks there**. The path is off by one directory level for the `02_SOURCE_CODE/` runners (resolves to `D:\` instead of `D:\ft_userdata\`) and points to a non-existent `research_platform` subdirectory inside the Git clone for the `rc2_canonical_code/` runners.

### A2. Fallback import resolution

Both runners have the same fallback chain:

```python
except ImportError:
    try:
        from research_platform.experiment_engine.experiment_gate import (
            ExperimentGate, ALLOW, BLOCK, GateVerdict,
        )
        _HAS_EXPERIMENT_GATE = True
    except ImportError:
        ExperimentGate = None
        ALLOW = "ALLOW"
        BLOCK = "BLOCK"
        GateVerdict = None
        _HAS_EXPERIMENT_GATE = False
```

Since `D:\research_platform` does not exist, the fallback package import also fails. The runners set `_HAS_EXPERIMENT_GATE = False` and `ExperimentGate = None`.

Additionally, `ac11_runner_common.py` (at `02_SOURCE_CODE/`) provides `load_real_experiment_gate()` (lines 936–958) which uses the same broken path:

```python
def load_real_experiment_gate():
    gate_path = os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                     "research_platform", "experiment_engine", "experiment_gate.py")
    )
    if not os.path.exists(gate_path):
        return None, f"gate module not found at {gate_path}"
```

This resolves to `D:\research_platform\experiment_engine\experiment_gate.py` which does not exist. The serial runner calls this at line 1344 and raises `SystemExit` if `gate_ok` is False. The parallel runner uses the module-level `_HAS_EXPERIMENT_GATE` flag (which is `False`) and raises `SystemExit` at line 2070+ if not `_HAS_EXPERIMENT_GATE` in dev mode, or proceeds to `load_real_hypothesis_registry()` which also fails.

**Package directory resolution:** The `research_platform` package does not exist at `D:\research_platform` or `D:\ft_userdata\GITHUB_CLONE\research_platform`. It exists at `D:\ft_userdata\research_platform` (outside the Git repository), but no runner or import path references that location.

**Multiple copies on sys.path:** There is exactly one `research_platform` directory on the filesystem (`D:\ft_userdata\research_platform`), but it is not on any runner's resolved import path. No import order ambiguity exists because the path simply does not resolve.

**Byte-for-byte match to tracked source:** Cannot be established because the module is never loaded at runtime. The two tracked Gate copies (`02_SOURCE_CODE/gate/experiment_gate.py` and `04_GOVERNANCE/experiment_gate.py`) are byte-identical to each other (SHA-256: `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0`), but differ from the external copy at `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (SHA-256: `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`).

### A3. Comparison of all candidate Gate implementations

| Candidate | Path | SHA-256 | Used by runner? |
|---|---|---|---|
| GitHub tracked Gate | `02_SOURCE_CODE/gate/experiment_gate.py` | `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0` | No — path not resolved by any runner |
| Governance Gate | `04_GOVERNANCE/experiment_gate.py` | `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0` | No — not referenced by any runner |
| External Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | No — no runner path resolves here |

**Byte-identity:** The two tracked copies are byte-identical to each other. The external copy differs (different SHA-256). Key differences between tracked and external Gate implementations (confirmed via `grep` of method signatures and check logic):

| Feature | Tracked Gate (`02_SOURCE_CODE/gate/`) | External Gate (`D:\ft_userdata\research_platform\`) |
|---|---|---|
| `__init__` signature | `(self, registry=None, permitted_data_sources=None, holdout_guard=None)` | Same signature |
| `self.registry` default | `None` | `None` |
| `self.permitted_data_sources` default | `set()` (empty) | `set()` (empty) |
| `can_run_confirmatory` check 1 (hypothesis registered) | Requires `self.registry is not None` | Same |
| `can_run_confirmatory` check 3 (critic signoff) | `bool(approved) and critic_signoff=="APPROVED" and bool(critic_id) and critic_id in approved_critic_ids` | Same |
| `can_run_confirmatory` check 7 (protocol) | `bool(protocol) and protocol.strip() != ""` (non-empty only) | Same |
| Code-hash / prereg-SHA binding | **None** | **None** |
| Manifest hash verification | **None** | **None** |
| Exploratory state anchor | Not present | Present (lines 189–264) |
| Blocked-entry hashing | Not present | Present (lines 268–313) |

**Neither Gate implementation binds the review to the frozen preregistration, the code identity, or the manifest hash.** Both check only `protocol.strip() != ""` for the protocol check (check 7).

**Audit A conclusion:** The exact Gate implementation loaded by the RC2 runner **cannot be established** because no Gate module is loaded at runtime — the path resolution fails for both runner versions, and the fallback import also fails. The runners would `SystemExit` before reaching any Gate call.

---

## 4. Audit B — Hypothesis Registry Wiring

### B1. Constructor and registry state

#### `02_SOURCE_CODE/` runners

Both runners call:
```python
gate = ExperimentGate(registry=registry, permitted_data_sources=["synthetic"])
```
where `registry = load_real_hypothesis_registry()`.

`load_real_hypothesis_registry()` (in `ac11_runner_common.py`, lines 961–988) tries two paths:
1. `D:\research_platform\experiment_engine\hypothesis_registry.py` — **does not exist** (`Test-Path` = False)
2. `D:\research_hyp\registry.py` — **does not exist** (`Test-Path` = False)

Since neither path exists, `load_real_hypothesis_registry()` returns `None`. The serial runner raises `SystemExit` at line 1354–1360 ("Real Hypothesis Registry not available — refusing to start (fail-closed)"). The parallel runner raises `SystemExit` at line 2093–2099 with the same message.

**Consequences of `ExperimentGate(registry=None, ...)`:**
- `self.registry = None` → Gate check 1 (`hypothesis_registered`) returns `(False, "no registry configured")`
- `self.permitted_data_sources = {"synthetic"}` → `"synthetic"` IS in permitted sources
- Gate will **always BLOCK** because `self.registry is None` causes checks 1–5 to fail

#### `rc2_canonical_code/` runners (Stage 14 audited version)

Both runners call:
```python
gate = ExperimentGate()
```
**No registry argument.** `self.registry = None` by default. No registry loading occurs at all. Gate always BLOCKs.

### B2. Registry identity and storage

| Registry copy | Path | SHA-256 |
|---|---|---|
| GitHub tracked | `02_SOURCE_CODE/hypothesis_registry.py` | `776257065E1647A62AA04C92BF7BD7182943ADF5E54CE99FF215557DC7F61B08` |
| Governance copy | `04_GOVERNANCE/hypothesis_registry.py` | (not individually hashed; same directory as Gate) |
| External copy | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` | `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` |

**The two registry implementations have different SHA-256 hashes** — they are different source files.

**Registry storage path:** `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` (exists, `Test-Path` = True). This is the JSONL append-only store used by the external `HypothesisRegistry` class.

**Registry constructor:** `HypothesisRegistry.__init__(self, path)` — requires a path argument (line 139 of the external implementation). No default path.

**`AC-11-CI-COVERAGE` in registry:** Searched `hypotheses.jsonl` via `Select-String -Pattern "AC-11-CI-COVERAGE"` — **NO MATCH FOUND**. The hypothesis `AC-11-CI-COVERAGE` is NOT registered in the registry. Entries found include `HYP-NM-014`, `HYP-CFTC-001`, `HYP-FXCARRY-001`, `HYP-VRP-001`, `HYP-CARRY-TERM-001`, `HYP-SPOTPERP-001`, `HYP-INSIDER-CLUSTER-001` — but no `AC-11-CI-COVERAGE`.

**Same source tree?** No. The Gate and Registry that the runners attempt to load (from `D:\research_platform\...`) do not exist at that path. The actual implementations exist at `D:\ft_userdata\research_platform\...` (outside the Git repository), but the tracked copies in `02_SOURCE_CODE/` have different hashes from the external copies. The runner code and the registry/Gate implementations are NOT from the same authoritative, version-controlled source tree.

### B3. Exact current failure chain

| Gate requirement | Actual runtime value | Source | Current result |
|---|---|---|---|
| Hypothesis registration (`AC-11-CI-COVERAGE`) | Registry not loaded; hypothesis not in `hypotheses.jsonl` | `load_real_hypothesis_registry()` returns `None`; `hypotheses.jsonl` lacks `AC-11-CI-COVERAGE` | **FAIL** — `SystemExit` before Gate call |
| Hypothesis status | N/A (no registry) | `CONFIRMATORY_STATUSES = {"REGISTERED", "VALIDATION_PENDING"}` | **UNKNOWN** — cannot evaluate without registry |
| Critic review availability | No reviews exist for `AC-11-CI-COVERAGE` | `independent_reviews` not present for this hypothesis | **FAIL** — no registered hypothesis |
| `critic_signoff` | `None` (runner initializes to None, then reads from registry which is None) | Runner lines 1368–1369 (serial), 2106–2107 (parallel) | **FAIL** — `None`, not `"APPROVED"` |
| `critic_id` | `None` | Runner lines 1368–1369, 2106–2107 | **FAIL** — `None`, empty |
| `data_version` | `"v1.4.0-AC11"` (from `CONFIG["preregistration_version"]`) | `02_SOURCE_CODE/` runner CONFIG line 157; `rc2_canonical_code/` hardcodes `"v1.3.0-AC11"` | **MISMATCH** for `rc2_canonical_code/` version; for `02_SOURCE_CODE/` version, correct value but Gate never reached |
| Registered version | N/A (no registry) | `hyp.get("data_version", "")` | **UNKNOWN** |
| Parameters | From `CONFIG` dict | Runner lines 1385–1392 (serial), 2123–2130 (parallel) | **UNKNOWN** — Gate never reached |
| Registered parameters | N/A (no registry) | `hyp.get("pre_registered_params", {})` | **UNKNOWN** |
| Protocol | `"AC11_PREREGISTRATION_V1_4_0_AC11.md"` (`02_SOURCE_CODE/`) or `"AC11_PREREGISTRATION_V1_3_0_AC11.md"` (`rc2_canonical_code/`) | `CONFIG["preregistration_filename"]` line 158; hardcoded in `rc2_canonical_code/` line 1154 | **Gate check 7 passes** (non-empty string) but not bound to frozen v1.4.0 |
| Permitted data source | `"synthetic"` | `permitted_data_sources=["synthetic"]` in runner Gate construction | **PASS** (if Gate reached) |
| HoldoutGuard result | N/A (Gate never reached) | `self.holdout_guard.is_holdout(data_source)` | **UNKNOWN** |

**Failure chain:** Runner starts → `_GATE_MODULE_PATH` doesn't exist → `_HAS_EXPERIMENT_GATE = False` / `load_real_experiment_gate()` returns `(None, error)` → `SystemExit` ("Experiment Gate module not available"). Even if this were bypassed, `load_real_hypothesis_registry()` returns `None` → `SystemExit` ("Real Hypothesis Registry not available"). Even if both loaded, `AC-11-CI-COVERAGE` is not in `hypotheses.jsonl` → `get_hypothesis()` raises `HypothesisNotFoundError` → critic stays `None` → Gate BLOCKs.

**Do not invent runtime verdicts:** The Gate is never reached at runtime due to module load failure. All Gate check outcomes beyond the module-load failure are UNKNOWN (cannot be evaluated without executing code or fixing the path resolution).

---

## 5. Audit C — Critic Approval Identity and Artifact Binding

### C1. Review schema

The `add_review()` method (external implementation at `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py`, lines 475–501) stores each review with exactly these fields:

| Field | Value type | Description |
|---|---|---|
| `critic_id` | `str` | Critic identifier |
| `verdict` | `str` | `"APPROVED"` / `"REFUTED"` / `"REQUIRES_REVISION"` |
| `comment` | `str` | Review comment text |
| `at` | `str` (ISO timestamp) | Review timestamp (`_utc_now()`) |

**The review schema does NOT store:**
- Review target (what was reviewed — preregistration, code, report)
- Reviewed code SHA-256
- Frozen preregistration SHA-256
- Manifest hash
- Report identity
- Any signature or verification evidence

The `REGISTRY_FIELDS` list (lines 43–68) includes `independent_reviews` as a field on the hypothesis entry, but each review dict within it only has the four fields above.

### C2. Gate validation

The Gate's `can_run_confirmatory()` check 3 (lines 562–582 of the tracked Gate implementation):

```python
critic_ok = (
    bool(approved)
    and (critic_signoff == "APPROVED")
    and bool(critic_id)
    and (critic_id in approved_critic_ids)
)
```

| Question | Answer | Evidence |
|---|---|---|
| Does it verify only critic ID and APPROVED verdict? | **Yes** — plus non-empty critic_id and matching approved_critic_ids | Lines 570–575 |
| Can an unrelated or historical APPROVED review satisfy the Gate? | **Yes** — any APPROVED review with a critic_id matching the supplied `critic_id` satisfies check 3; no binding to review target, code, or preregistration | Lines 565–567; no additional filtering |
| Does it verify the review concerns frozen v1.4.0-AC11? | **No** — protocol check (line 616) only requires `protocol.strip() != ""` | Line 616: `protocol_ok = bool(protocol) and protocol.strip() != ""` |
| Does it verify the final RC2 code identity? | **No** — no code-hash or source-identity check in `can_run_confirmatory` | Confirmed by code review of entire method |
| Does it verify the manifest hash? | **No** — no manifest reference in Gate code | Confirmed by code review |
| Does it verify the review report is authentic/immutable? | **No** — review stored as plain JSON dict with no signature | `add_review()` lines 490–495 |
| Does it require an independently appointed critic? | **No** — any non-empty `critic_id` string that matches an approved review's `critic_id` passes | Line 574: `critic_id in approved_critic_ids` |

### C3. Normative versus trust-control classification

| Requirement | Classification | Basis |
|---|---|---|
| Independent critic signoff = APPROVED | Explicit frozen-preregistration requirement | §20 row 4 |
| `critic_signoff == "APPROVED"` | Explicit frozen-preregistration requirement | §20 row 4 (implemented in Gate check 3) |
| Non-empty `critic_id` | Explicit frozen-preregistration requirement | §20 row 4 (implemented in Gate check 3) |
| `critic_id` matches approved review | Explicit frozen-preregistration requirement | §20 row 4 (implemented in Gate check 3) |
| Review bound to frozen v1.4.0-AC11 preregistration | **Additional trust-architecture control** (not in frozen §20) | Trust root documents recommend binding; Gate does NOT implement it |
| Review bound to final RC2 code identity | **Additional trust-architecture control** (not in frozen §20) | Trust root documents recommend code-hash binding; Gate does NOT implement it |
| Review bound to manifest hash | **Additional trust-architecture control** (not in frozen §20) | Trust root documents recommend manifest binding; Gate does NOT implement it |
| Review report authenticity/immutability | **Desirable but optional provenance hardening** | No signature or verification evidence in schema |
| Independently appointed critic | **Binding governance requirement** | Owner Decision OD-3; D9 critic signoff PENDING |
| Protocol is non-empty string | Gate implementation behavior (not a frozen requirement per se) | Line 616; Stage 14 noted this may only require non-empty string |

**Key finding:** The Gate implements the minimal critic check (APPROVED verdict + matching critic_id) but does NOT implement any of the trust-architecture bindings (code hash, preregistration SHA, manifest hash, report authenticity). These are classified as additional trust-architecture controls, NOT frozen-preregistration requirements. They must not be promoted to §16/§20 requirements, but their absence is a genuine gap identified by the trust architecture.

---

## 6. Audit D — Static Manifest versus Runtime Source Identity

### D1. Canonical eight-file set (RC2 manifest)

**RC2 manifest:** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json`

| # | Filename | Local path | GitHub path | Manifest hash (LF-normalized) | Git blob identity |
|---|---|---|---|---|---|
| 1 | `ac11_runner_common.py` | `.../rc2_canonical_code/ac11_runner_common.py` | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | Not independently verified (blob lookup not performed) |
| 2 | `dev_tasks.py` | `.../rc2_canonical_code/dev_tasks.py` | `.../rc2_canonical_code/dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` | Not independently verified |
| 3 | `dgp_ac.py` | `.../rc2_canonical_code/dgp_ac.py` | `.../rc2_canonical_code/dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` | Not independently verified |
| 4 | `run_ac11_confirmatory.py` | `.../rc2_canonical_code/run_ac11_confirmatory.py` | `.../rc2_canonical_code/run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | Not independently verified |
| 5 | `run_ac11_confirmatory_parallel.py` | `.../rc2_canonical_code/run_ac11_confirmatory_parallel.py` | `.../rc2_canonical_code/run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | Not independently verified |
| 6 | `run_main_wrapper.py` | `.../rc2_canonical_code/run_main_wrapper.py` | `.../rc2_canonical_code/run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` | Not independently verified |
| 7 | `stats_ac.py` | `.../rc2_canonical_code/stats_ac.py` | `.../rc2_canonical_code/stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` | Not independently verified |
| 8 | `stats_ac_ci.py` | `.../rc2_canonical_code/stats_ac_ci.py` | `.../rc2_canonical_code/stats_ac_ci.py` | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` | Not independently verified |

**Manifest hash verified:** `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` — matches Stage 14 verification (LF-normalized bytes, sorted by filename, null-byte separated).

**Verified LF-normalized hash:** `rc2_canonical_code/run_ac11_confirmatory.py` LF-normalized SHA-256 = `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` — matches manifest entry (computed via Python `hashlib.sha256(data.replace(b'\r\n', b'\n'))`).

**Raw working-tree vs Git blob:** Working-tree files have CRLF line endings (`.gitattributes`: `* text=auto`; `core.autocrlf: true`). Manifest hashes are computed from LF-normalized bytes (matching Git blob bytes). Raw CRLF bytes produce different hashes.

**Top-level manifest** (`05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json`):
- `_manifest_hash = e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b`
- 9 files (includes `hypothesis_registry.py`)
- Different per-file hashes for 4 of 8 shared files (`ac11_runner_common.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `stats_ac_ci.py`)
- `run_ac11_confirmatory.py` hash: `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` — matches LF-normalized hash of `02_SOURCE_CODE/run_ac11_confirmatory.py` (verified), NOT the `rc2_canonical_code/` version

**Conclusion:** The RC2 eight-file manifest and the top-level nine-file manifest reference **different file versions**. The RC2 manifest references `rc2_canonical_code/` files; the top-level manifest references `02_SOURCE_CODE/` files.

### D2. Runtime module set

`source_content_hash_manifest()` (parallel runner lines 268–315) hashes modules from `sys.modules`:

| Module | Resolved `__file__` | Inside RC2? | In static 8-file manifest? | Imported from external workspace? | Included in hash? |
|---|---|---|---|---|---|
| `ac11_runner_common` | `.../02_SOURCE_CODE/ac11_runner_common.py` | Yes | Yes | No | Yes |
| `dgp_ac` | `.../02_SOURCE_CODE/dgp_ac.py` | Yes | Yes | No | Yes |
| `stats_ac_ci` | `.../02_SOURCE_CODE/stats_ac_ci.py` | Yes | Yes | No | Yes |
| `stats_ac` | `.../02_SOURCE_CODE/stats_ac.py` (or AC2025_CODE) | Yes | Yes | Possible | Yes |
| `dev_tasks` | `.../02_SOURCE_CODE/dev_tasks.py` | Yes | Yes | No | Yes |
| `run_ac11_confirmatory_parallel` | `.../02_SOURCE_CODE/run_ac11_confirmatory_parallel.py` | Yes | Yes | No | Yes |
| `run_ac11_confirmatory` | `.../02_SOURCE_CODE/run_ac11_confirmatory.py` | Yes | Yes | No | Yes (if in sys.modules) |

**Not covered by runtime hash:**
- `run_main_wrapper.py` — NOT in runtime hash (only in static manifest)
- Experiment Gate — NOT in runtime hash
- Hypothesis Registry — NOT in runtime hash
- `ac11_runner_common.py` from `rc2_canonical_code/` — NOT imported by `02_SOURCE_CODE/` runners

**Can enter runtime hash:** Any module imported into `sys.modules` whose name matches one of the expected module names. If a stale or unrelated copy of `ac11_runner_common.py` etc. is imported first (e.g., from `AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"`), it would be hashed instead of the RC2 version. `sys.path` inserts `AC2025_CODE` first, then `CODE_DIR`, so `CODE_DIR` takes precedence — but if a module is not in `CODE_DIR`, it could be loaded from `AC2025_CODE`.

**Serial execution:** Serial runner imports `source_content_hash_manifest` from the parallel runner (lines 73–77). The serial runner's own module (`run_ac11_confirmatory`) is added to `sys.modules` only when imported — it is included in the hash "if in `sys.modules`" (line 289–291 of parallel runner's function).

**Parallel execution:** Parallel runner includes itself (`run_ac11_confirmatory_parallel`) in the hash.

**`stats_ac.py` source:** Serial runner imports `stats_ac` from `CODE_DIR` (which takes precedence in sys.path). Parallel runner imports `stats_ac` with comment "(original HAC, lives in AC2025_CODE)" — meaning it may load from the external workspace if not in CODE_DIR.

### D3. Comparison with pinned manifest

| Comparison target | Is runtime hash compared? | Evidence |
|---|---|---|
| Eight-file RC2 manifest (`28913cf6…`) | **NO** | No code compares `source_content_hash_manifest()` output against `SHA256_MANIFEST.json` |
| Top-level nine-file manifest (`e86c052e…`) | **NO** | No comparison code exists |
| Release Lock | **NO** | Release Lock verified by `verify_release_lock()` (not in runner execution path); lock references top-level manifest, not RC2 manifest |
| Frozen code SHA | **NO** | No frozen code SHA comparison exists |
| Any immutable identity anchor | **NO** | No comparison of any kind |

**`verify_runtime_provenance_against_manifest()`** (in `ac11_runner_common.py` lines 1076–1158) compares individual module SHA-256 hashes against `AC11_SOURCE_MANIFEST_SHA256.json`, but:
1. `AC11_SOURCE_MANIFEST_SHA256.json` does NOT exist in `02_SOURCE_CODE/` or `rc2_canonical_code/` (`Test-Path` = False for both)
2. It looks for the manifest at `os.path.join(os.path.dirname(os.path.abspath(__file__)), "AC11_SOURCE_MANIFEST_SHA256.json")` = `.../02_SOURCE_CODE/AC11_SOURCE_MANIFEST_SHA256.json` — does not exist
3. The gate key `"experiment_engine/experiment_gate.py"` is checked only `if gate_key in pinned` — but since the manifest doesn't exist, the function raises `SystemExit` before reaching this check

**Code change in omitted module:** A change to `run_main_wrapper.py`, the Experiment Gate, or the Hypothesis Registry would NOT be detected by any runtime provenance check. The runtime hash covers only 7 modules from `sys.modules`, none of which are the Gate or Registry.

### D4. Line endings and exact bytes

| Aspect | Value |
|---|---|
| `.gitattributes` | `* text=auto` (2 lines, at repo root) |
| `core.autocrlf` | `true` (Git config) |
| Local RC2 file line endings | CRLF (verified: `ac11_runner_common.py` has 635 CRLF pairs per Stage 14 §3.3) |
| Git blob line endings | LF (normalized on commit) |
| Runtime `open(..., "rb")` behavior | Reads raw bytes as they exist on disk (CRLF if not normalized) |
| Manifest byte convention | LF-normalized (Git blob bytes) — verified by Stage 14 §3.2–3.3 |
| Test byte convention | Raw bytes (`open(fp, "rb").read()`) — test_manifest_gate.py line 43 |

**CRLF vs LF impact:** A checkout with CRLF produces raw-file SHA-256 values that differ from LF-normalized manifest values. For example, `ac11_runner_common.py` raw CRLF = `879953268acf9fd0…` vs manifest `df4ca44cd03b13cd…` (Stage 14 §3.3). The current system does NOT detect or reject this difference at runtime — `source_content_hash_manifest()` reads raw bytes and does not normalize. The static manifest verification (`test_manifest_gate.py`) also reads raw bytes (line 43), which would mismatch the LF-normalized manifest hashes if run on CRLF working-tree files.

---

## 7. Audit E — Provenance Test Applicability

### E1. `test_manifest_gate.py` (`06_TESTS/test_manifest_gate.py`)

| Test | Lines | What it checks | Path used | Applicability to RC2 |
|---|---|---|---|---|
| `test_manifest_matches_actual_files` | 29–55 | Manifest matches actual files; `_manifest_hash` recomputed | `CODE_DIR/SHA256_MANIFEST.json` where `CODE_DIR = .../code/` | **FAIL** — `CODE_DIR` resolves to `D:\ft_userdata\GITHUB_CLONE\code/` which does NOT exist (`Test-Path` = False); manifest not found |
| `test_manifest_includes_all_executable_modules` | 58–70 | Manifest includes all `.py` in CODE_DIR | `CODE_DIR` | **FAIL** — CODE_DIR doesn't exist |
| `test_source_hash_includes_runner_common` | 77–107 | `source_content_hash_manifest()` output matches recomputed hash | Imports `run_ac11_confirmatory_parallel` from CODE_DIR | **FAIL** — import from non-existent CODE_DIR |
| `test_source_hash_detects_runner_common_change` | 110–132 | Hash differs when ac11_runner_common excluded | Same | **FAIL** — same import issue |
| `test_experiment_gate_imported_in_runners` | 139–145 | `_HAS_EXPERIMENT_GATE == True` | Imports runner modules from CODE_DIR | **FAIL** — CODE_DIR doesn't exist; also `_HAS_EXPERIMENT_GATE` is actually `False` because Gate path doesn't resolve |
| `test_experiment_gate_module_loadable` | 148–169 | Gate file exists and is loadable | `CODE_DIR/../../../research_platform/.../experiment_gate.py` = `D:\ft_userdata\GITHUB_CLONE\research_platform/...` | **FAIL** — path does not exist (`Test-Path` = False) |
| `test_experiment_gate_blocks_without_approval` | 172–203 | Gate BLOCKs without critic signoff | Same gate path | **FAIL** — gate file not found |
| `test_serial_runner_has_gate_check` | 206–213 | Source contains "Experiment Gate" and "can_run_confirmatory" | `CODE_DIR/run_ac11_confirmatory.py` | **FAIL** — CODE_DIR doesn't exist |
| `test_parallel_runner_has_gate_check` | 216–223 | Same for parallel runner | `CODE_DIR/run_ac11_confirmatory_parallel.py` | **FAIL** — CODE_DIR doesn't exist |

**CODE_DIR resolution:** `CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))` where `__file__` = `.../06_TESTS/test_manifest_gate.py`. Resolves to `D:\ft_userdata\GITHUB_CLONE\code/` — does NOT exist. The test was apparently designed for a different directory layout where a `code/` directory sits alongside `06_TESTS/`.

**Stage 14 E15 claim:** Stage 14 said `CODE_DIR = 02_SOURCE_CODE/` — this is incorrect. The actual `CODE_DIR` resolves to `.../code/` (non-existent), not `02_SOURCE_CODE/`. Either way, the manifest is not found.

**Test verdicts:** None of the tests can execute successfully against the current repository layout because `CODE_DIR` points to a non-existent directory. The tests verify hash formulas but not the intended RC2 files.

### E2. `test_provenance.py` (`06_TESTS/test_provenance.py`)

| Test | Lines | What it checks | Path used | Applicability to RC2 |
|---|---|---|---|---|
| `test_source_hash_covers_all_modules` | 50–65 | `source_content_hash_full()` includes all required modules | Imports runners from CODE_DIR | **FAIL** — CODE_DIR doesn't exist |
| `test_module_change_blocked` | 71–87 | Pinned manifest hash matches actual | `CODE_DIR/AC11_SOURCE_MANIFEST_SHA256.json` | **FAIL** — CODE_DIR doesn't exist; manifest doesn't exist at that path |
| `test_missing_manifest_blocked` | 93–112 | Code checks manifest existence (static source read) | `CODE_DIR/run_ac11_confirmatory_parallel.py` | **PARTIAL** — source code read only, doesn't execute; confirms the check exists in source |
| `test_import_provenance_manifest_called` | 118–123 | `import_provenance_manifest` exists and is callable | `ac11_runner_common` import | **UNCERTAIN** — import path depends on CODE_DIR |
| `test_preregistration_sha_pinned` | 129–140 | CONFIG has `preregistration_sha256` matching frozen hash | `M.CONFIG` / `S.CONFIG` | Would PASS for `02_SOURCE_CODE/` version (correct SHA in CONFIG), FAIL for `rc2_canonical_code/` version (no such field) |
| `test_preregistration_filename_v1_4` | 146–154 | CONFIG points to v1.4.0 filename | `M.CONFIG` / `S.CONFIG` | Same as above |
| `test_data_version_v1_4` | 160–166 | CONFIG `preregistration_version` is v1.4.0-AC11 | `M.CONFIG` / `S.CONFIG` | Same as above |
| `test_multiplicity_none` | 172–178 | `multiplicity_method == "none"` | `M.CONFIG` / `S.CONFIG` | Same as above |
| `test_release_lock_exists` | 184–189 | `AC11_RELEASE_LOCK.json` exists at workspace root | `CODE_DIR/../AC11_RELEASE_LOCK.json` = `D:\ft_userdata\GITHUB_CLONE/AC11_RELEASE_LOCK.json` | **FAIL** — no such file at workspace root; Release Lock is at `.../B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK.json` |
| `test_release_lock_verifies_ok` | 192–213 | `verify_release_lock` returns OK | Uses `v1.4.1-rc3`, RC3 draft prereg, CODE_DIR manifest | **NOT APPLICABLE** — tests RC3 draft, not v1.4.0-AC11/RC2; CODE_DIR doesn't exist |
| `test_release_lock_blocks_prereg_change` | 216–248 | `verify_release_lock` blocks tampered prereg SHA | Same as above | **NOT APPLICABLE** — same RC3 draft scope |

**Key finding:** `test_provenance.py` tests CONFIG fields that are correct in the `02_SOURCE_CODE/` version but were hardcoded wrong in the `rc2_canonical_code/` version. However, the tests cannot run because `CODE_DIR` doesn't exist and the runner imports would fail. The release lock tests reference RC3 draft (`v1.4.1-rc3`, `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md`) — not the frozen v1.4.0-AC11/RC2.

**Test applicability:** The tests verify hash formulas and structural properties but do NOT verify the intended RC2 source tree (they can't even locate it due to CODE_DIR). They are not applicable to RC2 in their current form.

---

## 8. Audit F — Source Copy / Release Identity Inventory

| Component | Path | SHA-256 (raw) | Version label | Status | Imported by RC2 runner? | Bound by frozen prereg? |
|---|---|---|---|---|---|---|
| RC2 serial runner (tracked) | `02_SOURCE_CODE/run_ac11_confirmatory.py` | `55A52969C789A5E0601D1F73F55082A4F0FFAECE70861889D0B6038C9D49EFD8` | v1.4.1-rc1 (docstring) | Active in GitHub main | N/A (it IS the runner) | References v1.4.0-AC11 in CONFIG but Gate never reached |
| RC2 parallel runner (tracked) | `02_SOURCE_CODE/run_ac11_confirmatory_parallel.py` | `11998FC566999BF70577681ECF71308499F1D926654D1FF063E46F190BC8CA91` | v1.4.1-rc1-parallel | Active in GitHub main | N/A | References v1.4.0-AC11 in CONFIG but Gate never reached |
| RC2 serial runner (audited by Stage 14) | `.../rc2_canonical_code/run_ac11_confirmatory.py` | `41CBD73A79E7506940F26449FBE43E52CB5FF3F4222B1F7E31E45AFC2FB74CDD` | v1.1.1-AC11 (docstring) | Historical (Stage 14 audited) | No | Hardcodes v1.3.0-AC11 — NOT bound by frozen prereg |
| RC2 parallel runner (Stage 14) | `.../rc2_canonical_code/run_ac11_confirmatory_parallel.py` | `F5F1091EA2E22F15EFE67F25D35C14546ABA9482CB33EFA4536AB2FC30281AAC` | v1.3.0-AC11-parallel-r1 | Historical | No | Hardcodes v1.3.0-AC11 — NOT bound by frozen prereg |
| Common module (tracked) | `02_SOURCE_CODE/ac11_runner_common.py` | Not individually hashed | v1.4.1-rc1 | Active | Yes (by both tracked runners) | Not directly bound |
| Common module (Stage 14) | `.../rc2_canonical_code/ac11_runner_common.py` | Not individually hashed | Unknown | Historical | No | Not bound |
| Gate (tracked) | `02_SOURCE_CODE/gate/experiment_gate.py` | `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0` | Stage E.4 | Active in GitHub | No — path not resolved | Not bound (no code/prereg binding) |
| Gate (governance) | `04_GOVERNANCE/experiment_gate.py` | `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0` | Stage E.4 | Active in GitHub | No — not referenced | Not bound |
| Gate (external) | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | Stage E.4 | Outside Git | No — path not resolved | Not bound |
| Registry (tracked) | `02_SOURCE_CODE/hypothesis_registry.py` | `776257065E1647A62AA04C92BF7BD7182943ADF5E54CE99FF215557DC7F61B08` | Stage E.1 | Active in GitHub | No — path not resolved | Not bound |
| Registry (external) | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` | `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` | Stage E.1 | Outside Git | No — path not resolved | Not bound |
| Registry data | `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` | Not hashed | — | Outside Git | N/A | `AC-11-CI-COVERAGE` NOT present |
| RC2 static manifest | `.../rc2_canonical_code/SHA256_MANIFEST.json` | Not individually hashed | `_manifest_hash = 28913cf6…` | Active | No | Referenced by frozen prereg §9 |
| Top-level source manifest | `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` | Not individually hashed | `_manifest_hash = e86c052e…` | Active | No | Different from RC2 manifest |
| Release Lock | `.../B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK.json` | Not individually hashed | `v1.4.1-rc3` / `v1.4.1-RC3-DRAFT` | Active | No | Binds to RC3 draft, NOT v1.4.0-AC11/RC2 |
| Provenance test | `06_TESTS/test_manifest_gate.py` | Not individually hashed | DEFECT-015 / DEFECT-007 | Active | No | Not bound |
| Provenance test | `06_TESTS/test_provenance.py` | Not individually hashed | v1.4.1-rc1 | Active | No | References RC3 draft, not RC2 |
| Trust-root / RC3 handoff | `AC11_OWNER_TRUST_ROOT_COMPLETE_CRITIC_DOSSIER_20261202/RC3_HANDOFF/` | N/A | RC3 | Historical/dossier | No | Not bound by frozen prereg |

**Key finding:** The latest repository contains technically corrected implementations (e.g., `02_SOURCE_CODE/` runners reference v1.4.0-AC11 in CONFIG and dynamically read critic signoff from registry), but these are NOT wired into a working runtime because:
1. The Gate module path doesn't resolve
2. The Registry module path doesn't resolve
3. The `AC-11-CI-COVERAGE` hypothesis is not registered

The `rc2_canonical_code/` version (audited by Stage 14) has hardcoded v1.3.0-AC11 values and `gate = ExperimentGate()` with no registry — but this version is also not loadable because its Gate path (`D:\ft_userdata\GITHUB_CLONE\research_platform\...`) doesn't exist either.

**No RC3 candidate, dossier copy, or historical remediation report constitutes proof that RC2 has been fixed.** The RC3 handoff files (`AC11_OWNER_TRUST_ROOT_COMPLETE_CRITIC_DOSSIER_20261202/RC3_HANDOFF/`) contain separate copies but are not wired into RC2.

---

## 9. Normative versus Trust-Control Classification

| # | Requirement | Classification | Gate implements? | Evidence |
|---|---|---|---|---|
| 1 | Independent critic signoff = APPROVED | Explicit frozen-preregistration requirement (§20 row 4) | Yes (check 3) | Gate line 570–575 |
| 2 | `critic_signoff == "APPROVED"` | Explicit frozen-preregistration requirement | Yes | Gate line 572 |
| 3 | Non-empty `critic_id` | Explicit frozen-preregistration requirement | Yes | Gate line 573 |
| 4 | `critic_id` matches approved review | Explicit frozen-preregistration requirement | Yes | Gate line 574 |
| 5 | Hypothesis registered (REGISTERED/VALIDATION_PENDING) | Explicit frozen-preregistration requirement | Yes (check 1) | Gate lines 540–548 |
| 6 | Status permits confirmatory | Explicit frozen-preregistration requirement | Yes (check 2) | Gate lines 550–560 |
| 7 | `data_version` matches registered | Explicit frozen-preregistration requirement | Yes (check 4) | Gate lines 584–594 |
| 8 | `params` match pre-registered | Explicit frozen-preregistration requirement | Yes (check 5) | Gate lines 596–606 |
| 9 | Metrics defined (primary_metric) | Explicit frozen-preregistration requirement | Yes (check 6) | Gate lines 608–613 |
| 10 | Protocol non-empty | Gate implementation behavior | Yes (check 7, minimal) | Gate line 616: `protocol.strip() != ""` |
| 11 | Data source permitted, not holdout | Explicit frozen-preregistration requirement | Yes (check 8) | Gate lines 622–629 |
| 12 | Review bound to frozen v1.4.0-AC11 preregistration | Additional trust-architecture control | **NO** | No code hash or prereg SHA binding in Gate |
| 13 | Review bound to final RC2 code identity | Additional trust-architecture control | **NO** | No code-hash check in Gate |
| 14 | Review bound to manifest hash | Additional trust-architecture control | **NO** | No manifest reference in Gate |
| 15 | Review report authenticity/immutability (signature) | Desirable but optional provenance hardening | **NO** | Review schema has no signature field |
| 16 | Independently appointed critic | Binding governance requirement (OD-3, D9) | **NO** — not enforced by Gate | Gate accepts any non-empty `critic_id` matching an approved review |

**No optional trust control has been promoted to a frozen §16/§20 requirement.** Items 12–15 are classified as additional trust-architecture controls (not frozen-mandatory), and item 16 is a binding governance requirement (OD-3) that the Gate does not enforce.

Conversely, no binding owner/governance requirement (item 16) has been ignored merely because the frozen preregistration does not repeat it — OD-3 requires an independently appointed critic, but the Gate accepts any `critic_id` that matches an approved review, with no independence verification.

---

## 10. Required Final Assessment

| # | Question | Status | Evidence |
|---|---|---|---|
| 1 | Can the exact Gate implementation loaded by the RC2 runner be established? | **NOT VERIFIED** | No Gate module is loaded at runtime. `_GATE_MODULE_PATH` resolves to non-existent paths (`D:\research_platform\...` for `02_SOURCE_CODE/` runners; `D:\ft_userdata\GITHUB_CLONE\research_platform\...` for `rc2_canonical_code/` runners). Fallback import also fails. |
| 2 | Is the loaded Gate tracked and version-controlled in the same canonical source tree? | **CONTRADICTED** | No Gate is loaded. The two tracked copies (`02_SOURCE_CODE/gate/` and `04_GOVERNANCE/`) are byte-identical (SHA `D906F28B…`) but differ from the external copy at `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (SHA `4126F6A6…`). Neither is loaded by any runner. |
| 3 | Does the runner provide a real Hypothesis Registry? | **CONTRADICTED** | `load_real_hypothesis_registry()` tries `D:\research_platform\experiment_engine\hypothesis_registry.py` and `D:\research_hyp\registry.py` — neither exists. Returns `None`. The `rc2_canonical_code/` version calls `gate = ExperimentGate()` with no registry argument at all. |
| 4 | Can the current Gate call retrieve the AC-11 hypothesis? | **NOT VERIFIED** | Gate is never reached (module load failure). Even if reached, `AC-11-CI-COVERAGE` is NOT in `hypotheses.jsonl` (searched via `Select-String` — no match). `get_hypothesis()` would raise `HypothesisNotFoundError`. |
| 5 | Can a legitimate APPROVED critic review reach the Gate? | **NOT VERIFIED** | Gate never reached. Even if reached, no `AC-11-CI-COVERAGE` hypothesis exists in the registry, so no reviews can be retrieved. `critic_signoff` and `critic_id` are `None` in both runner versions. |
| 6 | Is the review tied to the exact frozen preregistration and final code identity? | **CONTRADICTED** | Gate check 7 only requires `protocol.strip() != ""` (line 616). No binding to frozen preregistration SHA-256, code identity, or manifest hash anywhere in `can_run_confirmatory()`. Review schema (lines 490–495) has no code hash, prereg SHA, manifest hash, or signature fields. |
| 7 | Does the Gate verify the actual frozen protocol rather than merely a non-empty string? | **CONTRADICTED** | Gate line 616: `protocol_ok = bool(protocol) and protocol.strip() != ""`. Only checks non-empty. Does not compare against `AC11_PREREGISTRATION_V1_4_0_AC11.md` or its SHA-256. |
| 8 | Does the runtime source hash cover every executable component of the canonical runner? | **CONTRADICTED** | `source_content_hash_manifest()` covers 7 modules from `sys.modules`. Does NOT cover `run_main_wrapper.py`, Experiment Gate, Hypothesis Registry, or any module loaded from `AC2025_CODE` if not also in `CODE_DIR`. |
| 9 | Is runtime provenance compared with the pinned RC2 source manifest? | **CONTRADICTED** | No comparison exists between `source_content_hash_manifest()` output and `SHA256_MANIFEST.json` (`28913cf6…`). `verify_runtime_provenance_against_manifest()` looks for `AC11_SOURCE_MANIFEST_SHA256.json` which does NOT exist in either code directory. |
| 10 | Do existing tests verify the intended RC2 source tree? | **CONTRADICTED** | `CODE_DIR` in both test files resolves to `D:\ft_userdata\GITHUB_CLONE\code/` which does NOT exist. Tests cannot locate the RC2 manifest, runners, or Gate module. Release lock tests reference RC3 draft, not RC2/v1.4.0-AC11. |
| 11 | Does the current system fail closed when any of these identities cannot be verified? | **NOT VERIFIED** | The system raises `SystemExit` at the governance guard (Gate not available, Registry not available), which is fail-closed behavior. However, this occurs because paths are broken, not because identities were verified and rejected. The failure mode is "cannot load" rather than "verified and blocked." Whether all identity failures are caught cleanly cannot be confirmed because the code never reaches the identity verification stage. |
| 12 | What exact technical blockers remain before owner-authorized remediation can safely begin? | **BLOCKED** | (1) Gate module path does not resolve to any existing file. (2) Registry module path does not resolve. (3) `AC-11-CI-COVERAGE` not registered in `hypotheses.jsonl`. (4) `AC11_SOURCE_MANIFEST_SHA256.json` missing from both code directories. (5) Runtime source hash not compared against any pinned manifest. (6) Gate does not bind review to code/prereg/manifest identity. (7) Two different runner versions exist with different code (tracked vs Stage 14 audited). (8) Tests cannot locate RC2 code due to broken `CODE_DIR`. |

---

## 11. Corrected Blocker Inventory

| Blocker | Severity | Description | Required for remediation |
|---|---|---|---|
| B1 | Critical | `_GATE_MODULE_PATH` resolves to non-existent `D:\research_platform\experiment_engine\experiment_gate.py` (off by one directory level; actual file at `D:\ft_userdata\research_platform\...`) | Fix path resolution or install `research_platform` package on import path |
| B2 | Critical | `load_real_hypothesis_registry()` cannot find registry at either path; `AC-11-CI-COVERAGE` not in `hypotheses.jsonl` | Fix registry path; register `AC-11-CI-COVERAGE` hypothesis |
| B3 | Critical | `AC11_SOURCE_MANIFEST_SHA256.json` does not exist in either code directory | Create/pin the source manifest |
| B4 | Critical | Runtime source hash (`source_content_hash_manifest()`) not compared against any pinned manifest | Add runtime provenance comparison against RC2 manifest |
| B5 | Critical | Gate `can_run_confirmatory()` does not bind review to frozen preregistration SHA, code identity, or manifest hash | Implement trust-architecture binding (owner decision required for scope) |
| B6 | High | Two different runner versions exist (`02_SOURCE_CODE/` vs `rc2_canonical_code/`) with different hardcoded values (v1.4.0-AC11 vs v1.3.0-AC11) | Unify to single canonical version bound to v1.4.0-AC11 |
| B7 | High | `critic_signoff=None, critic_id=None` in both runner versions (even when registry is available, no APPROVED review exists for `AC-11-CI-COVERAGE`) | Independent critic review required (OD-3); runner must supply matching `critic_signoff`/`critic_id` |
| B8 | Medium | Test `CODE_DIR` resolves to non-existent `.../code/` directory | Fix test paths or test directory layout |
| B9 | Medium | Release Lock binds to `v1.4.1-rc3` / RC3 draft, not v1.4.0-AC11/RC2 | Regenerate Release Lock against RC2 + frozen prereg after remediation |
| B10 | Medium | `run_main_wrapper.py`, Gate, and Registry omitted from runtime source hash | Include all executable components in runtime provenance check |

---

## 12. Minimal Recovery Dependency Graph

### A. Owner/governance decisions (before any technical change)

| Step | Depends on | Decision | Authority |
|---|---|---|---|
| OD-A | None | Establish release authority for v1.4.0-AC11/RC2; designate canonical RC2 code identity (which of the two runner versions is canonical) | Owner (OD-2) |
| OD-B | OD-A | Appoint independent critic and accept APPROVED signoff | Owner (OD-3) |
| OD-C | OD-A | Confirm which Gate/Registry implementation is authoritative (tracked vs external) | Owner |

### B. Technical remediation (after owner authority established)

| Step | Depends on | Task | Artifact |
|---|---|---|---|
| T1 | OD-A | Fix `_GATE_MODULE_PATH` to resolve to actual Gate file; fix `load_real_experiment_gate()` path | Corrected runner source |
| T2 | OD-A | Fix `load_real_hypothesis_registry()` path; register `AC-11-CI-COVERAGE` in registry with `data_version="v1.4.0-AC11"` | Corrected runner source; registry entry |
| T3 | T1, T2 | Unify runner versions to single canonical v1.4.0-AC11 binding (remove hardcoded v1.3.0-AC11) | Unified runner source |
| T4 | T3 | Add runtime provenance comparison of source hash against pinned RC2 manifest (`28913cf6…`) | Provenance check code |
| T5 | T4 | Regenerate `SHA256_MANIFEST.json` after all code changes; verify `_manifest_hash` | Updated manifest |
| T6 | T5 | Create `AC11_SOURCE_MANIFEST_SHA256.json` in code directory for `verify_runtime_provenance_against_manifest()` | Source manifest file |

### C. Independent review and self-audit

| Step | Depends on | Task | Artifact |
|---|---|---|---|
| R1 | T3–T6 | Independent self-audit for §16 #6 (implementation correctness) | Self-audit report |
| R2 | OD-B | Independent critic review of final code + frozen preregistration; APPROVED signoff | Critic review report |

### D. Release identity and provenance verification

| Step | Depends on | Task | Artifact |
|---|---|---|---|
| L1 | R1, R2, T5 | Generate Release Lock against final artifact hashes (prereg SHA `F79AFAF6…`, source manifest new hash, task_count 278) — NOT activated | Release Lock |
| L2 | L1 | Independent verification of release bundle (manifest hash, task count, seed allocation) | Verification report |

### E. Gate evaluation

| Step | Depends on | Task | Result |
|---|---|---|---|
| G1 | L2, OD-B | Real Gate evaluation: `ExperimentGate.can_run_confirmatory()` with registered hypothesis, APPROVED critic review, v1.4.0-AC11 bindings | `can_run_confirmatory = ALLOW` or BLOCK |

### F. Separate owner authorization for Confirmatory A and B

| Step | Depends on | Task | Artifact |
|---|---|---|---|
| FA | G1 (ALLOW) | Owner authorization for Confirmatory A (seed `555774268`) | Authorization record |
| FB | FA (executed) | Owner authorization for Confirmatory B (seed `2026112704`) | Authorization record |

### G. Confirmatory execution

| Step | Depends on | Task | Artifact |
|---|---|---|---|
| GA | FA | Confirmatory A execution (278 tasks, seed `555774268`) | Checkpoint files, per-DGP results |
| GB | FB | Confirmatory B execution (278 tasks, seed `2026112704`) | Checkpoint files, per-DGP results |

### H. Final independent §16 adjudication

| Step | Depends on | Task | Artifact |
|---|---|---|---|
| H1 | GA, GB | Final independent §16 adjudication against confirmatory results | Condition verification report |
| H2 | H1 | Final independent audit; AC-11 COMPLETED only if all 9 §16 conditions satisfied | Final audit report |

**Confirmatory execution is NOT moved earlier in the chain.** Steps FA–GB occur only after Gate ALLOW (G1) and separate owner authorizations.

---

## 13. Evidence Index

| # | Evidence | Path | SHA-256 / Key | What it confirms |
|---|---|---|---|---|
| E1 | Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | §4 Reading B; §5.1–5.3 classifications; §16 conditions; §20 preconditions |
| E2 | RC2 serial runner (tracked) | `GITHUB_CLONE\02_SOURCE_CODE\run_ac11_confirmatory.py` | `55A52969C789A5E0601D1F73F55082A4F0FFAECE70861889D0B6038C9D49EFD8` | `_GATE_MODULE_PATH` line 90–93; Gate call lines 1362–1403; `critic_signoff`/`critic_id` from registry lines 1368–1380; `data_version=CONFIG["preregistration_version"]` line 1384; `protocol=CONFIG["preregistration_filename"]` line 1393 |
| E3 | RC2 parallel runner (tracked) | `GITHUB_CLONE\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | `11998FC566999BF70577681ECF71308499F1D926654D1FF063E46F190BC8CA91` | `_GATE_MODULE_PATH` lines 72–75; Gate call lines 2100–2141; same pattern as serial |
| E4 | RC2 serial runner (Stage 14 audited) | `GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | `41CBD73A79E7506940F26449FBE43E52CB5FF3F4222B1F7E31E45AFC2FB74CDD` | `_GATE_MODULE_PATH` lines 81–84; `gate = ExperimentGate()` line 1145; `data_version="v1.3.0-AC11"` line 1148; `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` line 1154; `critic_signoff=None, critic_id=None` lines 1156–1157 |
| E5 | RC2 parallel runner (Stage 14 audited) | `.../rc2_canonical_code/run_ac11_confirmatory_parallel.py` | `F5F1091EA2E22F15EFE67F25D35C14546ABA9482CB33EFA4536AB2FC30281AAC` | `gate = ExperimentGate()` line 1893; `data_version="v1.3.0-AC11"` line 1896; `critic_signoff=None, critic_id=None` lines 1904–1905 |
| E6 | `ac11_runner_common.py` (tracked) | `GITHUB_CLONE\02_SOURCE_CODE\ac11_runner_common.py` | Not individually hashed | `load_real_experiment_gate()` lines 936–958 (broken path); `load_real_hypothesis_registry()` lines 961–988 (broken paths); `get_runtime_provenance()` lines 995–1044; `verify_runtime_provenance_against_manifest()` lines 1076–1158 (manifest missing) |
| E7 | `ac11_runner_common.py` (Stage 14) | `.../rc2_canonical_code/ac11_runner_common.py` | Not individually hashed | No `load_real_experiment_gate` or `load_real_hypothesis_registry` functions; has `import_provenance_manifest()` (line 587) and `source_content_hash_files()` (line 617) |
| E8 | Gate (tracked) | `GITHUB_CLONE\02_SOURCE_CODE\gate\experiment_gate.py` | `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0` | `__init__` line 473 (`registry=None`); `can_run_confirmatory()` lines 486–728; check 3 critic lines 562–582; check 7 protocol line 616 (non-empty only); `CONFIRMATORY_STATUSES` line 126 |
| E9 | Gate (governance) | `GITHUB_CLONE\04_GOVERNANCE\experiment_gate.py` | `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0` | Byte-identical to E8 |
| E10 | Gate (external) | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | Same confirmatory logic as E8; additional exploratory state anchor (lines 189–264); blocked-entry hashing (lines 268–313) |
| E11 | Registry (tracked) | `GITHUB_CLONE\02_SOURCE_CODE\hypothesis_registry.py` | `776257065E1647A62AA04C92BF7BD7182943ADF5E54CE99FF215557DC7F61B08` | `REGISTRY_FIELDS` includes `independent_reviews`; different hash from external |
| E12 | Registry (external) | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` | `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` | `__init__(path)` line 139; `get_hypothesis()` line 329; `add_review()` lines 475–501 (review fields: `critic_id`, `verdict`, `comment`, `at` only) |
| E13 | Registry data | `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` | Not hashed | `AC-11-CI-COVERAGE` NOT present (searched via `Select-String` — no match) |
| E14 | RC2 static manifest | `GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json` | `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | 8 files; LF-normalized byte hashes; verified reproducible by Stage 14 |
| E15 | Top-level source manifest | `GITHUB_CLONE\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | `_manifest_hash = e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9 files incl. `hypothesis_registry.py`; different per-file hashes from RC2 manifest |
| E16 | Release Lock | `GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` | Not individually hashed | `code_version: v1.4.1-rc3`; `preregistration.sha256: 92ce9ada…`; binds to RC3 draft, NOT v1.4.0-AC11/RC2 |
| E17 | Manifest gate test | `GITHUB_CLONE\06_TESTS\test_manifest_gate.py` | Not individually hashed | `CODE_DIR = .../code/` (line 11, does not exist); gate path `CODE_DIR/../../../research_platform/...` (lines 150–153, does not exist) |
| E18 | Provenance test | `GITHUB_CLONE\06_TESTS\test_provenance.py` | Not individually hashed | Same `CODE_DIR` issue (line 21); release lock tests use `v1.4.1-rc3` and RC3 draft prereg (lines 209–212); CONFIG checks for v1.4.0 fields (lines 129–166) |
| E19 | `.gitattributes` | `GITHUB_CLONE\.gitattributes` | Not hashed | `* text=auto` — CRLF working tree, LF blobs |
| E20 | Git config | `GITHUB_CLONE` | `core.autocrlf = true` | CRLF checkout on Windows |

---

## 14. Explicit Read-Only Compliance Statement

This Stage 15 audit was conducted strictly read-only. Confirmed:

1. No Confirmatory A or B executed; seeds `555774268` and `2026112704` NOT consumed; no replacement seeds generated.
2. Protected Holdout not opened; Phase G not accessed.
3. `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes).
4. No code edited, created, or modified in `02_SOURCE_CODE/`, `rc2_canonical_code/`, or any other code directory.
5. No Release Lock created, activated, or modified.
6. No Research Status changed; `can_run_confirmatory` not changed.
7. No `critic_signoff` or `critic_id` changed in any runner.
8. No manifest generated, regenerated, or modified.
9. No statistical methods, acceptance criteria, DGP inventory, or thresholds changed.
10. No owner decisions OD-1 through OD-11 made or adjudicated.
11. No confirmatory seeds generated or consumed.
12. No development or confirmatory simulations executed.
13. Stage 8–14 documents NOT edited.
14. Frozen preregistration v1.4.0-AC11 NOT edited.
15. No critic review created, no critic appointed, no owner decision recorded.
16. This Stage 15 report is the only new artifact created (separate from Stage 8–14).

---

**End of Stage 15 report.** Original AC-11 PASS under frozen v1.4.0-AC11 remains the objective. No PASS manufactured; no acceptance criteria altered. The runtime Gate, Registry, and provenance chain cannot be established as conformant under the current configuration. All blockers documented above must be resolved before owner-authorized remediation can proceed.