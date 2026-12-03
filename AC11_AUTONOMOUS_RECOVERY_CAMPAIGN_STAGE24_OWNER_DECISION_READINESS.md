# HYBRID 3.0 — AC-11 AUTONOMOUS RECOVERY CAMPAIGN — STAGE 24 OWNER DECISION READINESS REPORT

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Campaign:** Autonomous AC-11 Recovery Campaign, Stage 24+  
**Repository:** `Mark1l888/GITHUB`, branch `main`  
**Stage 23 commit (origin/main):** `e1d8c7b2dcc0dd9d6019153d1af447615b751deb`  
**Stage 22 commit (parent):** `fb24cfb9a7599566d6d074abe079f8a0c7c27267`  
**Date:** 2026-12-04  
**Status:** Owner decision readiness — AC-11 PASS NOT established  
**Classification:** Evidence report — no governance state modified, no protected operation performed

---

## 0. Executive conclusion

This report documents the Stage 24 autonomous recovery campaign for the original frozen AC-11 validation project. The campaign independently verified Stage 23 (P-4 = COMPLETE), reconstructed the complete frozen acceptance specification (§15, §16, §20), built the P-1 through P-10 defect matrix, inventoried D7/E1–E5 runtime provenance, inspected Gate/Registry in read-only mode, reconciled the Owner Trust Root A/B/C model, and prepared the OD-C / OD-D / OD-E owner decision docket.

**Headline results:**

| Question | Answer |
|----------|--------|
| Is P-4 independently verified? | **YES** — INDEPENDENTLY_VERIFIED, 12/12 tests pass, all controls confirmed |
| Is AC-11 PASS established? | **NO** — explicitly NOT established |
| Is any §16 criterion satisfied via confirmatory output? | **NO** — all 4 output-dependent criteria require confirmatory Series A + B |
| Is any §20 precondition unmet? | **YES** — preconditions 1, 2, 3, 4 are open (PAUSED/STOP/GATE-BLOCKED/critic-PENDING) |
| Is the code ready for an OD-C owner decision? | **YES** — candidate identities identified (RC2 vs RC1 conflict documented) |
| Is Gate/Registry understood for OD-D? | **PARTIALLY** — candidates identified, authoritative instance not selected |
| Is the critic package ready for OD-E? | **PREPARED** — materials assembled, reviewer not appointed |
| What is the honest current AC-11 status? | **BLOCKED_BY_OWNER_DECISION** — governance preconditions unmet; no confirmatory execution possible |

**No PASS is claimed.** No frozen methodology was altered. No protected operation (confirmatory execution, seed consumption, Gate evaluation, checkpoint resume, holdout access) was performed. No existing file was modified. The report is prepared for publication as one new file on `origin/main` per Part XI publication rules.

---

## 1. Verified current GitHub and local baseline (Phase A)

### 1.1 GitHub `main` verification

| Item | Verified value | Source |
|------|---------------|--------|
| Remote `origin/main` commit SHA | `e1d8c7b2dcc0dd9d6019153d1af447615b751deb` | `git ls-tree` / `git rev-parse remotes/origin/main` |
| Local `main` commit SHA | `1b9f2449fb1cdf7aba678710d24192bcca23e285` (BEHIND origin/main) | `git rev-parse main` |
| Stage 23 commit exists as object | YES | `git cat-file -t e1d8c7b...` = commit |
| Stage 23 == origin/main | YES | `remotes/origin/main` = Stage 23 SHA |
| Stage 23 report path | `STAGE23_P4_FROZEN_PREREGISTRATION_HASH_ENFORCEMENT_REPORT.md` | `git ls-tree` |
| Stage 23 report blob SHA | `eb31cfb624b105798342cedd5e6dc7c3ef2e1c9d` | `git ls-tree e1d8c7b... -- <path>` |
| Stage 23 diff vs Stage 22 | 1 file added, 536 insertions, 0 deletions | `git diff --stat fb24cfb... e1d8c7b...` |

**Note:** The local `main` branch (`1b9f244`, Stage 10 dossier) is behind `origin/main` (`e1d8c7b`, Stage 23). A publication worktree must be detached at `e1d8c7b` (the current origin/main head), not at the stale local `main`.

### 1.2 Local baseline verification

| Path | Exists | SHA-256 | Bytes | Status |
|------|--------|---------|-------|--------|
| `D:\ft_userdata\AC11_STAGE23_WORK\` | YES | — | — | Stage 23 working copy |
| `D:\ft_userdata\AC11_STAGE23_WORK\STAGE23_P4_..._REPORT.md` | YES | `6EF02472D12AE71C1478BAEBA7828A857C0461F6212171D965264E61552B1468` | 27321 | Matches claimed report hash |
| `D:\ft_userdata\AC11_STAGE23_WORK\AC11_PREREGISTRATION_V1_4_0_AC11.md` | YES | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | 26974 | Byte-identical to frozen original |
| `D:\ft_userdata\AC11_STAGE23_WORK\code\SHA256_MANIFEST.json` | YES | `A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D` | 835 | T1/RC2 manifest; internal `_manifest_hash` = `28913cf6...` |
| `D:\ft_userdata\stage21_before_inventory.json` | YES | — | 1487 | Byte-identical to `stage21_after_inventory.json` |
| `D:\ft_userdata\stage23_after_inventory.json` | YES | — | 1487 | Stage 23 after-inventory |
| `D:\ft_userdata\user_data\autonomous_stop.txt` | YES | — | 6 | Content = `STOP` |
| `D:\ft_userdata\GITHUB\` (local clone) | YES | HEAD `1b9f244` | — | Behind origin/main; remote tracked |
| `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` | YES | — | — | T1 canonical RC2 source |

### 1.3 Source identities recorded

| Artifact | Identity |
|----------|----------|
| Frozen preregistration v1.4.0-AC11 | SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| T1 RC2 manifest aggregate | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` |
| T1 RC2 ZIP SHA-256 | `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c` |
| Stage 23 report SHA-256 | `6EF02472D12AE71C1478BAEBA7828A857C0461F6212171D965264E61552B1468` |
| Stage 23 report byte count | 27321 |
| Confirmatory Series A seed | `555774268` (fresh, via `secrets`) |
| Confirmatory Series B seed | `2026112704` (reserved, unused) |
| Consumed/prohibited seed | `2026112703` |

---

## 2. Stage 23 independent verification (Phase B)

### 2.1 Method

Independently inspected the Stage 23 working copy at `D:\ft_userdata\AC11_STAGE23_WORK\`, reviewing:
- `code\run_ac11_confirmatory_parallel.py`
- `code\run_ac11_confirmatory.py`
- `AC11_PREREGISTRATION_V1_4_0_AC11.md`
- `tests\test_p4_preregistration_enforcement.py`
- `code\SHA256_MANIFEST.json`
- `code\ac11_runner_common.py` (checkpoint provenance, stop guard, manifest)

Re-ran the full 12-test suite directly. Verified all file hashes against the Stage 23 report inventories.

### 2.2 P-4 acceptance criteria verification

| # | Acceptance criterion (auth. §7) | Verified | Evidence |
|---|---------------------------------|----------|----------|
| 1 | Exact frozen preregistration SHA-256 enforced | YES | `EXPECTED_PREREGISTRATION_SHA256 = "F79AFAF6...EA2E"` module constant |
| 2 | Verification uses exact raw bytes | YES | `open(prereg_path, "rb")`, `hashlib.sha256(raw)`, no normalization |
| 3 | Path resolution deterministic, portable, fail-closed | YES | `resolve_preregistration_path()`: one candidate, `os.path.isfile`, raises `FileNotFoundError` |
| 4 | No machine-specific absolute preregistration path | YES | Path derived from `CODE_DIR` (`__file__`); static check `"D:\" not in src` passes |
| 5 | Every serial and parallel entry point enforces | YES | `run_confirmation()` (serial), `run_serial()`, `worker_process()`, `merge_results()`, `main()` (parallel) all call `_enforce_preregistration()` |
| 6 | Enforcement before checkpoint restoration, seed init, computation | YES | Order confirmed in control flow; tests 6–7 assert downstream calls = 0 when enforce raises |
| 7 | Positive and negative tests pass | YES | 12/12 pass (re-run confirmed) |
| 8 | Failed check demonstrably prevents progression | YES | Tests 6–8: RuntimeError raised; checkpoint-resume via `validate_checkpoint_provenance` raises `ValueError` |
| 9 | T1 / frozen preregistration / manifest / Gate / Registry / seeds / governance unchanged | YES | File inventories identical Stage 21→23 for unchanged files; no Gate/Registry/seed modification |

### 2.3 Test results (re-run, 12/12 PASS)

| # | Test | Result |
|---|------|--------|
| 1 | Correct frozen bytes produce exact expected SHA-256 | PASS (`digest=f79afaf6...ea2e`) |
| 2 | One-byte modification causes hard failure | PASS (`ValueError`) |
| 3 | Missing preregistration causes hard failure | PASS (`FileNotFoundError`) |
| 4 | Unreadable/invalid path causes hard failure | PASS (`OSError`) |
| 5 | Ambiguous resolution fails, no first-existing-wins | PASS (single deterministic candidate; decoy ignored; no candidate list/loop) |
| 6 | Serial entry point enforces before checkpoint/compute | PASS (enforce=1, downstream=0) |
| 7 | Parallel `run_serial` + `worker_process` enforce | PASS (both; downstream=0) |
| 8a | Caller cannot ignore failed verification | PASS (`RuntimeError` from real `_enforce_preregistration`) |
| 8b | Checkpoint-resume cannot bypass failed verification | PASS (`validate_checkpoint_provenance` raises `ValueError`) |

**Test isolation confirmed:** no real `main()` call, no Gate invocation, no seed read/consumed/advanced, no holdout access, no protected checkpoint data read. Frozen preregistration read-only (used only to build temp fixtures).

### 2.4 Caller-side enforcement points verified

| Entry point | `_enforce_preregistration()` called before | Location |
|-------------|-------------------------------------------|----------|
| Serial `run_confirmation()` | seed resolution, checkpoint load, computation | `run_ac11_confirmatory.py:880` |
| Serial `main()` | Gate evaluation, seed resolution | `run_ac11_confirmatory.py:1144` (STOP), then Gate at `1154` |
| Parallel `run_serial()` | seed init, checkpoint, computation | `run_ac11_confirmatory_parallel.py` |
| Parallel `worker_process()` | `cfg["dev_seed"] = base_seed`, worker provenance | `run_ac11_confirmatory_parallel.py:1151` |
| Parallel `merge_results()` | reading/comparing worker files | `run_ac11_confirmatory_parallel.py:1405` |
| Parallel `main()` | seed resolution, Gate, computation | `run_ac11_confirmatory_parallel.py:2000` |

### 2.5 Stage 23 disposition

**P-4 = INDEPENDENTLY_VERIFIED / COMPLETE.**

All Stage 23 claims are confirmed by direct evidence:
- 12 isolated tests pass (re-run confirmed)
- Raw-byte SHA-256 vs immutable expected value enforced
- Deterministic project-relative path resolution, fail-closed
- No machine-specific absolute path, no first-existing-wins, no silent fallback
- No override via env/CLI/config/checkpoint
- Enforcement before seed/checkpoint/computation in all serial and parallel entry points
- Checkpoint-resume cannot bypass
- T1, frozen preregistration, manifest, Gate, Registry, seeds, governance unchanged
- Stage 21 baseline byte-identical (before/after inventories match)
- No protected computation performed

Per the addendum, P-4 is preserved as COMPLETE and is no longer an outstanding technical task or owner decision.

---

## 3. P-1 through P-10 corrected evidence matrix

### 3.1 Matrix

| P-ID | Title | Status | Root cause | Fix type | Evidence independently reproduced? |
|------|-------|--------|------------|----------|-----------------------------------|
| P-1 | Version pins | COMPLETE (per addendum) | — | — | Preserved |
| P-2 | Confirmatory seed configuration | COMPLETE (per addendum) | — | — | Preserved |
| P-3 | Gate protocol version | COMPLETE (per addendum) | — | — | Preserved |
| P-4 | Frozen preregistration hash enforcement | **COMPLETE — INDEPENDENTLY_VERIFIED** | RC-1…RC-6 | Direct fix (P-4) | YES (12 tests re-run) |
| P-5 | Gate data version | COMPLETE (per addendum) | — | — | Preserved |
| P-6 | Wrapper path resolution | COMPLETE (per addendum) | — | — | Preserved |
| P-7 | Gate/Registry wiring and authority | **NOT COMPLETE** | Gate/Registry candidates not reconciled; authoritative instance not selected | Requires OD-D owner decision | NO (read-only inspection only) |
| P-8 | Serial/parallel version parity | Complete as consequence of P-1 | — | Consequential | Preserved |
| P-9 | Runtime provenance closure | **NOT COMPLETE** | Static `SHA256_MANIFEST.json` has stale hashes for 2 modified runner files | Technical fix (manifest regeneration) — candidate identity decision needed | PARTIAL (stale manifest confirmed) |
| P-10 | Legacy diagnostic `source_hash()` | No fix required | — | — | Verify only if new evidence |

### 3.2 P-9 provenance gap detail (new finding)

The static `SHA256_MANIFEST.json` (`A8BD608E…`) records Stage 21 hashes for two files that Stage 23 modified:

| File | Manifest hash (stale) | Actual Stage 23 hash | Match? |
|------|----------------------|---------------------|--------|
| `run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | `D98C0BDE1B3C480D2C3E12A92750034A33C81FA3C74B2D274A81FFF895E7C40C` | **NO** |
| `run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | `251394FD98418CFB3EA2B203DC4E160CC3B8579818C1275C9430DEFB6B1768E5` | **NO** |
| All other 7 files | match | match | YES |

The manifest's `_manifest_hash` remains `28913cf6…` (frozen T1 RC2 value), which is internally inconsistent with the 2 stale file entries. This means the static recorded manifest does not reflect the actual Stage 23 source files.

**Runtime impact:** `source_content_hash_manifest()` dynamically reads actual imported module files at runtime, so checkpoint/resume provenance is self-consistent (it hashes what is actually executed). The gap is in the *static recorded manifest* (SHA256_MANIFEST.json), which an auditor comparing against actual files would find mismatched.

**Disposition:** This is a P-9 provenance closure gap. It is not a P-4 defect (P-4 is complete). Resolution requires an owner decision on code identity (OD-C): if Stage 23 runner changes are adopted into the frozen implementation, the manifest must be regenerated and a new code identity established. If RC2 remains canonical without the Stage 23 changes, the manifest stays as-is but P-4 enforcement is not in the frozen code.

**Unique P-ID count:** 10 (P-1…P-10)  
**Independent root-cause count:** P-4 only (RC-1…RC-6 within P-4); P-9 is a distinct residual gap  
**Direct fixes:** P-4  
**Consequential fixes:** P-8 (via P-1)  
**Partial fixes:** none new  
**Deferred defects:** P-7, P-9  
**Non-defects:** P-10  
**Evidence not independently reproduced:** P-7, P-9 (read-only inspection; no fix applied)

### 3.3 Stage 21/22 reconciliation

Stage 21 left P-4 PARTIALLY COMPLETE (hash retargeted to v1.4.0-AC11, fail-closed on missing file, but no immutable-hash comparison, first-existing-wins path, machine-specific absolute path, seed-before-prereg, no explicit caller enforcement). Stage 22 independently confirmed the same partial state and gaps. Stage 23 closed all six root causes (RC-1…RC-6) within P-4. No P-1…P-3, P-5…P-10 work was reopened without concrete reason.

---

## 4. Full §15 lifecycle matrix (Phase C)

Frozen §15 (preregistration v1.4.0-AC11 §15): "Full source SHA-256 manifest recorded; per-DGP checkpointing; independent recomputation of aggregates from per-DGP files. Confirmatory B is the confirmation run of Confirmatory A (neither substitutes). Clean-room independent reproduction by a separate reviewer/auditor (different model provider — ChatGPT/OpenAI); external pre-results timestamp on the preregistration; independent re-verification. Serial vs parallel equivalence verified (exact float match, rtol=1e-12, atol=1e-15)."

| # | §15 item | Phase | Can prepare now? | Requires confirmatory output? | Requires independent reviewer? | Existing artifact satisfies? | Blocked by owner auth? | Completion evidence |
|---|----------|-------|------------------|-------------------------------|-------------------------------|------------------------------|------------------------|---------------------|
| 1 | Full source SHA-256 manifest recorded | Pre-execution | YES (specification ready) | NO | NO | PARTIAL — static manifest stale for 2 files (P-9 gap) | NO (but OD-C needed to adopt new manifest) | Regenerated SHA256_MANIFEST.json matching actual source + `_manifest_hash` |
| 2 | Per-DGP checkpointing | During-execution | NO | YES | NO | Code implemented (checkpoint after each computation) | YES — confirmatory execution blocked | Checkpoint files per DGP from actual confirmatory runs |
| 3 | Independent recomputation of aggregates from per-DGP files | Post-execution | NO | YES | NO | Logic implemented (`merge_results()`) | YES — no per-DGP files exist | Recomputed aggregate values matching per-DGP files |
| 4 | Confirmatory B = confirmation of Series A; neither substitutes | During/post-execution | NO | YES | NO | Structural design (separate outputs per series) | YES — Series A+B blocked | Both `ci_coverage_confirmatory_A.json` and `_B.json` canonical outputs |
| 5 | Clean-room independent reproduction (different model provider) | Post-execution | NO (package preparable) | YES | YES | NO — not performed | YES — reviewer not appointed | Independent reviewer's reproduction report + hashes |
| 6 | External pre-results timestamp on preregistration | Pre-execution | NO (provider selection needed) | NO | NO | **NOT OBTAINED** (M-01 — report states no external trusted timestamp) | NO | External TSA/OpenTimestamps artifact predating results |
| 7 | Independent re-verification | Post-execution | NO | YES | YES | NO | YES | Independent re-verification report |
| 8 | Serial vs parallel numerical equivalence (rtol=1e-12, atol=1e-15) | During-execution | NO (spec preparable) | YES | NO | Specification prepared, NOT executed | YES — equivalence run is protected validation work | Float-match report: all output arrays within rtol=1e-12, atol=1e-15 |

### 4.1 §15 notes

- Items 2, 3, 4, 8 require actual confirmatory computation (prohibited under current authorization). Their specifications are prepared but not executed.
- Item 5 (clean-room reproduction) explicitly must be by a reviewer from a different model provider (ChatGPT/OpenAI per §15). This agent's own review does NOT qualify.
- Item 6 (external timestamp) is NOT obtained — the `AC11_PREREGISTRATION_SHA256.txt` sidecar explicitly states "no external trusted timestamp obtained for this DRAFT" and "No AC11_TIMESTAMP_PROOF.md fabricated."
- Items 1, 6 can be specified now; item 1 requires OD-C to resolve manifest staleness.

---

## 5. Full §16 nine-criterion matrix (Phase C)

Frozen §16 COMPLETED (AC-11) — 9 CONJUNCTIVE criteria (all must hold):

| # | Criterion (frozen §16 wording) | Source | Required evidence | Existing evidence | Status | Missing work | Owner involvement | Safe next action | Blocking authority |
|---|-------------------------------|--------|-------------------|-------------------|--------|--------------|-------------------|------------------|-------------------|
| 1 | CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs with constant β₁ (except AC-P9 descriptive), per §6 matrix | §16 item 1 | `ci_coverage_confirmatory_A.json` + `_B.json` with all size-valid cells computed | None (no confirmatory run) | **NOT SATISFIED** | Execute Series A + B confirmatory | YES (Gate blocked) | Specification prepared; do not execute | `can_run_confirmatory` ≠ ALLOW; STOP; PAUSED |
| 2 | All three confidence levels within MC CI of nominal for each passing method×DGP | §16 item 2 | Per-cell `pass_mc_ci=true` at 90/95/99% | None | **NOT SATISFIED** | Confirmatory output + evaluation | YES | MC band specification ready | Same as #1 |
| 3 | **Both** Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series | §16 item 3 | Two canonical output files, distinct seeds | None | **NOT SATISFIED** | Execute Series A + B | YES | Seed allocation documented (D6) | Same as #1 |
| 4 | Methods and parameters fixed in preregistration BEFORE confirmatory calculation | §16 item 4 | Frozen v1.4.0-AC11 (SHA recorded pre-calculation) | v1.4.0-AC11 FROZEN, SHA `F79AFAF6…` recorded | **SATISFIED** | None | None | None | None |
| 5 | SHA-256 of preregistration fixed BEFORE confirmatory calculations (§14) | §16 item 5 | Preregistration SHA-256 recorded | `AC11_PREREGISTRATION_SHA256.txt` records `F79AFAF6…` | **SATISFIED** | None | None | None | None |
| 6 | Independent self-audit confirms implementation correctness | §16 item 6 | Independent audit report | Stage 23 P-4 verified (partial); full self-audit not complete | **PARTIALLY VERIFIED** | Complete full independent self-audit beyond P-4 | NO | This report (partial); full audit pending | None |
| 7 | HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination | §16 item 7 | Family-level ≥1 result per family | None | **NOT SATISFIED** | Confirmatory output + family evaluation | YES | Multiple Testing Policy (§1 claim-bearing rule) ready | Same as #1 |
| 8 | Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS | §16 item 8 | Blocker documentation | D3 Reading B; D5 documented blockers; DEFECT-001 removed AC-N12/P10 from `DGP_SIZE_VALID_CI` | **SATISFIED** | None | None | None | None |
| 9 | Reading B selection for AC-N12/AC-P10 recorded and honored | §16 item 9 | Owner decision D3 (Reading B) in Owner Decisions Log | D3 = Reading B recorded | **SATISFIED** | None | None | None | None |

### 5.1 §16 conjunctive status

**§16 = NOT SATISFIED.** Criteria 4, 5, 8, 9 are satisfied. Criteria 1, 2, 3, 7 require confirmatory execution (blocked). Criterion 6 is partially verified (P-4 only). Because §16 is conjunctive, AC-11 COMPLETED cannot be claimed until all 9 are satisfied.

**Double-counting check:** Criteria 4 and 5 are distinct (method/parameter fixation vs. hash fixation) — counted separately. Criteria 8 and 9 are distinct (blocker documentation vs. Reading B selection) — counted separately. No criterion counted twice.

---

## 6. Full §20 seven-precondition matrix (Phase C)

Frozen §20 (preregistration v1.4.0-AC11 §20) — 7 preconditions, all must hold before confirmatory:

| # | Precondition | Required state | Decided by | Current status | Evidence | Blocked by | Owner decision needed? |
|---|-------------|---------------|------------|---------------|----------|------------|----------------------|
| 1 | Research Status lifted from PAUSED | Lifted | Owner/governance | **NOT DONE** (PAUSED) | Trust Root §2.8, Owner Decisions Log row 199 | YES | YES |
| 2 | `autonomous_stop.txt` addressed per governance | Not STOP | Governance | **NOT DONE** (STOP) | File content = `STOP` (6 bytes) | YES | YES |
| 3 | `can_run_confirmatory = ALLOW` | ALLOW (actual Gate result) | Authorized governance (actual Gate evaluation) | **NOT DONE** (Gate returns BLOCK) | `experiment_gate.py` `can_run_confirmatory()` requires critic APPROVED, registered hypothesis, etc. | YES — separate Gate evaluation authorization | YES |
| 4 | Independent critic signoff = APPROVED | APPROVED | Independent critic (not self) | **PENDING** | Owner Decisions Log D9; Trust Root | YES | YES |
| 5 | Preregistration v1.4.0-AC11 SHA-256 recorded | Recorded | Owner (D2/D7) | **DONE** | `AC11_PREREGISTRATION_SHA256.txt` line 26: `F79AFAF6…` | NO | NO |
| 6 | Canonical code RC2 designated | RC2 | Owner (D1) | **DONE (conflicted)** | D1 = RC2; but D1' = RC1 (Owner Decision Memo) | Conflit requires resolution | YES (OD-C) |
| 7 | Seed allocation resolved | 555774268 A / 2026112704 B | Owner (D6) | **DONE** | Owner Decisions Log D6; preregistration §2 element 14 | NO | NO |

### 6.1 §20 notes

- **Precondition #3 is an actual Gate result, not a manual switch.** `ExperimentGate.can_run_confirmatory()` requires: registered hypothesis, status permits confirmatory, critic_signoff == APPROVED with matching critic_id, fixed data_version, fixed params, metrics defined, approved protocol, permitted data source, and Phase A feasibility (n_eff, mde, expected_power, hypothesis_family_id, multiplicity_method, family_size_m). Currently `critic_signoff=None`, empty registry → BLOCK.
- **Precondition #6 conflict:** D1 (Owner Decisions Log) designates RC2 canonical; D1' (Owner Decision Memo, v1.4.1-RC1) designates RC1 canonical. These are mutually exclusive code identity decisions. OD-C must resolve which is authoritative.
- **Precondition #5** is satisfied: SHA `F79AFAF6…` recorded in `AC11_PREREGISTRATION_SHA256.txt` line 26 (v1.4.0-AC11, NOT the v1.4.1-RC3-DRAFT).
- **No circularity:** We do not pretend the Gate result exists before Gate evaluation. Condition #3 remains open pending separate Gate evaluation authorization.

**§20 = NOT SATISFIED.** Preconditions 1, 2, 3, 4 are open. Preconditions 5, 7 are done. Precondition 6 is done but conflicted (OD-C).

---

## 7. D7/E1–E5 provenance inventory (Phase C)

D7 requires imported modules, configurations, runner dependencies, and final preregistration/code hashes accounted for before computations. Read-only provisional inventory (non-authoritative, labelled).

### E1 — Executable source

| Item | Path | Tracked? | Executable? | SHA-256 | Layer | Frozen? |
|------|------|----------|-------------|---------|-------|---------|
| `ac11_runner_common.py` | Stage23_WORK\code\ | YES | YES | `DF4CA44C…` | E1 | YES (T1) |
| `dgp_ac.py` | Stage23_WORK\code\ | YES | YES | `DD2AA58C…` | E1 | YES (T1) |
| `stats_ac.py` | Stage23_WORK\code\ | YES | YES | `F0491342…` | E1 | YES (T1) |
| `stats_ac_ci.py` | Stage23_WORK\code\ | YES | YES | `C2840C37…` | E1 | YES (T1) |
| `dev_tasks.py` | Stage23_WORK\code\ | YES | YES | `0088CE79…` | E1 | YES (T1) |
| `run_main_wrapper.py` | Stage23_WORK\code\ | YES | YES | `C0D9A600…` | E1 | YES (T1) |
| `make_manifest.py` | Stage23_WORK\code\ | YES | YES (legacy, not imported) | `970338FF…` | E1 | YES (T1, excluded from runtime) |
| `run_ac11_confirmatory.py` (serial) | Stage23_WORK\code\ | YES | YES | `D98C0BDE…` | E1 | Stage 23 modified; NOT in static manifest |
| `run_ac11_confirmatory_parallel.py` | Stage23_WORK\code\ | YES | YES | `251394FD…` | E1 | Stage 23 modified; NOT in static manifest |
| `SHA256_MANIFEST.json` (T1) | Stage23_WORK\code\ | YES | Mutable data | `A8BD608E…` | E1 | YES (T1) |
| `AC11_PREREGISTRATION_V1_4_0_AC11.md` | Stage23_WORK\ | YES | Mutable data | `F79AFAF6…` | E1 | YES (frozen) |
| `experiment_gate.py` | GITHUB\04_GOVERNANCE\ | YES | YES | — | E1 | Gate candidate |
| `hypothesis_registry.py` | GITHUB\04_GOVERNANCE\ | YES | YES | — | E1 | Registry candidate |
| `gate_token.py` | GITHUB\04_GOVERNANCE\ | YES | YES | — | E1 | Gate token |

### E2 — Runtime environment

| Item | Value | Layer |
|------|-------|-------|
| Python version | 3.12 (`.cpython-312.pyc` cache present) | E2 |
| Operating system | Windows | E2 |
| NumPy | present (imported by runner modules) | E2 |
| Multiprocessing | `mp.Process` used for parallel workers (Windows `__main__` guard) | E2 |
| Serialization | `json` + `atomic_save_json` (temp + `os.replace`) | E2 |
| Runtime config affecting numerical output | `CONFIG` (n_rep=10000, n=300, block_len=11, subsample_b=6, n_bootstrap=2000, batch_size=10) | E2 |

### E3 — Experimental configuration

| Item | Value | Layer |
|------|-------|-------|
| Protocol | v1.4.0-AC11 (FROZEN) | E3 |
| Serial/parallel parameters | `parallel_workers=4`, `execution_mode=confirmatory` | E3 |
| DGP configuration | `DGP_SIZE_VALID_CI` (Reading B: AC-N12/P10 excluded), `DGP_TAGS`, `METHOD_TAGS` | E3 |
| Statistical test configuration | 12 CI methods (9 bootstrap/wild/subsampling + 3 HAC), ci_levels [0.90, 0.95, 0.99] | E3 |
| Checkpoint schema | Envelope with `schema_version`, `code_version`, `base_seed`, `series`, `source_content_hash`, `prereg_hash`, `task_manifest_hash`, `configuration_hash`, `completed_tasks`, `dgps` | E3 |
| Seeds | confirm_A=555774268, confirm_B=2026112704, dev=2026112701 (not confirmatory) | E3 |

### E4 — Mutable governance state

| Item | Current status | Layer |
|------|---------------|-------|
| Registry data store | Empty (0 design records; `ac11_design_registry.jsonl` empty, SHA `E3B0C442…`) | E4 |
| Hypothesis record | `AC-11-CI-COVERAGE` not registered (Gate would return "not registered") | E4 |
| Review status | Critic signoff PENDING | E4 |
| Owner approvals | None (OWNER_AUTHENTICITY = NOT ESTABLISHED) | E4 |
| STOP/PAUSED | `autonomous_stop.txt` = STOP; Research Status = PAUSED | E4 |
| Gate configuration | `permitted_data_sources=["synthetic"]`; no owner signature verification | E4 |
| `can_run_confirmatory` | NOT ALLOW (in-memory Gate computation) | E4 |
| Release Lock | Absent for v1.4.0-AC11/RC2; exists only for v1.4.1-rc4 | E4 |

### E5 — Release and execution identity

| Item | Identity | Status |
|------|----------|--------|
| Code identity | RC2 (D1) vs RC1 (D1') — CONFLICT | Unresolved (OD-C) |
| Frozen preregistration identity | v1.4.0-AC11, SHA `F79AFAF6…` | Established |
| Manifest identity | `28913cf6…` (stale for 2 files — P-9 gap) | Unresolved |
| External dependency identities | NumPy, Python 3.12 | Not recorded in manifest |
| Release authorization | BLOCKED | Owner decision |
| Execution authorization | NOT ALLOW | Owner decision |

### 7.1 D7 outstanding items

1. **Static manifest staleness (P-9):** SHA256_MANIFEST.json has stale hashes for `run_ac11_confirmatory.py` and `run_ac11_confirmatory_parallel.py`. Must be regenerated if Stage 23 changes are adopted (OD-C).
2. **No external timestamp (M-01):** §15 item 6 not satisfied.
3. **No Release Lock for v1.4.0-AC11/RC2:** Only v1.4.1-rc4 lock exists.
4. **Empty Registry:** No `AC-11-CI-COVERAGE` hypothesis registered; no APPROVED design record.
5. **No owner trust root:** No owner key, no anchor file (OWNER_AUTHENTICITY = NOT ESTABLISHED).

---

## 8. A-M technical status

Inspected `source_content_hash_manifest()`, `source_content_hash_preregistration()`, wrapper loading, module hashing, checkpoint provenance, runtime configuration hashing, serial/parallel provenance equivalence.

### 8.1 Source integrity

- `source_content_hash_manifest()` dynamically reads actual imported module files (`module.__file__`) — hashes what is actually executed. Fail-closed on missing/unreadable files.
- `source_content_hash_preregistration()` reads raw bytes of frozen preregistration, compares against immutable expected SHA-256. Fail-closed.
- `source_content_hash_full()` hashes all required modules including both runners.
- Checkpoint provenance (`validate_checkpoint_provenance`) recomputes source and preregistration hashes at resume — never trusts stored values.

### 8.2 Code-hash-executed-source alignment

**The dynamic hash functions hash the source that is actually executed.** There is no mismatch at runtime. The gap is only in the *static recorded manifest* (SHA256_MANIFEST.json) which is stale for 2 files (P-9).

### 8.3 Missing dependencies/imports

- `make_manifest.py` is a legacy standalone helper referencing a different staging directory; correctly excluded from the runtime manifest (not imported by runners).
- All modules imported by runners (`ac11_runner_common`, `dgp_ac`, `stats_ac_ci`, `stats_ac`, `dev_tasks`, `run_ac11_confirmatory_parallel`, `run_ac11_confirmatory`) are present and hashable.

### 8.4 Runtime dependency closure and code identity

Changes to the runtime dependency closure (e.g., adding the 2 modified runner files to the static manifest) would change the code identity/hash. **No new manifest or release identity is created here.** The exact technical proposal for OD-C is prepared in Section 14.

---

## 9. A-G/OD-D Gate and Registry readiness (Phase C)

### 9.1 Gate/Registry candidates

| Candidate | Path | Identity | Status |
|-----------|------|----------|--------|
| `experiment_gate.py` | `GITHUB\04_GOVERNANCE\experiment_gate.py` | Canonical per module docstring ("CANONICAL implementation") | Candidate |
| `experiment_gate_candidate.py` | `AC11_COMPREHENSIVE_REMEDIATION_20261201\staging\code\gate\experiment_gate_candidate.py` | Candidate (staging) | SHA `a21724db…`, size 36076 |
| `hypothesis_registry.py` | `GITHUB\04_GOVERNANCE\hypothesis_registry.py` | Registry implementation | Candidate |
| `ac11_design_registry.jsonl` | staging\code\registry\ | Design record registry (empty) | Empty, SHA `E3B0C442…` |
| `gate_token.py` | `GITHUB\04_GOVERNANCE\gate_token.py` | HMAC token module | Candidate |

### 9.2 Gate `can_run_confirmatory` requirements

`ExperimentGate.can_run_confirmatory()` returns ALLOW only if ALL of:
1. Hypothesis registered (`AC-11-CI-COVERAGE`) — **NOT registered**
2. Hypothesis status permits confirmatory — **no hypothesis**
3. Independent critic signoff == APPROVED with matching critic_id — **critic_signoff=None, PENDING**
4. Fixed data_version matches registered — **no hypothesis**
5. Fixed params match pre-registered — **no hypothesis**
6. Metrics defined — **none supplied**
7. Protocol approved (non-empty, registered) — **none**
8. Data source permitted and not holdout — `"synthetic"` permitted, but no hypothesis
9. Phase A feasibility (n_eff, mde, expected_power, hypothesis_family_id, multiplicity_method, family_size_m) — **supplied in runner but Gate can't evaluate without registered hypothesis**

Current callers pass `critic_signoff=None`, `critic_id=None`, `design_record_id=None`, `family_manifest=None`, etc. → Gate returns BLOCK.

### 9.3 Authority chain

- No owner-established authority chain exists (OWNER_AUTHENTICITY = NOT ESTABLISHED, Trust Root §2.1).
- No owner key, no anchor file, no signature verification in Gate.
- `approval_provenance` is a free-text string, not cryptographically bound (Trust Root §2.2).
- Design registry is empty (0 APPROVED records).

### 9.4 OD-D decision package

**OD-D requires the owner to select:**

1. **Which Gate instance is authoritative:** `experiment_gate.py` (GITHUB canonical) vs `experiment_gate_candidate.py` (staging candidate). They differ (staging candidate adds `design_record_id`, `family_manifest_sha256`, `preregistration_sha256`, `delta`, `claim_type` parameters; canonical GITHUB gate does not have owner-signature verification either).
2. **Which Registry and mutable data store are authoritative:** `hypothesis_registry.py` (GITHUB) vs staging `ac11_design_registry.jsonl` (empty).
3. **Which permitted data sources apply:** Currently `["synthetic"]`.
4. **Registration/review path for `AC-11-CI-COVERAGE`:** Hypothesis must be registered with status permitting confirmatory, then critic review APPROVED.
5. **What authority controls `gate_token`:** `gate_token.py` issues HMAC tokens after `can_run_exploratory()` ALLOW; confirmatory path does not currently issue tokens.

**What remains unestablished:** Authoritative Gate/Registry instance; owner signature verification; `AC-11-CI-COVERAGE` registration; critic APPROVED.

**What happens if deferred:** Confirmatory execution remains blocked; Gate cannot return ALLOW without registered hypothesis + critic APPROVED + owner authorization chain.

**No real Gate evaluation is performed.** Static prediction of BLOCK/ALLOW is not an actual verdict.

---

## 10. A-H classification (Phase C)

| Item | Classification | Basis |
|------|---------------|-------|
| Frozen preregistration v1.4.0-AC11 | Mandatory (frozen acceptance criterion) | Preregistration §0, §20 |
| §15 lifecycle requirements | Mandatory (frozen) | Preregistration §15 |
| §16 nine completion criteria | Mandatory (conjunctive) | Preregistration §16 |
| §20 seven preconditions | Mandatory (all must hold) | Preregistration §20 |
| Multiple Testing Policy v1.4.0-AC11-mt | Mandatory (formal policy) | Separate document, governs claim-bearing family |
| Owner Decisions D1–D9 | Operative (owner-adopted) | Owner Decisions Log |
| Owner Trust Root Option A architecture | Proposed (NOT adopted) | Trust Root package — "architectural proposal for explicit owner approval", READ-ONLY stage, not implemented |
| E.1–E.6 owner decisions | Owner decisions pending | Trust Root §10 |
| Release Lock creation | Proposed architecture; not operative | No Release Lock exists for v1.4.0-AC11/RC2 |
| External timestamp (M-01) | Mandatory (§15 item 6) | NOT OBTAINED |
| Clean-room reproduction (different provider) | Mandatory (§15 item 5) | NOT DONE |
| Serial/parallel equivalence (rtol=1e-12, atol=1e-15) | Mandatory (§15 item 8) | NOT EXECUTED |
| P-9 manifest regeneration | Technical fix (not mandatory unless OD-C adopts Stage 23 changes) | P-9 gap |

**No optional proposal is inflated into mandatory.** The Owner Trust Root Option A is explicitly a proposal awaiting owner decision, not operative policy. No implementation of it is performed.

---

## 11. Owner Trust Root A/B/C and E.1–E.11 applicability (Phase C)

### 11.1 A/B/C distinction (preserved per Trust Root §8)

| Permission | Meaning | Authorized via | Authorizes | Current state |
|------------|---------|---------------|------------|---------------|
| **A** — Authenticity of owner decision | Owner genuinely approved/declined | Ed25519 signature, verified by trusted key | Nothing by itself | NOT ESTABLISHED (no owner key) |
| **B** — Approval of preregistered design | Specific design record approved | Signature + registry `approval_status == "APPROVED"` | Nothing by itself | NOT APPROVED (empty registry) |
| **C** — Authorization to execute Confirmatory A+B | Permission to run confirmatory | `can_run_confirmatory == ALLOW` from Gate | Confirmatory A+B execution | BLOCKED |

**A or B approval does NOT automatically authorize C.** C requires independent AND-conditions: Owner_Approval_Valid AND Registry_Approved AND can_run_confirmatory==ALLOW AND STOP_cleared AND PAUSED_lifted AND critic_signoff==APPROVED AND exact_approved_protocol AND exact_runner_identity.

### 11.2 E.1–E.11 applicability

| E-item | Scope | Type | Operative? | Applicable to frozen AC-11? |
|--------|-------|------|-----------|---------------------------|
| E.1 | Trust root for Ownership Approval | Architectural | Proposed | Conditional (owner decision) |
| E.2 | Public key anchor location | Architectural | Proposed | Conditional |
| E.3 | Private key creation/storage | Architectural | Proposed | Conditional |
| E.4 | Signature format | Architectural | Proposed | Conditional |
| E.5 | Key revocation/compromise | Architectural | Proposed | Conditional |
| E.6a | S-01 mode for Confirmatory | Methodological | Open (owner decides) | Conditional (for Confirmatory) |
| E.6b | δ equivalence margin | Methodological | Open (if B or C) | Conditional |
| E.6c | Claim-bearing family F (candidate 633 cells) | Methodological | Open (owner decides) | Conditional — 633 not automatically frozen family |
| E.6d | New versioned preregistration | Methodological | Open (if design changes) | Not applicable (v1.4.0-AC11 frozen) |

**E.6 applicability notes (preserved per Trust Root):**
- E.6a: S-01 mode requirement for Confirmatory — open, owner decides.
- E.6b: δ only where TOST/equivalence procedure used — open if B or C.
- E.6c: Exact claim-bearing family F; candidate 633 cells is NOT automatically the frozen AC-11 family. The Multiple Testing Policy defines family F as size-valid (m,d,ℓ) cells, not 633.
- E.6d: New preregistration only if approved design changes — not applicable (v1.4.0-AC11 remains frozen).

**Not silently imported:** family_size=633, new δ, or new preregistration are NOT imported into the original frozen AC-11 acceptance.

---

## 12. OD-C code identity proposal (Phase C)

### 12.1 Candidate comparison

| Criterion | T1 canonical RC2 | Stage 21 working copy | Stage 23 working copy |
|-----------|-----------------|----------------------|----------------------|
| Path | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` | `AC11_STAGE21_WORK\code\` | `AC11_STAGE23_WORK\code\` |
| P-4 enforcement | NO | NO | YES |
| Static manifest matches actual files | YES (RC2 self-consistent) | YES | NO (2 stale entries — P-9) |
| `_manifest_hash` | `28913cf6…` (frozen) | `28913cf6…` | `28913cf6…` (stale for 2 files) |
| D1 designation | RC2 (Owner Decisions Log D1) | Not designated | Not designated |
| D1' designation | Not designated | Not designated | Not designated (D1' = RC1 v1.4.1-rc1) |
| Frozen preregistration compatible | YES | YES | YES |
| Manifest coverage | 8 files | 8 files | 8 files (2 stale) |
| Imported module closure | Complete | Complete | Complete |
| Serial/parallel parity | YES | YES | YES |
| Test evidence | Stage 21 tests | Stage 21 tests | Stage 23 P-4 tests (12/12) |
| P-1…P-10 status | P-4 not implemented | P-4 partial | P-4 complete; P-9 gap |

### 12.2 OD-C decision

**Most defensible candidate:** This depends on owner intent:

- **Option A (adopt RC2 as-is):** T1 remains canonical. P-4 enforcement is NOT in the frozen code. Code identity unchanged (`28913cf6…`). Zero technical risk to frozen identity, but P-4 protection absent from canonical code.

- **Option B (adopt Stage 23 as frozen implementation):** P-4 enforcement included. Requires regenerating SHA256_MANIFEST.json with actual hashes (new `_manifest_hash`), establishing a new code identity. Requires OD-C owner decision to replace T1. P-9 gap resolved by manifest regeneration.

- **Option C (hybrid):** Keep RC2 as canonical source; document P-4 as a separate enforcement layer not in T1. Preserves T1 identity but P-4 not part of frozen code.

**Recommendation:** Option B is technically strongest (P-4 enforcement in frozen code), but requires OD-C owner decision to establish a new code identity and regenerate the manifest. Option A preserves the existing D1 decision without change.

**OD-C fields:**
- Decision ID: OD-C
- Exact question: Which exact candidate source becomes the frozen implementation — RC2 (T1, D1) or Stage 23 (P-4 complete, requires new identity)?
- Recommended option: Option B (Stage 23), with manifest regeneration and new code identity
- Does NOT authorize: Release Lock creation, new preregistration, Gate modification, confirmatory execution

---

## 13. OD-E independent critic package readiness (Phase C)

### 13.1 Package contents (prepared)

| Component | Status | Location |
|-----------|--------|----------|
| Frozen preregistration v1.4.0-AC11 | READY | `AC11_PREREGISTRATION_V1_4_0_AC11.md` (SHA `F79AFAF6…`) |
| Multiple Testing Policy v1.4.0-AC11-mt | READY | `GITHUB\04_GOVERNANCE\AC11_MULTIPLE_TESTING_POLICY.md` |
| Owner Decisions Log D1–D9 | READY | `GITHUB\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` |
| Candidate code identity (if OD-C approved) | PENDING OD-C | RC2 or Stage 23 |
| Source manifests and provenance inventories | PARTIAL | SHA256_MANIFEST.json (stale — P-9) + this report (E1–E5) |
| Stage 18–23 audit chronology | PARTIAL | Stage 23 report; Stage 18–22 reports not independently re-verified in this campaign |
| Defect and remediation matrix | READY | Section 3 (P-1…P-10) |
| Test commands and reproducible outputs | READY | Section 3 (12 P-4 tests, commands, outputs) |
| §15 lifecycle matrix | READY | Section 4 |
| §16 nine-criterion matrix | READY | Section 5 |
| §20 seven-precondition matrix | READY | Section 6 |
| Known unresolved risks | READY | P-7, P-9, OD-C conflict, OD-D, OD-E, §15 unexecuted items, §16 output-dependent criteria |
| Reviewer questions | READY | Below |

### 13.2 Reviewer independence requirements

- Reviewer must be independent of the implementation (different model provider — ChatGPT/OpenAI per §15).
- Reviewer must NOT simply repeat this agent's conclusion.
- Reviewer must examine primary data, code, formulas, and evidence independently.
- This agent does NOT and CANNOT APPROVE critic signoff (per D9).
- No reviewer appointed or contacted without owner authorization.

### 13.3 Questions the reviewer must answer

1. Is P-4 enforcement correctly implemented (raw bytes, immutable constant, deterministic path, fail-closed, entry-point ordering)?
2. Is P-9 manifest staleness a genuine gap requiring resolution before freeze?
3. Is the OD-C candidate comparison complete and accurate?
4. Are §15 items that can be prepared without confirmatory output correctly specified?
5. Are §16 criteria 4, 5, 8, 9 correctly assessed as SATISFIED?
6. Are §20 preconditions 5, 7 correctly assessed as DONE, and 1, 2, 3, 4 correctly assessed as open?
7. Is the A/B/C distinction correctly preserved?
8. Is the OD-D candidate analysis complete?

### 13.4 OD-E readiness

**Package READY for owner review.** Reviewer not appointed. No signoff recorded. No self-approval.

---

## 14. Release Lock and release authority analysis (Phase C)

### 14.1 Current state

| Item | Status |
|------|--------|
| Release authority | BLOCKED |
| Release Lock for v1.4.0-AC11/RC2 | ABSENT |
| Release Lock exists | Only for v1.4.1-rc4 (`AC11_RELEASE_LOCK.json`, SHA `ea3582a8…`) |
| Release Lock binds | v1.4.1-rc3-DRAFT preregistration, code manifest `e86c052e…`, v1.4.1-rc3 code version |
| `AC11_RELEASE_LOCK.json` in staging | ABSENT (staging references `RELEASE_LOCK_VERSION = "v1.4.0-AC11-rc2"`) |
| Version inconsistency | RC1/RC2/RC4 not aligned |

### 14.2 Normative basis for Release Lock

No operative governance document establishes that a Release Lock is mandatory for the original frozen AC-11 pathway. The Release Lock is part of the proposed Owner Trust Root architecture (Option A), which is NOT adopted. The frozen §20 preconditions do not mention a Release Lock.

**Do not claim** that a proposed architecture automatically became operative policy.

### 14.3 Release Lock readiness checklist (proposed, not created)

| Checklist item | Status |
|---------------|--------|
| Code identity established (OD-C) | PENDING |
| Manifest regenerated and frozen | PENDING (P-9) |
| Preregistration SHA recorded | DONE (`F79AFAF6…`) |
| External timestamp obtained | NOT OBTAINED (M-01) |
| Owner trust root established | NOT ESTABLISHED |
| Release Lock file created | NOT CREATED (not authorized) |
| Release Lock activated | NOT ACTIVATED (not authorized) |

**Do not create or activate the lock.**

---

## 15. Remaining technical defects and completed corrections

### 15.1 Completed corrections (Stage 23, P-4)

- `source_content_hash_preregistration()` rewritten to compare raw-byte SHA-256 against immutable expected `F79AFAF6…EA2E`
- `resolve_preregistration_path()`: single deterministic project-relative candidate, fail-closed, no machine-specific absolute path, no first-existing-wins
- `_enforce_preregistration()`: explicit caller enforcement, raises `RuntimeError` on failure
- Enforcement moved before seed resolution/checkpoint/computation in all serial and parallel entry points
- Removed redundant post-seed `source_content_hash_preregistration()` call
- 12 isolated tests added and passing

### 15.2 Remaining defects

| ID | Severity | Description | Disposition |
|----|----------|-------------|-------------|
| P-9 | MEDIUM | Static `SHA256_MANIFEST.json` has stale hashes for 2 modified runner files | Requires OD-C to decide code identity; then regenerate manifest |
| P-7 | MEDIUM | Gate/Registry wiring and authority unresolved; no authoritative instance selected | Requires OD-D owner decision |
| OD-C conflict | HIGH | D1 (RC2) vs D1' (RC1) code identity conflict | Requires OD-C owner decision |
| M-01 | MEDIUM | No external pre-results timestamp on preregistration | Requires owner-approved timestamp provider |
| Owner Trust Root | HIGH | No owner key, no anchor file, OWNER_AUTHENTICITY = NOT ESTABLISHED | Requires E.1–E.5 owner decisions |

### 15.3 Defects outside A-P not remediated

P-7, P-9: read-only inspection only. No deferred protected changes performed.

---

## 16. All tests, commands, results, and reproducibility evidence

### 16.1 P-4 test command

```powershell
cd D:\ft_userdata\AC11_STAGE23_WORK\code
py D:\ft_userdata\AC11_STAGE23_WORK\tests\test_p4_preregistration_enforcement.py
```

### 16.2 P-4 test results (re-run, 12/12 PASS)

As listed in Section 2.3. All tests use temporary fixture files and monkeypatching; no protected operation invoked.

### 16.3 Hash verification commands

```powershell
Get-FileHash -Path "D:\ft_userdata\AC11_STAGE23_WORK\AC11_PREREGISTRATION_V1_4_0_AC11.md" -Algorithm SHA256
# Expected: F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E

Get-FileHash -Path "D:\ft_userdata\AC11_STAGE23_WORK\STAGE23_P4_FROZEN_PREREGISTRATION_HASH_ENFORCEMENT_REPORT.md" -Algorithm SHA256
# Expected: 6EF02472D12AE71C1478BAEBA7828A857C0461F6212171D965264E61552B1468

Get-FileHash -Path "D:\ft_userdata\AC11_STAGE23_WORK\code\SHA256_MANIFEST.json" -Algorithm SHA256
# Expected: A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D
```

### 16.4 Reproducibility

- Stage 23 report verified at origin/main (blob `eb31cfb6…`, SHA `6EF02472…`, 27321 bytes)
- All file hashes in Stage 23 inventories re-verified against actual files
- P-4 tests re-run and confirmed 12/12
- No protected computation performed; all evidence is static inspection + isolated test execution

---

## 17. Exact owner decision docket (Phase E)

### OD-C — Code identity

| Field | Content |
|-------|---------|
| Decision ID | OD-C |
| Exact question | Which exact candidate source becomes the frozen AC-11 implementation: RC2 (T1, D1 designation) or Stage 23 working copy (P-4 complete, requires new code identity and manifest regeneration)? |
| Why needed | D1 designates RC2; D1' designates RC1 — conflict. P-4 enforcement exists only in Stage 23. Frozen code must include P-4 for §15/§20 integrity. |
| Options | A) Adopt RC2 as-is (T1 unchanged, P-4 not in frozen code). B) Adopt Stage 23 as frozen implementation (new identity, regenerate SHA256_MANIFEST.json, resolve P-9). C) Hybrid: keep RC2 canonical, P-4 as separate layer. |
| Recommended option | B (Stage 23) — strongest technical position, P-4 in frozen code |
| Consequence of A | T1 preserved; P-4 protection absent from canonical code; §15 manifest integrity weaker |
| Consequence of B | New code identity; manifest regenerated (P-9 resolved); P-4 in frozen code; requires owner to replace T1 designation |
| Consequence of C | T1 preserved; P-4 not part of frozen identity; ambiguity about what is "frozen" |
| Dependencies | OD-C must precede any manifest regeneration or Release Lock |
| Does NOT authorize | Release Lock creation, new preregistration, confirmatory execution, Gate modification |
| Evidence needed | Stage 23 file hashes (verified), SHA256_MANIFEST.json staleness (verified) |

### OD-D — Gate/Registry authority

| Field | Content |
|-------|---------|
| Decision ID | OD-D |
| Exact question | Which Gate instance and Registry are authoritative for AC-11 confirmatory: GITHUB `experiment_gate.py`/`hypothesis_registry.py` or staging `experiment_gate_candidate.py`/`ac11_design_registry.jsonl`? |
| Why needed | Two candidate implementations exist with different parameter sets. No authoritative instance established. Gate cannot return ALLOW without registered hypothesis + critic APPROVED. |
| Options | A) GITHUB canonical (`experiment_gate.py`, `hypothesis_registry.py`). B) Staging candidate (`experiment_gate_candidate.py`, staging registry). C) Other (specify). |
| Recommended option | A (GITHUB canonical) — module docstring states "CANONICAL implementation" |
| Consequence of A | Use existing canonical Gate; `AC-11-CI-COVERAGE` must be registered; critic signoff required |
| Consequence of B | Staging candidate has extended parameters (design_record_id, family_manifest, etc.) but is not designated canonical |
| Dependencies | OD-D precedes Gate evaluation; critic signoff (OD-E) precedes Gate ALLOW |
| Does NOT authorize | Gate evaluation, `gate_token` creation, Registry modification |
| Evidence needed | Gate source (read-only inspected), Registry empty state (verified) |

### OD-E — Independent critic

| Field | Content |
|-------|---------|
| Decision ID | OD-E |
| Exact question | Which independent reviewer (different model provider) is authorized to perform the clean-room review, and what materials will be provided? |
| Why needed | §15 requires clean-room reproduction by a different model provider. D9 requires independent critic signoff APPROVED (not self). |
| Options | A) ChatGPT/OpenAI reviewer (per §15 specification). B) Other independent reviewer (owner specifies). |
| Recommended option | A (§15 names ChatGPT/OpenAI) |
| Consequence of A | Reviewer receives critic package (Section 13); independent APPROVED/REJECTED verdict |
| Consequence of B | Owner specifies alternate reviewer; same independence requirements |
| Dependencies | OD-E precedes Gate evaluation (critic signoff is Gate precondition #4) |
| Does NOT authorize | Self-approval, reviewer appointment without owner authorization, signing off on behalf of reviewer |
| Evidence needed | Critic package (Section 13, prepared) |

### Research Status and STOP

| Field | Content |
|-------|---------|
| Decision ID | OD-STOP |
| Exact question | What owner decision resolves Research Status = PAUSED and `autonomous_stop.txt` = STOP, and what controlled procedure must be satisfied first? |
| Why needed | §20 preconditions 1 and 2. Confirmatory execution cannot proceed while PAUSED/STOP. |
| Options | A) Owner lifts PAUSED and addresses STOP after all other preconditions verified. B) Maintain PAUSED/STOP (no confirmatory). |
| Recommended option | A (after OD-C, OD-D, OD-E, external timestamp, Release Lock readiness) |
| Consequence of A | Enables Gate evaluation path (precondition #3) |
| Consequence of B | Confirmatory remains blocked indefinitely |
| Dependencies | All other §20 preconditions should be satisfied first |
| Does NOT authorize | Confirmatory execution, seed consumption, Gate evaluation |
| Evidence needed | Current state: PAUSED, STOP (verified) |

### Release authority

| Field | Content |
|-------|---------|
| Decision ID | OD-RELEASE |
| Exact question | What operative governance requirement controls Release Lock creation, and is a specific owner decision required before release readiness? |
| Why needed | Release authority BLOCKED. No Release Lock exists for v1.4.0-AC11/RC2. Proposed Owner Trust Root architecture is not adopted. |
| Options | A) Owner decides Release Lock is required (adopts trust root architecture). B) Owner decides Release Lock not required for original frozen pathway. C) Defer. |
| Recommended option | B (no Release Lock required by frozen §20; no operative governance mandates it) |
| Consequence of A | Requires E.1–E.5 implementation, owner key, anchor file, bootstrap |
| Consequence of B | Release authority remains BLOCKED until other preconditions met; no Lock created |
| Dependencies | OD-C (code identity) must precede any Release Lock |
| Does NOT authorize | Release Lock creation or activation |
| Evidence needed | Release Lock absent for v1.4.0-AC11/RC2 (verified); only v1.4.1-rc4 lock exists |

### Gate evaluation

| Field | Content |
|-------|---------|
| Decision ID | OD-GATE |
| Exact question | What explicit authorization is needed for an actual Gate evaluation, and what prerequisites must be independently verified first? |
| Why needed | §20 precondition #3 is an actual Gate result. Gate evaluation requires registered hypothesis + critic APPROVED + owner authorization. |
| Prerequisites | OD-C, OD-D, OD-E completed; `AC-11-CI-COVERAGE` registered; critic signoff APPROVED; Research Status lifted; STOP addressed |
| Required authorization | Separate owner authorization for actual Gate evaluation |
| Result to record | Actual GateVerdict (ALLOW or BLOCK) — not a prediction |
| Does NOT authorize | Confirmatory execution (Gate ALLOW is only precondition #3 of 7) |
| Evidence needed | Gate source (read-only), current BLOCK state (verified) |

### Confirmatory execution

| Field | Content |
|-------|---------|
| Decision ID | OD-CONF |
| Exact question | What explicit authorization is needed for Series A (seed 555774268) and Series B (seed 2026112704)? |
| Conditions | All 7 §20 preconditions satisfied; Gate returns ALLOW; critic APPROVED; external timestamp obtained |
| Series A | Seed 555774268 (fresh, via `secrets`) |
| Series B | Seed 2026112704 (reserved, unused) — NOT substituted for A |
| Does NOT authorize | Seed consumption, protected Monte Carlo, checkpoint resume, holdout access |
| Evidence needed | Seed allocation documented (D6, verified) |

### Owner Trust Root (E.1–E.6)

| Field | Content |
|-------|---------|
| Decision ID | OD-TRUST |
| Exact question | Which E.1–E.6 decisions are applicable to the original frozen AC-11 pathway, and which is the owner choosing (frozen pathway vs. trust root architecture)? |
| E.1–E.5 | Architectural trust root decisions (owner key, anchor, signature format, key storage, revocation) — PROPOSED, not operative |
| E.6a | S-01 mode — OPEN, owner decides (conditional for Confirmatory) |
| E.6b | δ margin — OPEN if B or C |
| E.6c | Family F (633 candidate not automatic) — OPEN |
| E.6d | New preregistration — not applicable (v1.4.0-AC11 frozen) |
| Recommended option | Owner chooses frozen AC-11 pathway (v1.4.0-AC11, Reading B, 12 methods) — trust root decisions deferred unless owner adopts architecture |
| Does NOT authorize | Trust root implementation, key creation, signature, Release Lock |

---

## 18. Recommended decision sequence

| Order | Decision | Why first | Enables immediately after |
|-------|----------|-----------|---------------------------|
| 1 | OD-C (code identity) | Foundation for manifest, Release Lock, OD-D | Manifest can be regenerated; P-9 resolved; OD-D has concrete code to evaluate |
| 2 | OD-D (Gate/Registry authority) | Needed for Gate evaluation; `AC-11-CI-COVERAGE` registration path | Gate can be evaluated once hypothesis registered |
| 3 | OD-E (independent critic) | Critic signoff is Gate precondition #4 | Gate can return ALLOW (with other preconditions) |
| 4 | OD-STOP (Research Status/STOP) | §20 preconditions 1, 2 | Remaining governance blockers cleared |
| 5 | OD-RELEASE (Release Lock) | Only if owner adopts trust root architecture | Release Lock can be created (if adopted) |
| 6 | OD-GATE (Gate evaluation authorization) | Requires 1–4 complete; actual Gate result | Actual GateVerdict recorded |
| 7 | OD-CONF (confirmatory Series A+B) | Requires all §20 preconditions + Gate ALLOW | Confirmatory execution can begin |

**First decision: OD-C.** It unblocks OD-D (concrete code identity for Gate to evaluate), P-9 (manifest regeneration), and everything downstream. It is the smallest decision with the largest downstream effect.

---

## 19. Explicit list of prohibited/unperformed operations

The following operations were NOT performed in this campaign (authorization §5):

- [X] Modify the frozen preregistration — NOT performed
- [X] Change its expected SHA-256 — NOT performed
- [X] Rewrite §15, §16, §20, or any frozen statistical acceptance criterion — NOT performed
- [X] Modify or replace the original T1 source — NOT performed
- [X] Modify the frozen eight-file RC2 manifest — NOT performed (SHA256_MANIFEST.json read-only)
- [X] Designate a new canonical code identity — NOT performed (OD-C prepared, not executed)
- [X] Create or activate a Release Lock — NOT performed
- [X] Modify the Experiment Gate — NOT performed (read-only inspection)
- [X] Modify the authoritative Registry or Registry data store — NOT performed
- [X] Create, alter, or consume `gate_token` credentials — NOT performed
- [X] Register/approve/activate confirmatory hypothesis through unapproved route — NOT performed
- [X] Remove STOP files or change Research Status from PAUSED — NOT performed
- [X] Set `can_run_confirmatory` to ALLOW — NOT performed
- [X] Declare independent critic approval — NOT performed
- [X] Execute Confirmatory A or B — NOT performed
- [X] Consume/advance/initialize protected confirmatory seeds — NOT performed
- [X] Access protected holdout data — NOT performed
- [X] Resume protected checkpoints — NOT performed
- [X] Run confirmatory Monte Carlo computations — NOT performed
- [X] Execute serial/parallel numerical-equivalence benchmark — NOT performed (specification prepared only)
- [X] Create a new preregistration to bypass original criterion — NOT performed
- [X] Replace blocked authority decision with implementation assumption — NOT performed
- [X] Publish or modify existing GitHub report files — NOT performed (one new file to be added)

---

## 20. Final AC-11 readiness disposition

| Dimension | Status |
|-----------|--------|
| Technical correctness (P-4) | VERIFIED (P-4 complete); P-9 gap identified |
| Methodological correctness | §15/§16/§20 matrices built; output-dependent criteria unsatisfied (blocked) |
| Governance correctness | All owner decisions identified; none made on owner's behalf |
| Evidence correctness | Hashes verified; static manifest stale (P-9); no external timestamp |

**Overall AC-11 status: BLOCKED_BY_OWNER_DECISION**

AC-11 PASS is NOT established and cannot be claimed. The path to PASS requires:
1. OD-C code identity decision (unblock P-9, manifest)
2. OD-D Gate/Registry selection
3. OD-E independent critic APPROVED
4. OD-STOP: Research Status lifted, STOP addressed
5. Actual Gate evaluation → ALLOW (precondition #3 of 7)
6. External pre-results timestamp (M-01)
7. Confirmatory Series A + B execution (seeds 555774268 + 2026112704)
8. Serial/parallel equivalence (rtol=1e-12, atol=1e-15)
9. Clean-room independent reproduction (different provider)
10. All 9 §16 criteria satisfied (conjunctive)

No step has been falsely represented as complete. No PASS is claimed.

---

## 21. Publication readiness

This report is prepared as one new file for publication on `Mark1l888/GITHUB`, branch `main`, per Part XI rules:
- Detached worktree based on `origin/main` = `e1d8c7b2dcc0dd9d6019153d1af447615b751deb`
- Exactly one new report file added
- No existing file modified
- Regular commit, fast-forward push only

**Report file name:** `AC11_AUTONOMOUS_RECOVERY_CAMPAIGN_STAGE24_OWNER_DECISION_READINESS.md`

---

*End of Stage 24 report.*
