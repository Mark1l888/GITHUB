# HYBRID 3.0 — STAGE 16: CANONICAL RC2 IDENTITY AND REMEDIATION AUTHORITY RECONCILIATION

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report (local):** `D:\ft_userdata\AC11_STAGE16_CANONICAL_IDENTITY_AND_REMEDIATION_AUTHORITY_AUDIT.md`  
**Report (GitHub target):** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE16_CANONICAL_IDENTITY_AND_REMEDIATION_AUTHORITY_AUDIT.md`  
**Package under audit:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Repository:** `Mark1l888/GITHUB` (audited local clone: `D:\ft_userdata\GITHUB_CLONE\`)  
**Frozen preregistration v1.4.0-AC11:** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md`  
**Frozen preregistration SHA-256:** `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` — **VERIFIED by primary recomputation** (PowerShell `Get-FileHash`, exact match)  
**RC2 manifest aggregate hash (frozen):** `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`  
**Stage 14 commit:** `2d5c5b80b2359c63eca35df8f3cc045f4883d295`  
**Stage 15 commit:** `67c5d2688d1fb7a48760af4ac001beebb5d4f811`  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY independent forensic audit  
**Stop file:** `user_data/autonomous_stop.txt` = `STOP` (6 bytes) — confirmed unmodified  
**Seeds:** `555774268` and `2026112704` — NOT consumed, NOT generated, NOT spent  

---

## 1. Executive verdict

**Stage 16 resolves the Stage 15 ambiguities from primary evidence. The system remains NO-GO. Genuine AC-11 PASS under frozen preregistration v1.4.0-AC11 is not achievable under the current configuration.**

### Central determination — the RC2 designation

Owner Decision D1 (binding, append-only Owner Decisions Log) designates the canonical RC2 code base as:

> `AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`

i.e. the directory **`D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`** — an **external local directory outside the `GITHUB_CLONE` git repository**. This corresponds to answer **D** (a different external local directory) in the task's designation options, **not** `02_SOURCE_CODE/` (option B) and not merely `rc2_canonical_code/` (option A).

The preregistration v1.4.0-AC11 (§0, §14, §20) corroborates D1: "Canonical code: RC2 (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`); ... code manifest hash `28913cf6…`." The designation is supported by an actual binding owner decision (D1), satisfying the requirement that designation not be inferred from a directory name, version string, timestamp, or report.

### The identity split (byte-level, recomputed)

Three source trees were inspected and every file hashed (raw bytes and LF-normalized bytes):

| Tree | Path | Identity | Matches RC2 manifest `28913cf6…`? |
|---|---|---|---|
| **T1 — designated RC2** | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` | RC2 (D1 designation) | **YES — all 8 files, raw LF bytes** |
| **T2 — `rc2_canonical_code/`** | `D:\ft_userdata\GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\` | RC2 content mirror (CRLF checkout of T1) | **YES — all 8 files, LF-normalized** |
| **T3 — `02_SOURCE_CODE/`** | `D:\ft_userdata\GITHUB_CLONE\02_SOURCE_CODE\` | **DIFFERENT identity** | **NO — 4 of 8 files diverge** |

- T1 and T2 are the **same code identity** (T2 is a CRLF working-tree checkout of T1; LF-normalized bytes are byte-identical to the manifest for all 8 files).
- T3 (`02_SOURCE_CODE/`, the active tracked directory in `GITHUB_CLONE main`) is a **different code identity**: `ac11_runner_common.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, and `stats_ac_ci.py` all have LF-normalized hashes that differ from the RC2 manifest. Only `dev_tasks.py`, `dgp_ac.py`, `run_main_wrapper.py`, and `stats_ac.py` match.

### Core contradiction

The designation (D1) points to RC2 code (T1/T2), **but the RC2 code itself is built for preregistration v1.3.0-AC11, not the frozen v1.4.0-AC11** (primary source verification, T1 `run_ac11_confirmatory.py`):
- `confirm_A = 2026112703` — the **consumed** seed (frozen v1.4.0-AC11 requires `555774268`)
- `data_version = "v1.3.0-AC11"` and `protocol = "AC11_PREREGISTRATION_V1_3_0_AC11.md"` (frozen requires v1.4.0-AC11)
- `critic_signoff = None`, `critic_id = None` (frozen §20 requires APPROVED)
- `code_version = "v1.3.0-AC11-rc1"`, `schema_version = "v1.3.0-AC11-rc2"`

So the **canonical code identity (RC2, manifest `28913cf6…`) and the governing preregistration (v1.4.0-AC11) are version-mismatched**. The designated RC2 is not wired to the frozen preregistration.

### Runtime and authority findings

- **Gate:** T1's `_GATE_MODULE_PATH` resolves to the **external** file `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (SHA-256 `4126F6A6…`), which exists — but it is **external, not version-controlled in git**, and differs from the tracked Gate copies (`02_SOURCE_CODE/gate/experiment_gate.py` and `04_GOVERNANCE/experiment_gate.py`, SHA-256 `D906F28B…`). T1 instantiates `gate = ExperimentGate()` with **no registry** (`self.registry = None`), so Gate check 1 (hypothesis registered) always fails → BLOCK. The `rc2_canonical_code/` (T2) and `02_SOURCE_CODE/` (T3) copies in `GITHUB_CLONE` resolve their Gate paths to non-existent locations.
- **Registry:** The external `hypotheses.jsonl` (`D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl`) contains only crypto-trading hypotheses; **`AC-11-CI-COVERAGE` is NOT registered**. The registry data store is external and **not version-controlled in git**. The tracked Registry (`02_SOURCE_CODE/hypothesis_registry.py`, SHA `77625706…`) differs from the external copy (`60D67909…`).
- **Manifests:** Three distinct manifests exist (RC2 8-file `28913cf6…`; top-level 9-file `e86c052e…` representing `02_SOURCE_CODE/`; RC3 Release Lock manifest). They are **not conflatable**. The RC2 manifest and top-level manifest are **not identical** (different `_manifest_hash`, different file counts, 4 of 8 shared per-file hashes differ).
- **Runtime provenance:** `source_content_hash_manifest()` hashes 7 modules from `sys.modules` (raw bytes, not normalized), omits `run_main_wrapper.py`, the Gate, and the Registry, and is **never compared against the RC2 manifest** at runtime. `verify_runtime_provenance_against_manifest()` looks for `AC11_SOURCE_MANIFEST_SHA256.json` which does not exist in either code directory.
- **Governance:** Research Status = PAUSED; `autonomous_stop.txt` = STOP; `can_run_confirmatory` = NOT ALLOW; independent critic signoff = PENDING. Conditions #6 (NOT SATISFIED), #7 (SCIENTIFICALLY UNCERTAIN), #9 (SATISFIED subject to reconciliation).

### Bottom line

RC2 is designated by binding owner decision D1, but the designated RC2 code identity is **not** the active tracked `02_SOURCE_CODE/` tree, the RC2 code is **not bound to the frozen v1.4.0-AC11 preregistration**, the runtime provenance closure is **incomplete and not compared to the manifest**, Gate/Registry are **not authoritatively wired**, `AC-11-CI-COVERAGE` is **not registered**, and no critic review exists. **Remediation requires owner decisions (which RC2 identity, new code identity if bytes change, critic appointment) before any technical change.** No fix, new identity, or simulation is performed in this stage.

---

## 2. Repository and commit provenance

### 2.1 Git repositories inspected

| Repository | Path | Role |
|---|---|---|
| `GITHUB_CLONE` (primary) | `D:\ft_userdata\GITHUB_CLONE\` | Local clone of `Mark1l888/GITHUB`; per Stage 15, the repository under audit |
| `GITHUB` | `D:\ft_userdata\GITHUB\` | Diverged clone (HEAD `1b9f244`, Stage 10); contains untracked scratch files |
| `gh_clone_GITHUB` | `D:\ft_userdata\gh_clone_GITHUB\` | Additional clone |
| `gh_mark1l888_github` | `D:\ft_userdata\gh_mark1l888_github\` | Additional clone |
| `gh_snapshot` | `D:\ft_userdata\gh_snapshot\` | Additional clone |

### 2.2 Commit positions (verified)

Reference | SHA | Description | Source
---|---|---|---
`origin/main` (GITHUB_CLONE) | `67c5d2688d1fb7a48760af4ac001beebb5d4f811` | Stage 15 commit | `git rev-parse origin/main`
Local `main` (GITHUB_CLONE) | `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` | Stage 13 commit | `git rev-parse HEAD`
Stage 14 commit | `2d5c5b80b2359c63eca35df8f3cc045f4883d295` | Stage 14 report | `git log`
Stage 15 commit | `67c5d2688d1fb7a48760af4ac001beebb5d4f811` | Stage 15 report | `git rev-parse origin/main`

`origin/main` is **ahead of local `main` by 2 commits** (`2d5c5b8` Stage 14 report, `67c5d26` Stage 15 report). Local main is behind and can be fast-forwarded.

### 2.3 Intervening commits (Stage 13 → Stage 15)

`git diff --stat dda4b9f51c8bf5fa6554c46f00eeedc59a79906d 2d5c5b80b2359c63eca35df8f3cc045f4883d295`:
- `.../AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md` — 648 insertions, 1 file

`git diff --stat 2d5c5b80b2359c63eca35df8f3cc045f4883d295 67c5d2688d1fb7a48760af4ac001beebb5d4f811`:
- `.../AC11_STAGE15_RUNTIME_GATE_REGISTRY_PROVENANCE_CLOSURE_AUDIT.md` — 683 insertions, 1 file

**No source code files in `02_SOURCE_CODE/` or `rc2_canonical_code/` changed between local main (Stage 13) and origin/main (Stage 15).** Only the two audit reports were added. The current `origin/main` SHA **equals the Stage 15 commit** (`67c5d26…`) specified in the task, confirming the task's commit anchors are consistent with the repository.

### 2.4 Preregistration SHA-256 (primary recomputation)

`Get-FileHash -Algorithm SHA256` on `AC11_PREREGISTRATION_V1_4_0_AC11.md`:
`F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` — exact match to the frozen value. **VERIFIED.**

### 2.5 Stop file

`D:\ft_userdata\user_data\autonomous_stop.txt` = `STOP` (6 bytes), exists, unmodified.

---

## 3. Binding RC2 designation analysis

### 3.1 Where RC2 is designated

The designation of RC2 appears in the following authoritative records:

| Record | Location | RC2 designation | Binding? |
|---|---|---|---|
| Owner Decision D1 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_OWNER_DECISIONS_LOG.md` (lines 19–36) | `AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` (release candidate RC2) as sole canonical code base | **YES — binding owner decision** |
| Preregistration v1.4.0-AC11 §0 | `.../AC11_PREREGISTRATION_V1_4_0_AC11.md` (line 9) | RC2 (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`); manifest hash `28913cf6…` | **YES — corroborates D1** |
| Preregistration v1.4.0-AC11 §20 | `.../AC11_PREREGISTRATION_V1_4_0_AC11.md` (row 6) | "Canonical code RC2 designated: DONE" | **YES — governance precondition** |
| Release Notes (RC2) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\AC11_RELEASE_NOTES.md` | RC2 = consistency respin of RC1; DEFECT-015 fixed; all 8 modules covered | Informational |
| Owner Decision D7 | Owner Decisions Log (lines 133–148) | Record code manifest hash `28913cf6…`; top-level manifest consistent with `code\SHA256_MANIFEST.json` | **YES** |

### 3.2 What D1 designates (exact text)

D1 — Canonical code (DEFECT-008), option taken **A**:

> Designate `AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` (release candidate RC2, consistency respin of RC1) as the sole canonical code base.

Consequences recorded in D1:
- RC2 source manifest `28913cf6…` recorded in execution manifest.
- RC2 ZIP SHA-256 `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c`.
- All 8 executable modules' file hashes match `code\SHA256_MANIFEST.json`.
- RC1 preserved read-only; `make_manifest.py` excluded (legacy helper).

### 3.3 Designation classification (task options A–E)

| Option | Determination | Evidence |
|---|---|---|
| A. Directory `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/` | **NOT the designated path.** T2 matches RC2 content (LF-normalized = manifest) but D1 designates the external `...-rc2-fixed\code\` path, not this audit-package directory. | D1 text; preregistration §0 |
| B. Active tracked directory `02_SOURCE_CODE/` | **NOT designated.** T3 is a different code identity (4 of 8 manifest files diverge). | D1; byte-level hash comparison (Section 4) |
| C. A specific commit or immutable file set | **NOT designated by commit.** D1 designates a directory path, not a commit. The manifest (`28913cf6…`) provides the immutable file-set anchor. | D1 text names a directory, not a SHA/commit |
| D. A different external local directory | **YES — this is the designation.** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` (external to `GITHUB_CLONE`). | D1 text; preregistration §0 workspace |
| E. Ambiguous or incomplete identity | **NO.** D1 is a concrete, binding owner decision naming a specific directory. The residual ambiguity is version mismatch (RC2 built for v1.3.0-AC11, not v1.4.0-AC11), not ambiguity of *which* tree is designated. | D1; primary source inspection |

**Conclusion:** RC2 **is** unambiguously designated by binding owner decision D1 as the external directory `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`. The designation is **not** ambiguous (option E rejected). The open issue is that the designated RC2 code is not bound to the frozen v1.4.0-AC11 preregistration (version/pin mismatch), which is a remediation-scope question, not a designation question.

---

## 4. Exact source-tree comparison

### 4.1 The three trees

| ID | Path | In git repo? | Relationship to RC2 manifest |
|---|---|---|---|
| **T1** | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` | No (external to `GITHUB_CLONE`) | **Designated RC2 (D1). All 8 raw bytes match manifest.** |
| **T2** | `D:\ft_userdata\GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\` | Yes (tracked) | Content mirror of T1 (CRLF checkout); LF-normalized = manifest for all 8. |
| **T3** | `D:\ft_userdata\GITHUB_CLONE\02_SOURCE_CODE\` | Yes (tracked, active on `main`) | **Different code identity.** 4 of 8 LF-normalized hashes diverge from manifest. |

### 4.2 Per-file hash table (raw working-tree SHA-256 vs LF-normalized SHA-256 vs manifest)

All hashes computed by primary recomputation (PowerShell SHA-256 over raw bytes and over CRLF→LF-normalized bytes). Manifest digests are LF-normalized (Git blob bytes).

| File | Manifest (LF) | T1 raw (designated RC2) | T1 norm | T2 raw (CRLF) | T2 norm | T3 raw (CRLF) | T3 norm | T1==Manifest? | T3==Manifest? |
|---|---|---|---|---|---|---|---|---|---|
| `ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | `df4ca44c…` (MATCH) | MATCH | `87995326…` | `df4ca44c…` (MATCH) | `41aeed66…` | `444338fd6741f55c…` | YES | NO |
| `dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` | `0088ce79…` (MATCH) | MATCH | `d5cf44fe…` | `0088ce79…` (MATCH) | `d5cf44fe…` | `0088ce79…` (MATCH) | YES | YES |
| `dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` | `dd2aa58c…` (MATCH) | MATCH | `95ac8876…` | `dd2aa58c…` (MATCH) | `95ac8876…` | `dd2aa58c…` (MATCH) | YES | YES |
| `run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | `f9601335…` (MATCH) | MATCH | `41cbd73a…` | `f9601335…` (MATCH) | `55a52969…` | `ddb5e58c782587e4…` | YES | NO |
| `run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | `88e1d4f4…` (MATCH) | MATCH | `f5f1091e…` | `88e1d4f4…` (MATCH) | `11998fc5…` | `6b1897858d944dc7…` | YES | NO |
| `run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` | `52d234be…` (MATCH) | MATCH | `73df39ac…` | `52d234be…` (MATCH) | `73df39ac…` | `52d234be…` (MATCH) | YES | YES |
| `stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` | `f0491342…` (MATCH) | MATCH | `fd22274d…` | `f0491342…` (MATCH) | `fd22274d…` | `f0491342…` (MATCH) | YES | YES |
| `stats_ac_ci.py` | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` | `c2840c37…` (MATCH) | MATCH | `79c3b683…` | `c2840c37…` (MATCH) | `973a4650…` | `e242a2947c577787…` | YES | NO |

**Byte-identity summary:**
- T1 = manifest for all 8 files (raw LF bytes). **T1 is the verified RC2 identity.**
- T2 = T1 content with CRLF line endings; LF-normalized = manifest for all 8. T2 and T1 are the **same code identity**.
- T3 matches T2 on `dev_tasks.py`, `dgp_ac.py`, `run_main_wrapper.py`, `stats_ac.py` (identical blobs in git). T3 **diverges** from T2/T1 on `ac11_runner_common.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `stats_ac_ci.py`.
- T1 working tree is LF-native (0 CRLF pairs); T2 and T3 working trees are CRLF (635–2457 CRLF pairs per file). Raw CRLF hashes differ from LF-normalized manifest digests; this is expected (Git stores LF).

### 4.3 Git blob SHAs (origin/main = `67c5d26…`)

**T2 (`rc2_canonical_code/`) tracked blobs:**

| File | Git blob SHA |
|---|---|
| `SHA256_MANIFEST.json` | `0aefbcf6fc41d51870408435f7aff50a0d642714` |
| `ac11_runner_common.py` | `80286df50bdb9802c806a0d17cbd9ebcb589f52f` |
| `dev_tasks.py` | `891858edf1415e52e26c2d3ddf03d3b7bbfc8949` |
| `dgp_ac.py` | `b5ae1df9c14fef458378e701be7c5a7471adbc6c` |
| `make_manifest.py` | `77d8f97819cdd3adeb91940c9b38fdce47985683` |
| `run_ac11_confirmatory.py` | `596f0a6396ed41444e430b767df4125fc45f131d` |
| `run_ac11_confirmatory_parallel.py` | `1844672fdc98713a742d55b056d5e35f1b64ee21` |
| `run_main_wrapper.py` | `8de59e3dba09ffd923aaeaa762521c039bab33a0` |
| `stats_ac.py` | `cdcf5795c295e4c821200e4898752369162050af` |
| `stats_ac_ci.py` | `d312ea43c93aea8ae66245c4734394ade0998f58` |

**T3 (`02_SOURCE_CODE/`) tracked blobs:**

| File | Git blob SHA | Same as T2? |
|---|---|---|
| `ac11_runner_common.py` | `17c6a58963ee1b3bac733afc28afde6fc36316ee` | NO |
| `dev_tasks.py` | `891858edf1415e52e26c2d3ddf03d3b7bbfc8949` | YES |
| `dgp_ac.py` | `b5ae1df9c14fef458378e701be7c5a7471adbc6c` | YES |
| `gate/experiment_gate.py` | `7361ea9d5da197e2e112d01523f0f5faa3fed5d3` | (T2 has no `gate/`) |
| `gate/gate_token.py` | `7414184141db33e94fe52286c56b50c12ffbcb1c` | (T2 has no `gate/`) |
| `hypothesis_registry.py` | `899ce2abe95a6ad0e28f49d499d33a2e03eca07e` | (T2 has no registry file) |
| `make_manifest.py` | `77d8f97819cdd3adeb91940c9b38fdce47985683` | YES |
| `run_ac11_confirmatory.py` | `c9199b798e1f0e34096b45c2f4805c2e51ca8f2d` | NO |
| `run_ac11_confirmatory_parallel.py` | `e2fed7d726f5ab62acee58a4781e6f28e0a0b75f` | NO |
| `run_main_wrapper.py` | `8de59e3dba09ffd923aaeaa762521c039bab33a0` | YES |
| `stats_ac.py` | `cdcf5795c295e4c821200e4898752369162050af` | YES |
| `stats_ac_ci.py` | `95ed1e24ad1a15560f2722d6e1bf3930a5809cac` | NO |

T1 (external) has **no Git blob SHA** (outside any git repository). Its identity is established solely by content hash = manifest digest.

### 4.4 Version labels baked into each tree (primary source)

| Tree | `code_version` | `schema_version` | `confirm_A` seed | `data_version` / `protocol` |
|---|---|---|---|---|
| T1 (`run_ac11_confirmatory.py` line 145–146, 126) | `v1.3.0-AC11-rc1` | `v1.3.0-AC11-rc2` | `2026112703` (CONSUMED) | v1.3.0-AC11 / `AC11_PREREGISTRATION_V1_3_0_AC11.md` |
| T2 (`rc2_canonical_code/`) | `v1.1.1-AC11` / `v1.3.0-AC11-parallel-r1` (docstrings) | — | `2026112703` | hardcoded `v1.3.0-AC11` / v1.3.0 prereg |
| T3 (`02_SOURCE_CODE/`) | `v1.4.1-rc1` (docstring) | — | — | CONFIG references v1.4.0-AC11 but Gate never reached |

T1 and T2 are both built for v1.3.0-AC11. T3 references v1.4.0-AC11 in CONFIG but is a different code identity and its Gate path does not resolve.

### 4.5 Findings on interchangeability (Audit A1)

**The two runner families are NOT interchangeable.**
- T1/T2 (RC2 identity) and T3 (`02_SOURCE_CODE/`) differ in 4 of 8 manifest files.
- T1/T2 gate path resolves to `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (external, exists); T3 gate path resolves to `D:\research_platform\...` (does not exist); T2 gate path resolves to `D:\ft_userdata\GITHUB_CLONE\research_platform\...` (does not exist).
- T1/T2 instantiate `gate = ExperimentGate()` with no registry; T3 passes `registry=load_real_hypothesis_registry()` (whose paths also do not resolve for T3).
- T1/T2 hardcode `data_version="v1.3.0-AC11"`; T3 reads `CONFIG["preregistration_version"]`.

Do not label `02_SOURCE_CODE/` as part of RC2 merely because it contains v1.4.0 configuration. Do not label `rc2_canonical_code/` as authoritative merely because it contains `SHA256_MANIFEST.json`. **Only D1 + content-hash match to the manifest establishes RC2 identity.**

---

## 5. Eight-file manifest verification

### 5.1 Manifests distinguished

| Manifest | Path | `_manifest_hash` | File count | Represents | Frozen prereg ref? | Runner reads? | Release Lock refs? |
|---|---|---|---|---|---|---|---|
| RC2 code manifest | `...-rc2-fixed\code\SHA256_MANIFEST.json` (T1) | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | 8 | RC2 executable code | **YES** (§0, §14, D1, D7) | No (static artifact) | No |
| RC2 code manifest (mirror) | `GITHUB_CLONE\...\rc2_canonical_code\SHA256_MANIFEST.json` (T2) | `28913cf6…` | 8 | RC2 executable code | YES (same artifact) | No | No |
| Top-level source manifest | `GITHUB_CLONE\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9 (incl. `hypothesis_registry.py`) | `02_SOURCE_CODE/` (T3) | No | No | **YES** (`source_manifest.sha256 = e86c052e…`) |
| RC3 Release Lock manifest | inside `AC11_RELEASE_LOCK.json` | `e86c052e…` | references top-level | RC3 draft | No | No | YES (the lock itself) |

The RC2 eight-file manifest and the top-level nine-file manifest are **not identical**: different `_manifest_hash` (`28913cf6…` vs `e86c052e…`), different file counts (8 vs 9), and different per-file hashes for 4 of 8 shared files (`ac11_runner_common.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `stats_ac_ci.py`). D7's claim that they match is **not supported by the actual bytes** — the top-level manifest represents T3, the RC2 manifest represents T1/T2.

### 5.2 Per-file hash verification (primary recomputation)

All 8 RC2 manifest entries verified against T1 (designated RC2) raw LF bytes — **exact match for all 8** (table in Section 4.2). T1 raw hashes equal manifest digests because T1 is LF-native (0 CRLF pairs). T2 LF-normalized hashes also equal manifest digests for all 8. Git blob contents (LF) correspond to the same digests.

`_manifest_hash` recomputation (documented algorithm: sort 8 per-file hex digests alphabetically by filename, concatenate each UTF-8 digest + `b"\0"`, SHA-256):
- Result: `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`
- Recorded: `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`
- **Match: TRUE** (independently reproduced; consistent with Stage 14 §3).

### 5.3 Git blob vs raw working-tree bytes

- `.gitattributes`: `* text=auto`; `core.autocrlf: true`. Git stores LF blobs; Windows checkout produces CRLF.
- T1 is LF-native (raw = manifest). T2/T3 are CRLF checkouts (raw ≠ manifest; LF-normalized = manifest).
- The runtime `source_content_hash_manifest()` reads **raw bytes** (`open(fp,"rb").read()`) without normalization, so on a CRLF checkout it would produce different values than the LF-normalized manifest. No runtime normalization or CRLF rejection exists.

### 5.4 Manifest membership of make_manifest.py

`make_manifest.py` is present in T1 and T2 but **not** in the 8-file manifest (correctly excluded per D1/D7 as a legacy standalone helper). T3 also contains `make_manifest.py` (same blob as T2).

---

## 6. Runtime dependency closure

### 6.1 Dependency table (designated RC2 / T1)

| Component | Runtime required? | In current 8-file manifest? | Exact source identity known? | Authority to include |
|---|---|---|---|---|
| `ac11_runner_common.py` | Yes (shared orchestration, STOP guard, provenance) | Yes | Yes (T1, matches manifest) | OWNER (D1 designation) |
| `dev_tasks.py` | Yes (dev task registry) | Yes | Yes | OWNER |
| `dgp_ac.py` | Yes (DGP registry, RNG) | Yes | Yes | OWNER |
| `run_ac11_confirmatory.py` | Yes (serial runner) | Yes | Yes | OWNER |
| `run_ac11_confirmatory_parallel.py` | Yes (parallel runner; defines hash functions) | Yes | Yes | OWNER |
| `run_main_wrapper.py` | Yes (wrapper entrypoint) | Yes | Yes | OWNER |
| `stats_ac.py` | Yes (HAC methods) | Yes | Yes | OWNER |
| `stats_ac_ci.py` | Yes (CI coverage methods) | Yes | Yes | OWNER |
| Experiment Gate | Yes (fail-closed `can_run_confirmatory`) | **No** | Yes (external `D:\ft_userdata\research_platform\...`, SHA `4126F6A6…`) | OWNER / ambiguous (external, not versioned) |
| Hypothesis Registry | Yes (hypothesis lookup, critic reviews) | **No** | Yes (external `D:\ft_userdata\research_platform\...`, SHA `60D67909…`) | OWNER / ambiguous (external, not versioned) |
| Registry data (`hypotheses.jsonl`) | Yes (hypothesis store) | **No** | Yes (external, not versioned, `AC-11-CI-COVERAGE` absent) | OWNER / governance |
| `make_manifest.py` | No (legacy helper, not imported) | No (excluded) | Yes | N/A — not a runtime dependency |

### 6.2 Is the 8-file list sufficient for the complete executable closure?

**No.** The eight-file manifest covers the 8 executable modules but **omits** the Experiment Gate, the Hypothesis Registry, and the registry data store — all of which are runtime-required for confirmatory execution (Gate `can_run_confirmatory` is a hard precondition; hypothesis registration is Gate check 1). The manifest also does not include configuration files affecting execution beyond the code itself, nor `run_main_wrapper.py`'s external dependencies.

Per the mandatory distinction: runtime dependencies (Gate, Registry, hypotheses.jsonl) are distinct from verification artifacts (tests, documentation). The Gate and Registry are runtime dependencies and are **not** in the manifest.

### 6.3 Runtime hash design (source_content_hash_*) — primary source

`source_content_hash_manifest()` (T1 `run_ac11_confirmatory_parallel.py` lines 268–315):
- Hashes modules from `sys.modules`: `ac11_runner_common`, `dgp_ac`, `stats_ac_ci`, `stats_ac`, `dev_tasks`, `run_ac11_confirmatory_parallel` (self), plus `run_ac11_confirmatory` **only if in `sys.modules`**.
- Reads **raw bytes** from `module.__file__` (no CRLF→LF normalization).
- Sorted by module name; each content hash + `b"\0"`.
- FAIL-CLOSED if a required module is not imported or has no file.

`source_content_hash_preregistration()` (line 318–331):
- Resolves `STAGING_WORKSPACE / "AC11_PREREGISTRATION_V1_3_0_AC11.md"` — **v1.3.0**, not frozen v1.4.0-AC11. For T1, `STAGING_WORKSPACE` = `...-rc2-fixed\`, and `AC11_PREREGISTRATION_V1_3_0_AC11.md` **exists** there (it would hash the wrong document).

`source_content_hash_full()` (line 334–378): same modules as manifest, returns dict with full paths as keys + `_manifest_hash`. Available but **not called** in the canonical confirmation path.

`source_content_hash_files()` (T1 `ac11_runner_common.py` line 617–631): caller-supplied file paths, raw bytes, path-sorted, content + `b"\0"` per file.

`source_hash()` (line 243–265): DEPRECATED, path-dependent, mixes `STAGING_ROOT` and `AC2025_CODE`, only 4 files.

### 6.4 Hash design verdict

| Question | Answer |
|---|---|
| Which exact files are hashed? | 6–7 modules from `sys.modules` (manifest function); `run_main_wrapper.py` excluded |
| How paths resolved? | Via `module.__file__` (actual import source), not hardcoded paths |
| Can `sys.modules` select an unintended source? | Yes — any imported module matching an expected name is hashed; a stale copy imported first (e.g., from `AC2025_CODE`) would be hashed instead of RC2 |
| Serial includes serial runner? | Only `if "run_ac11_confirmatory" in sys.modules` (serial runner imports this function from parallel, so it is present in serial context) |
| Parallel includes parallel runner? | Yes (self) |
| Gate and Registry included? | **No** |
| `run_main_wrapper.py` included? | **No** |
| Source bytes normalized? | **No** (raw bytes) |
| Output compared to immutable identity anchor? | **No** — no comparison against `SHA256_MANIFEST.json` (`28913cf6…`) at runtime |

**Runtime hash is INCOMPLETE, dynamically variable (depends on `sys.modules` import order and which copies are imported), NOT tied to the canonical manifest, and merely diagnostic.** It is not compared against the frozen RC2 identity.

### 6.5 `verify_runtime_provenance_against_manifest()` (T1 ac11_runner_common.py)

This function **does not exist in T1** (the designated RC2 `ac11_runner_common.py` is 635 lines and contains `import_provenance_manifest`, `source_content_hash_files`, but **no** `verify_runtime_provenance_against_manifest`, no `load_real_experiment_gate`, no `load_real_hypothesis_registry`). Those functions exist only in T3 (`02_SOURCE_CODE/ac11_runner_common.py`, 51197 bytes), per Stage 15 lines 936–1158. In T3, the function looks for `AC11_SOURCE_MANIFEST_SHA256.json` next to the runner — which does not exist in either `02_SOURCE_CODE/` or `rc2_canonical_code/` — so it raises `SystemExit` before any comparison.

**No runtime provenance comparison against the RC2 manifest exists in the designated RC2 (T1).**

---

## 7. Gate and Registry authority

### 7.1 Gate — all implementations

| Implementation | Path | SHA-256 | Version-controlled? | Referenced by T1 runner? | Path resolves? |
|---|---|---|---|---|---|
| External Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | **No** (outside git) | **YES** — T1 `_GATE_MODULE_PATH` resolves here | YES (exists) |
| Tracked Gate | `GITHUB_CLONE\02_SOURCE_CODE\gate\experiment_gate.py` | `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0` | Yes | No (T1 path points external) | N/A for T1 |
| Governance Gate | `GITHUB_CLONE\04_GOVERNANCE\experiment_gate.py` | `D906F28BA455ED4D49E58BACBB3A81EFB2C3E1D509BC7D0BF56DE9ABBEED54D0` | Yes | No | N/A |

The two tracked copies are byte-identical to each other; both differ from the external copy. The external Gate has additional exploratory state anchor (lines 189–264) and blocked-entry hashing (lines 268–313) not in the tracked copies. **Neither Gate binds the review to the frozen preregistration, code identity, or manifest hash.** Both check only `protocol.strip() != ""` for the protocol check (check 7).

### 7.2 Which Gate is authoritative

- The **designated RC2 (T1)** references the **external Gate** at `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` — its `_GATE_MODULE_PATH` resolves there and the file exists. So the Gate actually loaded by the designated RC2 is the **external, non-version-controlled** copy.
- The **tracked Gate** (`02_SOURCE_CODE/gate/`) is version-controlled but is **not referenced** by T1's resolved path (T1 points external). For T2 (`rc2_canonical_code/`) and T3 (`02_SOURCE_CODE/`) in `GITHUB_CLONE`, the resolved Gate paths do **not** exist at all.

**There is no single authoritative, version-controlled Gate wired to the designated RC2.** The Gate T1 would load is external and unversioned; the tracked Gate is version-controlled but not on T1's load path. This is an unresolved authority ambiguity requiring owner decision (which Gate/Registry implementation is authoritative — Stage 15 OD-C).

### 7.3 Registry — all implementations

| Implementation | Path | SHA-256 | Version-controlled? | `AC-11-CI-COVERAGE` in data? |
|---|---|---|---|---|
| External Registry | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` | `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` | **No** (outside git) | N/A (code only) |
| External registry data | `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` | not hashed | **No** (outside git) | **NO** — `AC-11-CI-COVERAGE` absent |
| Tracked Registry | `GITHUB_CLONE\02_SOURCE_CODE\hypothesis_registry.py` | `776257065E1647A62AA04C92BF7BD7182943ADF5E54CE99FF215557DC7F61B08` | Yes | N/A (code only) |

The external `hypotheses.jsonl` contains only crypto-trading hypotheses (HYP-XSM-001, HYP-001, HYP-TSM-001, HYP-FUNDING-001, etc.); **`AC-11-CI-COVERAGE` is NOT present** (primary `Select-String`/read confirmation, Section 2 of Stage 15 re-verified). The Registry data store is **external, not version-controlled in git**, and not canonical for AC-11.

### 7.4 T1 Gate wiring (primary source)

T1 `run_ac11_confirmatory.py`:
- Line 81–84: `_GATE_MODULE_PATH` = `.../research_platform/experiment_engine/experiment_gate.py` → resolves to `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (**exists**)
- Lines 86–96: loads Gate by file path; `_HAS_EXPERIMENT_GATE = True` if path exists
- Line 1140: `if not _HAS_EXPERIMENT_GATE: raise SystemExit(...)`
- Line 1145: `gate = ExperimentGate()` — **no registry argument** → `self.registry = None`
- Lines 1146–1164: `gate.can_run_confirmatory(hypothesis_id="AC-11-CI-COVERAGE", data_version="v1.3.0-AC11", protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md", critic_signoff=None, critic_id=None, ...)`

With `self.registry = None`, Gate check 1 (hypothesis registered) returns `(False, "no registry configured")` → BLOCK. Even if a registry were present, `AC-11-CI-COVERAGE` is not in `hypotheses.jsonl` → `HypothesisNotFoundError`. And `critic_signoff=None, critic_id=None` fail check 3.

### 7.5 Gate authority verdict

**No Gate source is both authoritative and version-controlled.** The designated RC2 loads an external, unversioned Gate; the tracked Gate is version-controlled but not on the RC2 load path. Gate always BLOCKs under current wiring (no registry, wrong version pins, no critic signoff). The Gate does not bind the review to code/prereg/manifest identity (trust-control gap, not a frozen §20 requirement per se, but a genuine provenance gap).

---

## 8. Critic appointment and verdict authority

### 8.1 Binding requirements

| Requirement | Source | Status |
|---|---|---|
| Independent critic signoff = APPROVED | Prereg v1.4.0-AC11 §20 row 4 | PENDING |
| `critic_signoff == "APPROVED"` | §20 row 4 / Gate check 3 | PENDING (runner passes None) |
| Non-empty `critic_id` | §20 row 4 / Gate check 3 | PENDING (runner passes None) |
| `critic_id` matches an approved review | §20 row 4 / Gate check 3 | PENDING (no `AC-11-CI-COVERAGE` hypothesis, no reviews) |
| Independently appointed critic | Owner Decision OD-3; D9 | PENDING |

### 8.2 Division of authority (explicit)

1. **Who appoints the independent critic?** The **owner** (OD-3 / D9: owner appoints; OpenCode does not and cannot approve).
2. **Who performs the technical review?** The **independent critic** (external party — per D9, "transferred to ChatGPT/OpenAI for separate verification"). OpenCode is explicitly prohibited from self-assigning `critic_signoff=APPROVED` or mimicking an independent auditor.
3. **Who issues the verdict?** The **independent critic independently** — APPROVED, REQUIRES_REVISION, or REFUTED. The owner **cannot** guarantee or manufacture the verdict.
4. **Who records the verdict?** The **registry** (`HypothesisRegistry.add_review()` stores `critic_id`, `verdict`, `comment`, `at` on the hypothesis's `independent_reviews`). The review schema does **not** store review target, code SHA-256, preregistration SHA, manifest hash, or signature (trust-control gap).
5. **Who may supply the verdict to the Gate?** The **runner** supplies `critic_signoff` and `critic_id` as arguments to `gate.can_run_confirmatory()`; the Gate validates them against the registry's approved reviews.
6. **Can an owner or OpenCode create or override APPROVED?** **No.** D9 explicitly prohibits self-approval; the Gate requires a real APPROVED review with matching `critic_id` in the registry. There is no code path that sets `critic_signoff = "APPROVED"` internally.
7. **What does the current registry actually validate?** Nothing for AC-11 — `AC-11-CI-COVERAGE` is not registered, no reviews exist, and T1 passes `gate = ExperimentGate()` with no registry.
8. **Frozen protocol vs governance vs optional trust architecture:** §20 requires critic APPROVED (frozen). OD-3 requires independent appointment (binding governance). Binding the review to code hash/prereg SHA/manifest hash/signature is **optional trust architecture** (not in frozen §20, not implemented in Gate). These must not be promoted to §16/§20 conditions, nor demoted from binding governance to optional.

**Mandatory distinction:** owner appointment is not owner approval. The critic independently determines whether the final artifacts merit APPROVED.

---

## 9. Stage 15 errata adjudication (Audit E)

| # | Stage 15 statement | Classification | Evidence (Stage 16 primary recomputation) | Corrected formulation |
|---|---|---|---|---|
| 1 | Audit D2 marks `02_SOURCE_CODE/` modules as being inside RC2 | **INCORRECT** | `02_SOURCE_CODE/` (T3) diverges from RC2 manifest on 4 of 8 files (`ac11_runner_common.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `stats_ac_ci.py`). D1 designates external `...-rc2-fixed\code\` (T1), not `02_SOURCE_CODE/`. | `02_SOURCE_CODE/` is a different code identity; its modules are not members of the RC2 manifest merely by being loaded. Only T1/T2 match manifest `28913cf6…`. |
| 2 | Audit D1 lists RC2 manifest but says Git blob identities were not independently verified | **PARTIALLY CORRECT** | Stage 15 did not perform blob lookups; Stage 16 retrieved all Git blob SHAs from `git ls-tree origin/main` (Section 4.3) and verified T1 raw bytes = manifest for all 8. | Git blob identities for T2 are now verified; T1 (external) has no Git blob SHA, identity established by content hash = manifest. |
| 3 | Audit D3 describes a missing `AC11_SOURCE_MANIFEST_SHA256.json`, while the separate `SHA256_MANIFEST.json` exists | **PARTIALLY CORRECT** | `AC11_SOURCE_MANIFEST_SHA256.json` DOES exist: at T1 root (`...-rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json`, identical to RC2 manifest `28913cf6…`) and at `GITHUB_CLONE\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` (`e86c052e…`, represents T3). It does NOT exist inside `02_SOURCE_CODE/` or `rc2_canonical_code/`. The two manifests are different (`28913cf6…` vs `e86c052e…`). | `AC11_SOURCE_MANIFEST_SHA256.json` exists (T1 root + top-level) but is distinct from `code\SHA256_MANIFEST.json`; they represent different trees (T1 vs T3) and must not be conflated. |
| 4 | Audit F labels tracked `02_SOURCE_CODE/` runners as active but also describes `rc2_canonical_code/` as RC2 | **PARTIALLY CORRECT** | `02_SOURCE_CODE/` (T3) is active/tracked but is a different identity (4/8 files diverge). `rc2_canonical_code/` (T2) matches RC2 content (LF-normalized = manifest) but is a CRLF checkout mirror of T1, not the designated path itself. | `02_SOURCE_CODE/` is active tracked code but a different identity; `rc2_canonical_code/` matches RC2 content but D1 designates the external `...-rc2-fixed\code\` path. |
| 5 | Audit B describes both `ExperimentGate(registry=registry, ...)` and `ExperimentGate()` constructions; establish which belongs to which source copy | **PARTIALLY CORRECT** | T1/T2 (RC2 identity): `gate = ExperimentGate()` (no registry). T3 (`02_SOURCE_CODE/`): `gate = ExperimentGate(registry=registry, ...)` with `load_real_hypothesis_registry()` whose paths do not resolve for T3. | T1/T2 use `ExperimentGate()` with no registry; T3 uses `ExperimentGate(registry=...)`. Neither is fully wired (T1's registry=None always BLOCKs; T3's registry path doesn't resolve). |
| 6 | Audit C calls critic appointment a binding governance requirement; verify exact OD-3/D9 language | **CORRECT** | D9: "Require independent critic signoff = APPROVED"; "This agent does NOT and cannot APPROVE critic signoff." OD-3: appoint independent critic. §20 row 4: Independent critic signoff = APPROVED. | Confirmed: critic appointment is binding governance (OD-3/D9), but appointment ≠ approval; the critic independently issues the verdict. |
| 7 | Audit C's owner/critic responsibility boundary must be explicit | **UNRESOLVED in Stage 15** | D9 and OD-3 establish owner appoints, critic verdicts independently. No code enforces critic independence (Gate accepts any `critic_id` matching an approved review). | Explicit: owner appoints critic; critic independently issues APPROVED/REFUTED/REQUIRES_REVISION; owner and OpenCode cannot override APPROVED (Section 8.2). |
| 8 | Recovery graph R2 must review the final immutable source identity, not merely depend on critic appointment | **CORRECT (needs reordering)** | Stage 15 graph R2 depended only on OD-B (critic appointment); the review must occur after final source bytes are frozen (Section 10). | Reorder: final source identity fixed → manifest → self-audit → critic review of exact final identity. |
| 9 | The graph must contain separate §20 preflight and Gate ALLOW checkpoints | **CORRECT** | Stage 15 graph merged governance and Gate; §20 preconditions (Research Status, STOP, `can_run_confirmatory`, critic, SHA, RC2, seeds) are distinct from the Gate evaluation. | Separate checkpoints: §20 preflight (all 7 preconditions) and Gate `can_run_confirmatory = ALLOW`. |
| 10 | No owner decision can force a critic verdict | **CORRECT** | D9 prohibits self-approval; Gate requires registry-backed APPROVED review with matching `critic_id`; owner cannot manufacture verdict. | Confirmed and restated in Section 8. |

---

## 10. Corrected recovery dependency graph (Audit D)

The Stage 15 graph has unresolved ordering/authority issues (R2 depends only on critic appointment, not final source; no separate §20 preflight; code designation/Release Lock/Gate/execution not fully distinct). Corrected graph below is **a proposal for analysis, not an authorization.**

### Phase A — Owner authority (no technical change)

| Step | Depends on | Task | Authority |
|---|---|---|---|
| A1 | None | Determine whether protocol-preserving remediation is authorized | Owner |
| A2 | A1 | Resolve which existing source identity (if any) is designated canonical RC2 | Owner (D1 already designates T1; confirm or re-designate) |
| A3 | A2 | Determine whether any proposed byte change requires a new code identity designation | Owner |
| A4 | A2 | Appoint an independent critic, without determining the critic's verdict | Owner (OD-3) |

### Phase B — Technical remediation (after owner authorization)

| Step | Depends on | Task |
|---|---|---|
| B1 | A1 | Implement approved technical changes (one canonical source tree) |
| B2 | B1 | Resolve one canonical source tree (T1/T2 vs T3) |
| B3 | B1 | Resolve Gate and Registry source identities (tracked vs external; version-control) |
| B4 | B3 | Register `AC-11-CI-COVERAGE` hypothesis only through an authorized registry operation |
| B5 | B2 | Fix provenance closure and test paths only within approved scope |
| B6 | B5 | Run permitted non-confirmatory regression tests |
| B7 | B6 | Freeze final source bytes |

### Phase C — Final source identity

| Step | Depends on | Task |
|---|---|---|
| C1 | B7 | Generate the final manifest exactly once after all source changes |
| C2 | C1 | Independently verify all source hashes and aggregate hash |
| C3 | C2 | Verify every executable dependency is represented (incl. Gate, Registry) |
| C4 | C3 | Record the final source identity |
| C5 | C4 | Obtain owner designation of final identity if required (A3) |

### Phase D — Independent review and self-audit

| Step | Depends on | Task |
|---|---|---|
| D1 | C5 | Independent self-audit against final source bytes (§16 #6) |
| D2 | D1, A4 | Independent critic reviews exact final source identity + frozen preregistration |
| D3 | D2 | Critic independently issues APPROVED / REQUIRES_REVISION / REFUTED |
| D4 | D3 | Store the actual review record without altering its verdict |
| D5 | D4 | Verify critic identity and review provenance |

Critic review must occur **after** final source identity is fixed. Any subsequent source change invalidates the prior review for the changed identity if binding rules require exact-source review.

### Phase E — Release and governance

| Step | Depends on | Task |
|---|---|---|
| E1 | D4, C5 | Create Release Lock only after final source identity and required reviews complete |
| E2 | E1 | Independently verify Release Lock against frozen preregistration and final manifest |
| E3 | E2 | Perform formal §20 preflight (7 preconditions) |
| E4 | E3 | Evaluate Gate (`can_run_confirmatory`) |
| E5 | E4 | Gate must return ALLOW |

### Phase F — Execution authorization (separate owner authorizations)

| Step | Depends on | Task |
|---|---|---|
| F1 | E5 | Separate owner authorization for Confirmatory A |
| F2 | F1 | Confirmatory A execution (seed `555774268`) |
| F3 | F2 | Separate owner authorization for Confirmatory B |
| F4 | F3 | Confirmatory B execution (seed `2026112704`) |

### Phase G — Final adjudication

| Step | Depends on | Task |
|---|---|---|
| G1 | F4 | Independent review of all results |
| G2 | G1 | Resolve condition #7 interpretation under frozen protocol |
| G3 | G2 | Adjudicate all nine §16 criteria |
| G4 | G3 | Claim AC-11 PASS only if every conjunctive criterion is genuinely satisfied |

### 10.1 Reordering justifications

1. **Critic review after final source identity:** Stage 15 R2 depended only on OD-B (appointment). Corrected: D2/D3 review the exact final frozen source identity (D2/D3 depend on C5). Source changes after review invalidate the review for the changed identity.
2. **Separate §20 preflight checkpoint:** E3 is a distinct formal checkpoint before Gate evaluation (E4), separating governance preconditions from the Gate's technical verdict.
3. **Release Lock after reviews:** E1 depends on D4 and C5 — Release Lock is created only after final source identity and critic review, not before.
4. **Owner authority (A) fully separated from technical remediation (B):** No technical change before owner authorization (A1) and code identity resolution (A2).
5. **Separate owner authorizations for A and B:** F1 and F3 are distinct, as required by D8 (two-series principle, independent seeds).

---

## 11. Decision-ready blocker inventory (Audit F)

| ID | Blocker | Current evidence | Frozen requirement? | Governance requirement? | Owner decision needed? | Technical remediation needed? | Blocks execution? | Blocks original PASS? |
|---|---|---|---|---|---|---|---|---|
| BLK-01 | Ambiguous canonical source identity (two runner families; T1 vs T2 vs T3) | T3 (`02_SOURCE_CODE/`) diverges from RC2 manifest on 4/8 files; D1 designates external T1 | Yes (§20: canonical code RC2 designated) | Yes (§20 row 6) | Yes (confirm/re-designate RC2) | Yes (unify one tree) | Yes | Yes |
| BLK-02 | RC2 code bound to v1.3.0-AC11, not frozen v1.4.0-AC11 | T1 CONFIG: `confirm_A=2026112703` (consumed), `data_version=v1.3.0-AC11`, `code_version=v1.3.0-AC11-rc1` | Yes (§2 elements, §14, §20) | Yes | Yes (new code identity if bytes change) | Yes (re-pin versions/seeds) | Yes | Yes |
| BLK-03 | Incomplete provenance closure (Gate, Registry, `run_main_wrapper.py` omitted) | `source_content_hash_manifest()` omits Gate/Registry/`run_main_wrapper`; not compared to manifest | Yes (§14 SHA-256, checkpoint/resume provenance) | Yes (fail-closed provenance) | Yes (scope of closure) | Yes (include all deps) | Yes | Yes |
| BLK-04 | Runtime hash not compared to frozen RC2 manifest | No code compares `source_content_hash_manifest()` output to `28913cf6…` | Yes (§14) | Yes | No | Yes | Yes | Yes |
| BLK-05 | Missing registry hypothesis `AC-11-CI-COVERAGE` | External `hypotheses.jsonl` lacks it (primary read confirmed) | Yes (Gate check 1: hypothesis registered) | Yes | Yes (authorized registry op) | Yes (register hypothesis) | Yes | Yes |
| BLK-06 | Missing critic approval (APPROVED) | `critic_signoff=None`, `critic_id=None`; signoff PENDING | Yes (§20 row 4) | Yes (OD-3, D9) | Yes (appoint critic; critic verdicts independently) | No (critic action) | Yes | Yes |
| BLK-07 | Missing independent self-audit (§16 #6) | No self-audit artifact found (exhaustive search) | Yes (§16 element 6) | No | No | Yes (produce self-audit) | Yes | Yes |
| BLK-08 | Gate/Registry authority unresolved (external vs tracked; unversioned) | T1 loads external Gate (`4126F6A6…`); tracked Gate (`D906F28B…`) not on load path; Registry external/unversioned | Yes (Gate is hard precondition) | Yes | Yes (OD-C: which implementation authoritative) | Yes (wire authoritative Gate/Registry) | Yes | Yes |
| BLK-09 | Release Lock binds to RC3 draft, not v1.4.0-AC11/RC2 | Lock: `code_version=v1.4.1-rc3`, `protocol=v1.4.1-RC3-DRAFT`, `source_manifest.sha256=e86c052e…` (top-level, not RC2 `28913cf6…`) | Yes (release identity aligned to prereg) | Yes | Yes (regenerate lock after remediation) | Yes | Yes | Yes |
| BLK-10 | Broken test paths (`CODE_DIR` = non-existent `…/code/`) | `test_manifest_gate.py`/`test_provenance.py` `CODE_DIR` resolves to non-existent dir | No (verification artifact) | No | No | Yes (fix test paths) | No | Indirectly |
| BLK-11 | Uncertain condition #7 interpretation | §16 element 7 ambiguous (per-series vs pooled) | Yes (§16 element 7) | Yes (critic/owner adjudication) | Yes (adjudicate) | No | No | Yes |
| BLK-12 | Governance PAUSED / STOP | Research Status=PAUSED; `autonomous_stop.txt`=STOP; `can_run_confirmatory`=NOT ALLOW | Yes (§20 rows 1–3) | Yes | Yes (lift PAUSED, address STOP, ALLOW) | No | Yes | Yes |
| BLK-13 | Uncompleted §20 preconditions | 3 of 7 §20 preconditions NOT DONE (#1 Research Status, #2 STOP, #3 ALLOW); #4 critic PENDING | Yes (§20) | Yes | Yes | No | Yes | Yes |
| BLK-14 | `AC11_SOURCE_MANIFEST_SHA256.json` absent from code directories | Not in `02_SOURCE_CODE/` or `rc2_canonical_code/`; `verify_runtime_provenance_against_manifest()` would fail | Yes (runtime provenance) | Yes | Yes | Yes (place correct manifest) | Yes | Yes |

**These blockers are distinct and must not be collapsed into a single "Gate issue."** BLK-01 (identity), BLK-03/04 (provenance), BLK-05 (registry), BLK-06 (critic), BLK-07 (self-audit), BLK-12/13 (governance) are independent layers. Optional trust controls (code-hash binding of review, signatures, timestamps) are **not** promoted to frozen §16/§20 conditions; binding governance decisions (OD-3 critic appointment, D8 conditional authorization) are **not** demoted to optional recommendations.

---

## 12. Answers to the 19 required questions

| # | Question | Answer | Basis |
|---|---|---|---|
| 1 | Is RC2 unambiguously designated by a binding owner decision? | **VERIFIED — YES** | D1 designates `...-rc2-fixed\code\`; preregistration §0/§20 corroborate |
| 2 | Which exact source tree is designated? | **VERIFIED** | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` (T1, external) |
| 3 | Does the eight-file RC2 manifest represent the active runner source? | **CONTRADICTED** | Manifest = T1/T2 (RC2 identity). Active tracked `02_SOURCE_CODE/` (T3) diverges on 4/8 files. |
| 4 | Is `02_SOURCE_CODE/` a different code identity? | **VERIFIED — YES** | 4 of 8 LF-normalized hashes differ from manifest; distinct Git blobs for 4 files |
| 5 | Can the two runner families be treated as interchangeable? | **CONTRADICTED — NO** | Different code (4/8 files), different Gate paths/wiring, different version pins (v1.3.0 vs v1.4.0) |
| 6 | Which Gate source is authoritative? | **OWNER DECISION REQUIRED / NOT VERIFIED** | T1 loads external Gate (`4126F6A6…`, exists, unversioned); tracked Gate (`D906F28B…`) version-controlled but not on T1 load path; T2/T3 paths don't resolve |
| 7 | Which Registry source is authoritative? | **OWNER DECISION REQUIRED / NOT VERIFIED** | External Registry (`60D67909…`) unversioned; tracked Registry (`77625706…`) version-controlled but not wired; neither registry data contains `AC-11-CI-COVERAGE` |
| 8 | Is the Registry data store canonical and version-controlled? | **CONTRADICTED — NO** | External `hypotheses.jsonl` outside git; `AC-11-CI-COVERAGE` absent; not version-controlled |
| 9 | Does the runtime provenance closure include every executable dependency? | **CONTRADICTED — NO** | Omits Gate, Registry, `run_main_wrapper.py`; not compared to manifest; raw bytes not normalized |
| 10 | Does the current runtime compare against the frozen RC2 identity? | **CONTRADICTED — NO** | No comparison of `source_content_hash_manifest()` output to `28913cf6…`; `verify_runtime_provenance_against_manifest()` absent in T1 / manifest missing in T3 |
| 11 | Does the current test suite verify the designated source tree? | **CONTRADICTED — NO** | `CODE_DIR` resolves to non-existent `…/code/`; tests cannot locate RC2 manifest/runners/Gate |
| 12 | Can the existing RC2 identity be repaired without changing its identity? | **OWNER DECISION REQUIRED** | Byte changes to manifest-listed files change the designated identity (A3); additions to dependency closure may or may not; owner must determine |
| 13 | Which changes necessarily require a new code identity? | **OWNER DECISION REQUIRED** | Changes to manifest-listed source files (per D1/A3); additions to executable dependency closure (possible); release metadata changes (no); test-path-only changes (no) |
| 14 | What exact owner decisions are needed before technical remediation? | **OWNER DECISION REQUIRED** | A1 (authorize remediation), A2 (confirm RC2 identity), A3 (new identity if bytes change), A4 (appoint critic — verdict independent) |
| 15 | What is the earliest safe technical action after owner authorization? | B1 (implement approved changes on one canonical tree) after A1–A4 | — |
| 16 | What must be frozen before independent critic review? | **Final source bytes + final manifest** (C1–C5 complete) | Critic reviews exact final identity; source changes after review invalidate it |
| 17 | What must be complete before Release Lock? | **Final source identity + required reviews** (D4, C5) | E1 depends on D4 and C5 |
| 18 | What must be complete before Gate ALLOW? | **§20 preflight complete + critic APPROVED + registered hypothesis** | E3 (§20 preflight) before E4 (Gate) |
| 19 | What must be separately authorized before Confirmatory A and B? | **Separate owner authorizations** (F1 for A seed `555774268`, F3 for B seed `2026112704`) | D8 two-series principle; Gate ALLOW (E5) precedes both |

---

## 13. Updated §16 and §20 status

### 13.1 §16 conditions matrix

| # | Condition | Status | Evidence |
|---|------|---|---|
| 1 | CI coverage computed for HAC + bootstrap + wild-bootstrap on all size-valid DGPs | NOT SATISFIED | Confirmatory A/B not executed (0/278 tasks per series); execution blocked |
| 2 | All three CI levels within MC CI of nominal for each passing method×DGP | NOT SATISFIED | No confirmatory results exist |
| 3 | Both Confirmatory A (555774268) and B (2026112704) computed | NOT SATISFIED | Seeds reserved, unused; execution blocked by Gate/governance |
| 4 | Methods and parameters fixed BEFORE confirmatory | SATISFIED | Prereg §2 elements fixed; RC2 code pins v1.3.0 (version mismatch with v1.4.0 is BLK-02) |
| 5 | SHA-256 fixed BEFORE confirmatory | SATISFIED | Prereg SHA `F79AFAF6…` recorded before confirmatory (VERIFIED) |
| 6 | Independent self-audit confirms implementation correctness | NOT SATISFIED | No self-audit artifact found (BLK-07) |
| 7 | HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP | SCIENTIFICALLY UNCERTAIN | Depends on unexecuted confirmatory results; per-series vs pooled ambiguous |
| 8 | Genuine failures documented as blockers with evidence | SATISFIED | Reading B documented (§4/§5); subsampling blocker (§5.2) |
| 9 | Reading B selection for AC-N12/AC-P10 recorded and honored | SATISFIED | Recorded (§4, §5.3, D3); honored prospectively (`DGP_SIZE_VALID_CI` excludes AC-N12/AC-P10) |

**§16 overall: 4 SATISFIED (#4, #5, #8, #9), 3 NOT SATISFIED (#1, #2, #3), 1 NOT SATISFIED (#6), 1 SCIENTIFICALLY UNCERTAIN (#7). PASS not achievable until #1, #2, #3, #6 resolved and #7 determined.**

### 13.2 §20 preconditions matrix

| # | Precondition | Required | Status | Evidence |
|---|---|---|---|---|
| 1 | Research Status lifted from PAUSED | Yes | NOT DONE | Status = PAUSED |
| 2 | `autonomous_stop.txt` addressed per governance | Yes | NOT DONE | File = `STOP` (6 bytes) |
| 3 | `can_run_confirmatory = ALLOW` | Yes | NOT DONE | Gate returns BLOCK (no registry, no critic, wrong pins) |
| 4 | Independent critic signoff = APPROVED | Yes | PENDING | No critic appointed; no `AC-11-CI-COVERAGE` review |
| 5 | Preregistration v1.4.0-AC11 SHA-256 recorded | Yes | DONE | `F79AFAF6…` recorded (VERIFIED) |
| 6 | Canonical code RC2 designated | Yes | DONE (but version-mismatched) | D1 designates T1; RC2 built for v1.3.0-AC11 (BLK-02) |
| 7 | Seed allocation resolved (555774268 A / 2026112704 B) | Yes | DONE | Seeds reserved per D6; RC2 code uses consumed 2026112703 (BLK-02) |

**§20 overall: 2 DONE (#5, #6 nominally), 3 NOT DONE (#1, #2, #3), 1 PENDING (#4). Gate cannot return ALLOW until all 7 are satisfied and BLK-02 resolved.**

**Current overall status: NO-GO.**

---

## 14. Evidence index (exact file paths, blob SHAs, SHA-256, line ranges)

| # | Evidence | Path | SHA-256 / blob | What it confirms | Lines |
|---|---|---|---|---|---|
| E1 | Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (VERIFIED) | §4 Reading B; §5 classifications; §16 conditions; §20 preconditions; §0 RC2 designation; §14 SHA fixation | §4 line 131; §5 line 147; §16 lines 285–309; §20 lines 362–372; §0 line 9 |
| E2 | Owner Decisions Log | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_OWNER_DECISIONS_LOG.md` | (tracked, append-only) | D1 RC2 designation; D6 seeds; D9 critic; D8 conditional authorization; governance preconditions summary | D1 lines 19–36; D6 lines 110–129; D9 lines 168–183; summary lines 186–201 |
| E3 | RC2 code manifest (T1 designated) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\SHA256_MANIFEST.json` | `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | RC2 8-file manifest; all 8 per-file digests | All lines |
| E4 | RC2 code manifest (T2 mirror) | `GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json` | blob `0aefbcf6fc41d51870408435f7aff50a0d642714`; `_manifest_hash = 28913cf6…` | Same RC2 manifest content tracked in GITHUB_CLONE | All lines |
| E5 | Top-level source manifest | `GITHUB_CLONE\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | `_manifest_hash = e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9-file manifest representing T3 (`02_SOURCE_CODE/`); distinct from RC2 manifest | All lines |
| E6 | Release Lock | `GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` | (not individually hashed) | `code_version=v1.4.1-rc3`; `protocol=v1.4.1-RC3-DRAFT`; prereg `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` sha `92ce9ada…`; `source_manifest.sha256=e86c052e…` (top-level, not RC2) | Lines 2–27 |
| E7 | T1 designated RC2 serial runner | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory.py` | raw `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` (= manifest) | `_GATE_MODULE_PATH` line 81–84 (→ external Gate); `gate = ExperimentGate()` line 1145 (no registry); `data_version=v1.3.0-AC11` line 1148; `protocol=v1.3.0` line 1154; `critic_signoff=None, critic_id=None` lines 1156–1157; `confirm_A=2026112703` line 126; `code_version=v1.3.0-AC11-rc1` line 145 | Lines 81–84, 115–147, 126, 1137–1164 |
| E8 | T1 designated RC2 parallel runner (hash functions) | `...-rc2-fixed\code\run_ac11_confirmatory_parallel.py` | raw `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` (= manifest) | `source_content_hash_manifest()` lines 268–315 (7 sys.modules modules, raw bytes, no compare); `source_content_hash_preregistration()` lines 318–331 (v1.3.0 file); `source_content_hash_full()` lines 334–378 | Lines 243–378 |
| E9 | T1 designated RC2 common module | `...-rc2-fixed\code\ac11_runner_common.py` | raw `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` (= manifest) | `source_content_hash_files()` lines 617–631; `import_provenance_manifest()` lines 587–614; STOP guard lines 540–580; **NO** `verify_runtime_provenance_against_manifest`, `load_real_experiment_gate`, `load_real_hypothesis_registry` | Lines 540–635 |
| E10 | T2 `rc2_canonical_code/` runners | `GITHUB_CLONE\...\rc2_canonical_code\run_ac11_confirmatory.py` / `run_ac11_confirmatory_parallel.py` | blobs `596f0a63…` / `1844672f…`; LF-norm = manifest | Gate path resolves to `D:\ft_userdata\GITHUB_CLONE\research_platform\...` (NOT exists); `gate = ExperimentGate()` no registry; hardcoded v1.3.0 | Lines 81–84, 1145–1157 |
| E11 | T3 `02_SOURCE_CODE/` runners | `GITHUB_CLONE\02_SOURCE_CODE\run_ac11_confirmatory.py` / `run_ac11_confirmatory_parallel.py` | blobs `c9199b79…` / `e2fed7d7…`; LF-norm ≠ manifest | Divergent identity (4/8 files); `gate = ExperimentGate(registry=registry)`; `load_real_hypothesis_registry()` paths don't resolve; CONFIG references v1.4.0 | Stage 15 E2/E3; Section 4.2 |
| E12 | External Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | Loaded by T1 `_GATE_MODULE_PATH` (exists); `__init__(registry=None)`; check 3 critic; check 7 protocol non-empty only; no code/prereg/manifest binding | Stage 15 A3; Section 7.1 |
| E13 | External Registry | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` | `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` | `__init__(path)`; `add_review()` fields (`critic_id`, `verdict`, `comment`, `at` only); no code/prereg/manifest binding | Stage 15 C1–C2; Section 7.3 |
| E14 | Registry data | `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` | (external, not hashed) | `AC-11-CI-COVERAGE` NOT present; only crypto-trading hypotheses | Stage 15 B2; Section 7.3 |
| E15 | Tracked Gate | `GITHUB_CLONE\02_SOURCE_CODE\gate\experiment_gate.py` | blob `7361ea9d5da197e2e112d01523f0f5faa3fed5d3`; SHA `D906F28B…` | Version-controlled but not on T1 load path | Section 7.1 |
| E16 | Tracked Registry | `GITHUB_CLONE\02_SOURCE_CODE\hypothesis_registry.py` | blob `899ce2ab95a6ad0e28f49d499d33a2e03eca07e`; SHA `77625706…` | Version-controlled but not wired; differs from external (`60D67909…`) | Section 7.3 |
| E17 | `04_GOVERNANCE` Gate | `GITHUB_CLONE\04_GOVERNANCE\experiment_gate.py` | SHA `D906F28B…` (byte-identical to E15) | Not referenced by any runner | Section 7.1 |
| E18 | Stop file | `D:\ft_userdata\user_data\autonomous_stop.txt` | `STOP` (6 bytes) | Unmodified; governance STOP | — |
| E19 | Preregistration SHA record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_SHA256.txt` | `F79AFAF6…` | Date fixed 2026-11-29; bound to RC2 manifest `28913cf6…` | — |
| E20 | Stage 15 commit | `GITHUB_CLONE` origin/main | `67c5d2688d1fb7a48760af4ac001beebb5d4f811` | Equals task-specified Stage 15 commit; only reports added since Stage 13 (no source changes) | `git log`, `git diff --stat` |

---

## 15. Explicit read-only compliance statement

This Stage 16 audit was conducted strictly read-only. Confirmed:

1. No Confirmatory A or B executed; seeds `555774268` and `2026112704` NOT consumed, NOT generated, NOT spent.
2. Protected Holdout not opened; Phase G not accessed.
3. `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes).
4. No source code edited, created, or modified in `02_SOURCE_CODE/`, `rc2_canonical_code/`, `...-rc2-fixed\code\`, or any other code directory.
5. No Release Lock created, activated, or modified.
6. No Research Status changed; `can_run_confirmatory` not changed.
7. No `critic_signoff` or `critic_id` changed in any runner.
8. No manifest generated, regenerated, or modified.
9. No statistical methods, acceptance criteria, DGP inventory, seeds, or thresholds changed.
10. No owner decisions OD-1 through OD-11 made or adjudicated; no new owner decision created.
11. No confirmatory or development simulations executed.
12. No new code identity created.
13. Stage 8–15 reports NOT edited.
14. Frozen preregistration v1.4.0-AC11 NOT edited.
15. No critic review created; no critic appointed; no owner decision recorded.
16. This Stage 16 report is the only new artifact created.
17. Hash computation, Git history inspection, and static dependency analysis only — no code execution.

**After this report is complete and its publication independently verified, STOP. Do not start Stage 17. Do not implement any remediation. Do not change the Gate, Registry, manifests, Release Lock, preregistration, or governance. Do not consume seeds or execute simulations.**

---

*End of Stage 16 report. Original AC-11 PASS under frozen v1.4.0-AC11 remains the objective. No PASS manufactured; no acceptance criteria altered.*
