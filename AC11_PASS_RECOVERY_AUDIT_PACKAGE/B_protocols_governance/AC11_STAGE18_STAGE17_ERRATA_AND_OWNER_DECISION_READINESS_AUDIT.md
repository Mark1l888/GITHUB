# HYBRID 3.0 — STAGE 18: STAGE 17 ERRATA RECONCILIATION AND OWNER DECISION READINESS AUDIT

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation
**Original objective (unchanged):** Genuine AC-11 PASS under frozen preregistration v1.4.0-AC11, with all nine conjunctive §16 conditions satisfied.
**Report (local):** `D:\ft_userdata\AC11_STAGE18_STAGE17_ERRATA_AND_OWNER_DECISION_READINESS_AUDIT.md`
**Report (GitHub target):** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE18_STAGE17_ERRATA_AND_OWNER_DECISION_READINESS_AUDIT.md`
**Package under audit:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`
**Repository:** `Mark1l888/GITHUB` (audited local clone `D:\ft_userdata\GITHUB_CLONE\`)
**Designated RC2 source (T1):** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`
**Frozen preregistration:** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md`, SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`
**Date:** 2026-12-03
**Mode:** STRICT READ-ONLY reconciliation. No implementation, no simulation, no tests, no owner decisions, no Gate call.
**Stage relationship:** Stage 16 resolved D1 = T1. Stage 17 audited T1 against frozen v1.4.0-AC11. Stage 18 reconciles Stage 17's internal contradictions from primary evidence only. Stage 18 is a separate addendum; Stage 8–17 are not edited.

---

## 1. Executive verdict

Stage 17's substantive technical findings are **largely CONFIRMED**, but the report contains **four material internal inconsistencies** that must be corrected before it can be used as an owner-decision basis:

1. **Wrapper membership (Audit A).** Stage 17 §2.3 (line 65) and §9.1 (line 412) correctly record `run_main_wrapper.py` as one of the eight RC2 manifest entries; §9.2 (lines 429, 436, 442) correctly records that the *runtime hash functions* omit it. But §20 answer #10 (line 740) states that the *eight-file manifest* omits `run_main_wrapper.py`. That statement is **CONTRADICTED** by primary bytes: the wrapper is entry #6 with digest `52d234be…`, and the recomputed aggregate `_manifest_hash` is `28913cf6…`. The wrapper needs **no static-manifest change**; it needs a **runtime-hash coverage correction** plus path and test corrections.
2. **D7 / three manifests (Audit B).** D7 refers to the **T1-root** `AC11_SOURCE_MANIFEST_SHA256.json` inside the rc2-fixed release directory (content `_manifest_hash = 28913cf6…`), **not** to the T3 repository-level `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` (`e86c052e…`). Both files exist with different basename-colliding paths and different source trees. D7 is **VERIFIED** and honored by primary artifacts; the `e86c052e…` file is a separate T3 artifact and does not contradict D7.
3. **§20 count (Audit C).** Stage 17's seven-row table yields **3 DONE (#5, #6, #7), 3 NOT DONE (#1, #2, #3), 1 PENDING (#4)**. Stage 17's summary (line 784) reports "2 DONE, 3 NOT DONE, 1 PENDING" and silently drops row #7. Correct count: **3 / 3 / 1**. Row #7 is formally DONE (D6 + preregistration) while the T1 implementation still embeds consumed seed `2026112703` — a technical blocker, not a formal-precondition failure.
4. **Gate plumbing (Audit D).** T1 constructs `ExperimentGate()` with **no Registry**, and the external Gate defaults `permitted_data_sources` to an **empty set**. Static source therefore predicts **BLOCK** (check 1 "no registry configured"; check 8 `"synthetic"` not permitted; checks 2/3/4/5 "no hypothesis"). **No Gate was executed; no runtime verdict was observed.** Stage 17's minimum remediation list omits explicit configuration of `permitted_data_sources=["synthetic"]` — this is a separate required Gate-plumbing correction.

**All governance restrictions remain unchanged:** Research Status PAUSED; `autonomous_stop.txt` = `STOP` (6 bytes); `can_run_confirmatory` NOT ALLOW; independent critic signoff PENDING; §16 #6 NOT SATISFIED; §16 #7 SCIENTIFICALLY UNCERTAIN; §16 #9 SATISFIED (subject to prior normative reconciliation); Confirmatory A `555774268` and Confirmatory B `2026112704` reserved and unused; `2026112703` consumed and prohibited.

**Overall status: NO-GO.** Original protocol-preserving feasibility remains **plausible but PARTIALLY established**: static statistical conformance is verified, numerical equivalence and the full provenance/Gate closure are not. No PASS is manufactured.

---

## 2. Repository and commit provenance

### 2.1 Git state (primary `git` inspection, fetch performed)

| Item | Value |
|---|---|
| Remote `origin` | `https://github.com/Mark1l888/GITHUB.git` |
| `origin/main` after `git fetch origin` | `87d2f1a0f43f21fa5052fc5c15649fc27ed72783` |
| Local `main` | `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` (Stage 13 report commit) |
| Local vs origin/main | behind by 4 report-only commits |
| Working tree at start | clean (`git status --porcelain` empty) |
| Commits after Stage 16 (`fa67063…`) | `87d2f1a` — Stage 17 report only |
| Commits after Stage 17 | **NONE** — `origin/main` IS the Stage 17 commit |
| Stage 17 present | YES, commit `87d2f1a0f43f21fa5052fc5c15649fc27ed72783` |

Stage 17 §2.1 (lines 38–44) recorded `origin/main = fa67063…` (Stage 16) because it was written before its own publication. At Stage 18, `origin/main` is the Stage 17 commit itself; this is a **chronological reporting artifact, not a defect** in Stage 17's evidence.

### 2.2 Published-blob verification

| Artifact | Git blob (origin/main) | Raw SHA-256 of published bytes | Bytes |
|---|---|---|---|
| Stage 17 report | `6f8ee27f36db337f95c1d620001195ed8be132db` | `37E66334067E1463B0A77D727B5EEE8E863CBC97589F177351EA5BA89272F636` | 87013 |
| Stage 16 report | `4524f87a7a7c75254377f0b982488aebfc32b0be` | `77D60D69E055E5E31682DE402DC6C81AE4F540D94B024E2DFD2C7F2AF8821719` | 66145 |
| Owner Decisions Log | `337bae45428ce7e3ca09e20cca56c5bc576d2aaf` | `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` | 14354 |
| Frozen preregistration v1.4.0-AC11 | `aa61b566debe3bf24114a0176e39f7f90df54167` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | 26974 |

The frozen preregistration SHA-256 recomputed from the published bytes equals the mandated value exactly — **VERIFIED**. The published Stage 17 report is the exact current version at `origin/main`; no post-publication edit exists.

### 2.3 Source trees kept separate

| Tree | Path | Git identity | RC2 manifest `28913cf6…`? |
|---|---|---|---|
| T1 — designated RC2 | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` | none (external to git) | **YES — all 8 raw LF bytes** |
| T2 — `rc2_canonical_code/` | `D:\ft_userdata\GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\` | tracked, CRLF checkout | YES — LF-normalized = manifest |
| T3 — `02_SOURCE_CODE/` | `D:\ft_userdata\GITHUB_CLONE\02_SOURCE_CODE\` | tracked, active on local main | NO — 4 of 8 diverge |
| Repository-level manifest dir | `GITHUB_CLONE\05_SEEDS_AND_MANIFESTS\` | tracked | separate T3 artifact |
| RC3/RC4 release artifacts | `…\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` | tracked | separate RC3 identity |

D1 designates **T1 only** (Owner Decisions Log lines 19–36). T2 is a content mirror; T3 is a different identity and must not be substituted.

---

## 3. Stage 17 internal consistency errata

| ID | Stage 17 location | Claim as written | Corrected finding | Verdict |
|---|---|---|---|---|
| X1 | §2.3 line 65; §9.1 line 412 | `run_main_wrapper.py` IS in the 8-file RC2 manifest | Correct. Entry #6, digest `52d234be…`. | VERIFIED |
| X2 | §9.2 lines 429, 436, 442 | `run_main_wrapper.py` omitted from runtime hash functions | Correct. Runtime functions hash 6–7 `sys.modules` modules only. | VERIFIED |
| X3 | §20 answer #10 line 740 | "eight-file manifest … Omits Gate, Registry, hypotheses.jsonl, run_main_wrapper.py" | **Wrong.** The eight-file manifest includes the wrapper. It omits Gate, Registry, hypotheses.jsonl (and env/AC2025 fallback). Correct statement belongs to the *runtime/closure* layer, not the static manifest. | CONTRADICTED |
| X4 | §16 §20 summary line 784 | "2 DONE, 3 NOT DONE, 1 PENDING" | Seven rows give 3 DONE, 3 NOT DONE, 1 PENDING; row #7 dropped from summary. | CONTRADICTED |
| X5 | §13 Phase E lines 676–680; line 700 | "§20 preflight (7 preconditions)" performed before Gate evaluation (E3→E4) | §20 #3 (`can_run_confirmatory=ALLOW`) **is** the Gate result; only six conditions can be checked pre-Gate. Logical ordering correction required. | CONTRADICTED (ordering) |
| X6 | §13 Phase E line 676 | Release Lock E1 depends on D4 (review stored) | Does not depend on D5 (review-provenance verification). Review provenance must be verified before Release Lock creation. | PARTIALLY VERIFIED |
| X7 | §12/§20 Q4, Q6 | Gate treated as having "returned BLOCK" in §20 row #3 evidence (line 778) | No Gate call was executed in Stage 17 or 18. Correct wording: "static source predicts BLOCK; no observed runtime verdict". | CONTRADICTED (wording) |
| X8 | §11.3 line 547 footnote "OD-C (already D6)" | Seed change tagged as OD-C with D6 reference | D6 is the owner seed-allocation decision; code-identity redesignation is OD-C. Distinct decisions; footnote conflates them. | PARTIALLY VERIFIED |
| X9 | §9.3 line 450 and §11.3 line 423 | "Eight executable RC2 modules … + `run_main_wrapper.py`" | The wrapper is already one of the eight; "+ wrapper" double-counts it. Correct: "eight modules, including the wrapper". | CONTRADICTED (phrasing) |
| X10 | D1 line 29 ("byte-consistent"); D7 line 140 | Top-level manifest "byte-consistent" with `code\SHA256_MANIFEST.json` | The two are **value-identical** (same eight entries, same `_manifest_hash`) but not byte-identical: 835 vs 837 bytes, trailing `7d` vs `7d 0d 0a`. The wording is imprecise; the identity claim itself holds. | PARTIALLY VERIFIED |

Stage 17 §2.1's `origin/main` value (X-chronology) is a timing artifact and is not counted as an erratum.

---

## 4. Eight-file manifest vs runtime hash reconciliation (Audit A)

### A1 — Static eight-file manifest

Primary file: `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\SHA256_MANIFEST.json` (raw file SHA-256 `A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D`, 835 bytes).

| # | File | Digest (T1 raw = manifest line) | Manifest line |
|---|---|---|---|
| 1 | `ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | 3 |
| 2 | `dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` | 4 |
| 3 | `dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` | 5 |
| 4 | `run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | 6 |
| 5 | `run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | 7 |
| 6 | **`run_main_wrapper.py`** | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` | **8** |
| 7 | `stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` | 9 |
| 8 | `stats_ac_ci.py` | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` | 10 |
| — | `_manifest_hash` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | 2 |

All eight on-disk T1 files were re-hashed independently: every digest matches the manifest exactly; all are LF-native (0 CRLF pairs). `make_manifest.py` is present but excluded (digest `970338ff…`), per D1/D7. Aggregate recomputation in memory — SHA-256 over the eight sorted per-file hex digests, each as UTF-8 bytes followed by `b"\0"` (algorithm from T1 `make_manifest.py` lines 24–28) — reproduces `28913cf6…` exactly. **VERIFIED.**

### A2 — Runtime hash coverage (separate mechanism)

T1 `run_ac11_confirmatory_parallel.py`:

| Function | Lines | Hashed set | Wrapper? | Compared to RC2 manifest? |
|---|---|---|---|---|
| `source_content_hash_manifest()` | 268–315 | 6 `sys.modules` names (285–292) + serial runner conditionally (297–298) | **NO** | **NO** |
| `source_content_hash_full()` | 334–378 | same 6 (+conditional) via `module.__file__`, dict form | **NO** | **NO** (not called) |
| `source_content_hash_preregistration()` | 318–331 | `AC11_PREREGISTRATION_V1_3_0_AC11.md` (line 326) | N/A | NO (wrong document) |
| `source_hash()` (deprecated) | 243–265 | 4 path-dependent files, incl. AC2025_CODE copies | NO | NO |
| `source_content_hash_files()` (common) | `ac11_runner_common.py` 617–631 | caller-supplied paths | depends | NO (no callers in T1) |

Callers: `ac11_runner_common.py:225,234`; parallel `:1048–1049,1294–1295,1579–1580`; serial `:903–904`. No runtime comparison against `28913cf6…` exists; `verify_runtime_provenance_against_manifest()` is absent from T1 (exists only in T3). Hash inputs are raw bytes (`module.__file__` contents), so a CRLF checkout or a stale imported namesake would change the result or poison provenance.

**Four distinct layers must not be conflated:**
- **A. Static eight-file RC2 manifest membership** — wrapper PRESENT.
- **B. Runtime `sys.modules` hash coverage** — wrapper ABSENT.
- **C. Complete executable dependency closure** — omits Gate, Registry, `hypotheses.jsonl`, env packages, AC2025 fallback; wrapper present statically but not in runtime hash.
- **D. Release Lock identity** — binds to RC3 (`e86c052e…`), not RC2.

### A3 — Minimum remediation scope for the wrapper

- Static manifest: **no change** — the wrapper is already listed. Do not add it a second time.
- Runtime hash: **required coverage correction** — include the wrapper (and Gate/Registry per owner decision) and guard `module.__file__` against stale namesakes; normalize line endings or reject CRLF.
- Path correction: **required** — `run_main_wrapper.py:3–4` hardcodes `AC11_CI_COVERAGE_STAGING\code` and `HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code`, neither of which is T1.
- Test changes: **required for applicability** — repository tests target `GITHUB_CLONE/code` and RC3 expectations, not T1.

---

## 5. D7 and exact manifest-path reconciliation (Audit B)

### B1 — Exact paths and hashes

| # | Exact absolute path | Exists | Raw SHA-256 (file bytes) | `_manifest_hash` | Entries | Source tree | D1/D7/§14 ref? | T1 runner reads? |
|---|---|---|---|---|---|---|---|---|
| 1 | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json` | YES | `9E84EBD54B45C65EB3B3AF888C2B4212518C3B20E16D210C7465ABA376BA5634` (837 B) | `28913cf6…` | 8 | T1 RC2 | **YES — D7, §14** | NO (static artifact) |
| 2 | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\SHA256_MANIFEST.json` | YES | `A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D` (835 B) | `28913cf6…` | 8 | T1 RC2 | **YES — §0, §14, D1, D7** | NO |
| 3 | `D:\ft_userdata\GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json` | YES | blob `0aefbcf6fc41d51870408435f7aff50a0d642714` (825 B, LF-normalized) | `28913cf6…` | 8 | T2 mirror | same artifact as #2 | NO |
| 4 | `D:\ft_userdata\GITHUB_CLONE\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | YES | blob `f886d19f390a9e58b06a2e389692a35723983c9d` (921 B) | `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9 (extra `hypothesis_registry.py`) | T3 `02_SOURCE_CODE/` | NO | NO |
| 5 | `…\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` | YES | blob `ef1124c9cec633c4ddd519647889d51b24957fd0` (1164 B) | `e86c052e…` (referenced) | references #4 | RC3 draft | NO | NO |

Files #1 and #2 have identical JSON content and identical `_manifest_hash` and eight entries; they differ only by a trailing CRLF after the closing brace (#1 ends `7d 0d 0a`, #2 ends `7d`), which is why their raw file hashes differ. File #4 differs from #2 in four per-file digests (`ac11_runner_common.py` `444338fd…` vs `df4ca44c…`; `run_ac11_confirmatory.py` `ddb5e58c…` vs `f9601335…`; `run_ac11_confirmatory_parallel.py` `6b189785…` vs `88e1d4f4…`; `stats_ac_ci.py` `e242a294…` vs `c2840c37…`) and adds a ninth entry. Files #1/#2/#3 vs #4/#5 are **not byte-for-byte identical** and represent different source identities. Additionally, the `e86c052e…` file is a **manifest snapshot**, not a live working-tree hash: on-disk `GITHUB_CLONE\02_SOURCE_CODE\` digests (e.g. `ac11_runner_common.py` `41aeed66…`) do not match its recorded entry (`444338fd…`). This reinforces that e86 is a separate T3/RC3 artifact and cannot serve as RC2 authority.

### B2 — D7 interpretation

D7 exact text (Owner Decisions Log lines 133–147):
- 135: "RC2 code manifest and top-level source manifest must be fully agreed. Use actual executable file hashes."
- 137: "regenerate top-level source manifest against rc2-fixed code (already consistent in RC2)".
- 140: "RC2 top-level `AC11_SOURCE_MANIFEST_SHA256.json` now matches `code\SHA256_MANIFEST.json`".
- 141: "All 8 executable modules covered by `code\SHA256_MANIFEST.json` (`ac11_runner_common.py`, both runners, `dgp_ac.py`, `stats_ac.py`, `stats_ac_ci.py`, `dev_tasks.py`, `run_main_wrapper.py`)."
- 146: "`AC11_SOURCE_MANIFEST_SHA256.json` (manifest hash `28913cf6…`) recorded in execution manifest."

Path context, release directory (`…-rc2-fixed`), chronology (RC2 DEFECT-015 fix), and explicit wording identify **the T1-root manifest (#1)**, not the repository-level T3 manifest (#4). Frozen §14 line 270 corroborates: "The top-level `AC11_SOURCE_MANIFEST_SHA256.json` is consistent with `code\SHA256_MANIFEST.json` (RC2 fixed the residual DEFECT-015). All 8 executable modules are covered."

Answers to B2 questions:
1. Does D7 refer to T1-root? **YES.**
2. Does that file match T1's eight-file manifest? **YES** — same `_manifest_hash` and same eight entries; semantically identical JSON.
3. Is the `e86c052e…` repository-level file later/separate? **YES — separate artifact for a different source tree (T3).** Its later/independent status is not established by creation timestamp in the available evidence, so its chronology relative to D7 is **UNKNOWN**; its identity distinction is VERIFIED.
4. Does `e86c052e…` contradict D7? **NO.** It is a different source tree; D7's "top-level manifest" is the T1-root file.
5. Does any binding document require T3's manifest to equal RC2? **NO.** §14 and D7 name the rc2-fixed top-level manifest, not `05_SEEDS_AND_MANIFESTS`.
6. Is D7 accurately recorded and honored? **YES.**

**Verdict: D7 VERIFIED.** Stage 16's line 255 and Stage 17's implicit framing created a basename-collision confusion; the primary artifacts honor D7. No addendum or amendment to D7 is made.

### B3 — Provenance architecture distinction

| Manifest / identity | Authority for frozen v1.4.0-AC11? | Why |
|---|---|---|
| T1 code `SHA256_MANIFEST.json` (`28913cf6…`) | **AUTHORITATIVE for executable code** | D1 designation + §0/§14 + byte match to all 8 T1 files |
| T1-root `AC11_SOURCE_MANIFEST_SHA256.json` (`28913cf6…`) | **AUTHORITATIVE release/source manifest** | D7 + §14; same content identity as code manifest |
| T2 mirror manifest (`28913cf6…`) | corroborating mirror only | D1 designates T1 path, not T2 |
| T3 repo-level `e86c052e…` | **NOT authoritative for RC2** | Different source identity (T3), referenced only by RC3 Release Lock |
| Runtime dependency hash | diagnostic only today | Not compared to RC2 manifest; incomplete coverage |
| RC3/RC4 Release Lock source manifest | **NOT authoritative** | Binds `v1.4.1-rc3` draft, not v1.4.0-AC11/RC2 |

Authority must not be silently migrated from T1 to T3.

---

## 6. Seven-condition §20 recalculation (Audit C1)

Frozen §20 (preregistration lines 364–372) has exactly seven rows. Correct matrix:

| # | Precondition | Stage 17 row status | Corrected status | Evidence / distinction |
|---|---|---|---|---|
| 1 | Research Status lifted from PAUSED | NOT DONE | **NOT DONE** | Status = PAUSED |
| 2 | `autonomous_stop.txt` addressed per governance | NOT DONE | **NOT DONE** | File = `STOP` (6 bytes), verified this stage |
| 3 | `can_run_confirmatory = ALLOW` | NOT DONE | **NOT DONE (post-Gate)** | Gate returns BLOCK **by static prediction**; no runtime verdict observed. #3 is the Gate result itself. |
| 4 | Independent critic signoff = APPROVED | PENDING | **PENDING** | No critic appointed; no `AC-11-CI-COVERAGE` review; registry has 0 APPROVED reviews |
| 5 | Preregistration v1.4.0-AC11 SHA-256 recorded | DONE | **DONE** | `F79AFAF6…` recomputed and recorded |
| 6 | Canonical code RC2 designated | DONE | **DONE** | D1 designates T1; RC2/content identity verified. Version-mismatch is a separate implementation blocker. |
| 7 | Seed allocation resolved (555774268 A / 2026112704 B) | DONE (prereg) / NOT in code | **DONE** (formal) | D6 + §2 element 14 + §11 allocate seeds; T1 still embeds consumed `2026112703` — technical implementation blocker, not a formal-precondition failure |

**Correct count: 3 DONE (#5, #6, #7); 3 NOT DONE (#1, #2, #3); 1 PENDING (#4).** Stage 17's summary (line 784) is **CONTRADICTED**.

### C2 — Pre-Gate / Gate / post-Gate sequence

Precondition #3 is the Gate result. Therefore all seven cannot be marked complete before evaluating the Gate.

**Pre-Gate review (six conditions):** verify §20 #1, #2, #4, #5, #6, #7. Confirm owner authorization, canonical source identity, final frozen source bytes, manifest, reviews, and review-provenance verification.
**Gate evaluation:** execute a real authorized `can_run_confirmatory` call **only in a future separately authorized stage**; capture the actual verdict. Do not predict or fabricate ALLOW.
**Post-Gate completion:** if and only if the Gate returns ALLOW, close §20 #3; then independently recheck all seven conditions as a completed preflight.

This is a **logical ordering correction**, not authorization to call the Gate now.

### C3 — Corrected dependency sequence

Stage 17 §13 already separates owner authority (A), remediation (B), source freeze (C), review/self-audit (D), release/governance (E), execution (F), adjudication (G), but contains two ordering defects (X5, X6). Corrected ordering:

1. Owner authorization (OD-A…OD-F) — no technical change. Owner appoints critic but **does not predetermine verdict**.
2. Technical remediation — on one canonical source; wire Gate(registry=Registry); register hypothesis; fix provenance/runtime hash/paths/tests.
3. Final source freeze — freeze bytes exactly once.
4. Manifest generation — recompute after all source changes.
5. Independent self-audit — §16 #6 artifact against final source.
6. Independent critic review — on exact final source identity + frozen preregistration.
7. Review-provenance verification — critic identity and verdict authenticity.
8. Release Lock creation — **after** steps 3–7 (verify review provenance first).
9. Release Lock verification.
10. **Six-condition pre-Gate review** (#1,#2,#4,#5,#6,#7).
11. **Gate evaluation** (real, authorized, separate stage).
12. **Final seven-condition §20 verification** (close #3 only if Gate = ALLOW).
13. Separate owner authorization for Confirmatory A → A (seed `555774268`).
14. Separate owner authorization for Confirmatory B → B (seed `2026112704`).
15. Final §16 adjudication (all nine conjunctive conditions).

No circular dependencies: Gate ALLOW is never placed before Gate evaluation; Release Lock never precedes final source identity and required independent reviews.

---

## 7. Gate constructor and permitted-data-source assessment (Audit D)

### D1 — Constructor defaults (external Gate, `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py`)

`ExperimentGate.__init__` lines 558–566:
- `registry=None` → `self.registry = registry` (line 564) → **None** when omitted.
- `permitted_data_sources: Optional[list[str]] = None` → `self.permitted_data_sources = set(permitted_data_sources or [])` (line 565) → **empty set** when omitted.
- `holdout_guard: Optional[HoldoutGuard] = None` → `self.holdout_guard = holdout_guard or HoldoutGuard()` (line 566) → **default `HoldoutGuard()`** with no registered holdout paths; `is_holdout("synthetic")` = False (lines 398–408, 509–511).

Stage 17's report of `self.registry = None` and default empty permitted sources is **CONFIRMED** by recomputation. The external Gate file's SHA-256 was independently recomputed as `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` and the external Registry implementation's SHA-256 as `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` — both match Stage 17 E15/E16 citations.

### D2 — Gate checks with T1 arguments

T1 serial `run_ac11_confirmatory.py:1145–1164` and parallel `:1893–1912` both use `gate = ExperimentGate()` (no arguments), then pass `hypothesis_id="AC-11-CI-COVERAGE"`, `data_version="v1.3.0-AC11"`, `params={…}`, `data_source="synthetic"`, `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"`, `metrics={"primary_metric":"ci_coverage"}`, `critic_signoff=None`, `critic_id=None`, and Phase-A fields `n_eff=10000.0, mde=0.10, expected_power=0.80, hypothesis_family_id="AC-11-CI-FAMILY", multiplicity_method="holm", family_size_m=12`.

| Check | Gate lines | T1 argument/state | Static inference | Executed in Stage 17/18? |
|---|---|---|---|---|
| 1 `hypothesis_registered` | 624–633 | `self.registry=None` | **FAIL** — "no registry configured" | NO |
| 2 `status_permits_confirmatory` | 635–645 | no hypothesis (registry None) | **FAIL** — "no hypothesis" | NO |
| 3 `critic_signoff_approved` | 647–667 | `critic_signoff=None`, `critic_id=None`, no reviews | **FAIL** — "no hypothesis" | NO |
| 4 `data_version_fixed_and_matched` | 669–679 | no hypothesis; also `v1.3.0-AC11` wrong | **FAIL** — "no hypothesis" | NO |
| 5 `params_fixed_and_matched` | 681–691 | no hypothesis | **FAIL** — "no hypothesis" | NO |
| 6 `metrics_defined` | 693–698 | `primary_metric="ci_coverage"` | **PASS** | NO |
| 7 `protocol_approved` | 700–705 | non-empty string, v1.3.0 filename | **PASS (weak)** — only `protocol.strip() != ""`; no version validation | NO |
| 8 `data_source_permitted_not_holdout` | 707–714 | `data_source="synthetic"`; permitted set empty | **FAIL** — `synthetic` not in empty set | NO |
| 9–14 Phase A | 725–801 | all provided and valid | **PASS** | NO |
| Verdict assembly | 805–813 | `all_pass = all(...)` | **BLOCK** (static prediction) | NO |

Registry data `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` (56 lines, 227566 bytes) contains **no `AC-11-CI-COVERAGE`** record and **zero** `APPROVED` reviews (primary read). Wording discipline: "static source predicts BLOCK"; "Gate was not executed"; "no observed runtime verdict". No claim that "Gate returned BLOCK" is made.

### D3 — Minimum remediation list correction

Stage 17 §8.4 lists: authoritative Gate, authoritative Registry, pass Registry to Gate, register hypothesis, genuine critic approval, correct version/protocol pins. It does **not** explicitly include the empty permitted-data-source configuration.

**Additional required Gate-plumbing correction (separate):** T1 must explicitly configure `permitted_data_sources=["synthetic"]` (or the owner-designated equivalent) on the authoritative Gate for the frozen synthetic-only experiment. Otherwise check 8 fails even after Registry/critic/version corrections. This is distinct from HoldoutGuard (already default-fail-closed), Registry, hypothesis, critic review, and version/parameter matching. Neither Gate nor runner is changed in Stage 18.

---

## 8. Layered provenance architecture (Audit E)

Do not merge all components into a single executable code manifest. Correct separation:

**E1 Executable source identity.** Eight designated RC2 modules + `run_main_wrapper.py` (already in static manifest) + owner-designated Gate and Registry implementations + `gate_token.py` **only if actually imported/used** + any dynamically imported executable source. D7 requires all imported modules/configurations/runner dependencies be included *as actual hashes*; it does not require mutable registry data inside the eight-file manifest. Gate/Registry are not presently in the eight-file manifest and require owner decision OD-D before inclusion.

**E2 Runtime environment identity.** Python implementation/version, NumPy and SciPy versions, other result-affecting packages, environment lock, relevant environment variables, path configuration. These affect numerical reproducibility (RNG bit-stream, BLAS, floating-point); currently **not captured** in any manifest. Identity capture is an open provenance gap.

**E3 Experimental configuration identity.** CONFIG values, DGP/task inventory, method/parameter maps, series seed allocation, preregistration filename and SHA, result/checkpoint schema, batch/resume settings. Largely covered by frozen preregistration §2/§5/§6, static source identity, and checkpoint provenance hashes; the *implementation* (v1.3.0 pins, consumed seed) is not yet conformant.

**E4 Governance and registry state.** `hypotheses.jsonl`, AC-11 hypothesis record, independent review record, critic ID/verdict, HoldoutGuard state, STOP file, Research Status, Gate token/authorization. This is **mutable** — a genuine review appends a new version line. Correct mechanism: versioned registry data with a per-execution snapshot/hash + review artifact identity, **not** insertion into the immutable eight-file executable source manifest.

**E5 Release and execution identity.** Minimum immutable record linking frozen preregistration SHA, final executable source identity, environment identity, experimental configuration, governance/critic approval state, series seed, and checkpoint/resume provenance. No new system is designed here. Frozen documents mandate: §14 SHA fixation, §20 critic/Gate preconditions, D1/D7 manifest identity. Optional hardening: review-to-code/prereg/manifest hash binding, signed review artifacts. Do not promote optional hardening into §16/§20.

---

## 9. Serial/parallel parity evidence boundary (Audit F)

| Evidence class | Status |
|---|---|
| 1. Same source formulas and shared/duplicated functions | **VERIFIED** (static) |
| 2. Same static task inventory | **VERIFIED** (static) |
| 3. Same parameters and seed derivation | **VERIFIED** (static) |
| 4. Same checkpoint/result schema | **VERIFIED** (static) |
| 5. Coded equivalence assertion (`rtol=1e-12`, `atol=1e-15`) | **VERIFIED** (source presence) |
| 6. Actual observed benchmark result | **NOT VERIFIED** (none executed) |
| 7. Actual numerical equivalence on T1 | **NOT VERIFIED** |

**Verdicts:**
- STATIC IMPLEMENTATION PARITY: **VERIFIED**.
- EXECUTED NUMERICAL EQUIVALENCE: **NOT VERIFIED**.
- FROZEN STATISTICAL CORRECTNESS: **NOT ESTABLISHED BY SOURCE PARITY ALONE**.

Independent spot-check of both runners (serial `CONFIG` lines 115–147; parallel `CONFIG` lines 123–157) confirms identical `ci_methods` (9 identifiers), `hac_methods` (3), `n_rep=10000`, `n=300`, `alpha=0.05`, `n_bootstrap=2000`, `block_len=11`, `subsample_b=6`, `ci_levels=[0.90,0.95,0.99]`; `comp_seed` formula identical; both embed `confirm_A=2026112703` (consumed). Method identifiers match frozen §6 exact strings and ordering. No hidden parameter or default difference was identified by static inspection. No claim of empirical statistical proof is made.

---

## 10. Corrected owner decision docket OD-A through OD-F (Audit G)

No decision is made or recorded here. No new OD numbers are added.

| OD | Exact decision question | Binding evidence | Options | Consequences (technical / protocol / identity) | Blocked until decision | Necessary? | Resolved by existing decision? |
|---|---|---|---|---|---|---|---|
| **OD-A** | Authorize protocol-preserving remediation of T1 against frozen v1.4.0, with no change to frozen statistical/experimental rules and no confirmatory execution authorization implied? | T1 bound to v1.3.0; consumed seed; Gate/Registry unwired; stats match (A1–A4) | Authorize / defer / reject | Byte changes to manifest-listed files → new identity; frozen rules unchanged; no execution authorized | All technical remediation | **YES** | No — D8 is conditional authorization contingent on preconditions, not remediation scope |
| **OD-B** | Confirm T1 remains starting source, authorize a byte-identical version-controlled copy, or formally redesignate? | **D1 already designates external T1.** T1 raw bytes = manifest; no Git blob SHA | Confirm T1 / byte-identical copy (same content identity, new Git identity) / redesignate | Copy adds Git identity without changing content hash; redesignation changes authority | Remediation target selection | **YES (framing only)** | **Partly — D1 resolves canonical source; OD-B must not re-open D1** |
| **OD-C** | Which changes alter the eight-file manifest / dependency closure, and is a new identity designation required? | Any byte change to a manifest-listed file changes `28913cf6…` | Designate new identity / retain old (misstates bytes) | New identity required on byte change; exact-byte copies preserve content identity; adding Gate/Registry changes dependency closure; designation must follow final byte freeze | Manifest regen, Release Lock, critic target | **YES** | No — D6 decides seed values, not code identity (Stage 17 X8 conflates) |
| **OD-D** | Which Gate and Registry are authoritative — external unversioned (loaded by T1) or tracked version-controlled? Include data store and `gate_token`? | External Gate `4126F6A6…`, Registry `60D67909…`, no `AC-11-CI-COVERAGE`; tracked Gate `D906F28B…`, Registry `77625706…`; none designated | External / tracked / migrate into controlled tree | External = no Git SHA; tracked = auditable but needs path re-pointing and data migration; determines permitted-sources plumbing | Gate/Registry wiring, provenance closure | **YES** | No |
| **OD-E** | Owner appoints independent critic — appointment separate from verdict? | D9 prohibits self-approval; Gate requires registry-backed APPROVED + `critic_id`; PENDING | Appoint / defer | Owner may appoint but cannot guarantee APPROVED, issue it, ask OpenCode to synthesize it, or backdate/alter it. Review targets exact final source identity | Critic review, Gate ALLOW, confirmatory A/B | **YES** | No — D9 mandates critic; appointment itself undecided |
| **OD-F** | Is optional review/code/prereg/manifest hash binding adopted, and is any part mandated by a binding artifact? | Review schema `{"critic_id","verdict","comment","at"}`; §20 has no hash-binding requirement | Adopt hardening / defer / reject | Optional hardening only; must not be promoted into §16/§20 | Review schema extension (optional) | **NO (optional)** | No |

**Docket verdict:** OD-A through OD-F are **necessary and sufficiently separated**, with two corrections:
- OD-B must be framed as *confirm/implement D1* (or byte-identical copy), not as an undecided canonical-source question — D1 is binding.
- OD-F is **optional**, not a mandatory precondition; do not present it as blocking.
- Stage 17's "OD-C (already D6)" footnote is wrong: D6 fixes seed allocation; OD-C decides code identity.

**Exact owner decisions remaining before implementation:** OD-A (authorize), OD-B (confirm/copy under D1), OD-C (new identity designation after freeze), OD-D (Gate/Registry/data-store/gate_token authority), OD-E (critic appointment). OD-F is optional. No owner decision made here.

**Earliest authorized technical action after owner decisions:** on one owner-confirmed canonical tree, implement the approved protocol-preserving changes and Gate/Registry plumbing, then freeze bytes exactly once and regenerate the manifest — still requiring a separate authorization for any execution.

---

## 11. Updated blocker inventory (Audit H)

| ID | Blocker class | Exact evidence | Frozen/governance requirement | Owner decision | Blocks Gate | Blocks execution | Blocks original PASS | Evidence to close |
|---|---|---|---|---|---|---|---|---|
| BLK-01 | Source identity | T1 external, no Git blob; D1 designates T1 | §20 RC2 / D1 | OD-B | Indirectly | YES | YES | Confirm T1 or identical-bytes copy; record identity |
| BLK-02 | Frozen protocol discrepancy | v1.3.0 pins, `2026112703` in serial:126/parallel:153, v1.3.0 protocol/data_version | §2, §14, §20; §11/§12 | OD-C | YES | YES | YES | Re-pin versions/seed/protocol; prereghash to `F79AFAF6…` |
| BLK-03 | Runtime dependency failure | Runtime hash 6–7 modules; wrapper/Gate/Registry omitted; no RC2 comparison | §14 | OD-C/OD-D | YES | YES | YES | Complete closure with normalized hashing + fail-closed compare |
| BLK-04 | Gate configuration failure | `ExperimentGate()` no registry; permitted set empty | §20 #3, D9 | OD-D | YES | YES | YES | Authoritative Gate+Registry; `permitted_data_sources=["synthetic"]`; registered hypothesis; real critic APPROVED |
| BLK-05 | Registry state failure | `AC-11-CI-COVERAGE` absent; 0 APPROVED reviews | Gate check 1/3 | Owner+governance | YES | YES | YES | Authorized registration + genuine review |
| BLK-06 | Critic appointment/signoff | PENDING; D9 self-approval barred | §20 #4, D9 | OD-E | YES | YES | YES | Independent APPROVED review targeting final identity |
| BLK-07 | Missing §16 self-audit | No self-audit artifact | §16 #6 | none | YES | YES | YES | Self-audit artifact against final source |
| BLK-08 | Provenance closure | No environment identity; mutable registry not snapshotted | §14 | OD-F (optional for hardening) | Indirectly | Indirectly | YES | Layered identity record per §8 E1–E5 |
| BLK-09 | Release Lock stale | `v1.4.1-rc3`, `e86c052e…`, wrong prereg filename | release identity | OD-C | YES | YES | YES | Regenerate after final freeze/reviews |
| BLK-10 | Test applicability | Tests target `GITHUB_CLONE/code` and RC3 fields | verification artifact | none | NO | Indirectly | Indirectly | Re-point tests to canonical tree; update expectations |
| BLK-11 | Environment reproducibility | Python/NumPy/SciPy versions unrecorded | reproducibility | none | Indirectly | Indirectly | YES | Record exact environment identity |
| BLK-12 | Numerical equivalence evidence | No executed dev benchmark/parity result | §15 rtol/atol | separate execution auth | NO | Indirectly | YES | Authorized non-confirmatory regression run |
| BLK-13 | Uncertain §16 #7 | Per-series vs pooled ambiguous; results unexecuted | §16 #7 | critic/owner adjudication | NO | NO | YES | Confirmatory results + adjudication |
| BLK-14 | Governance STOP/PAUSED | PAUSED; STOP; NOT ALLOW | §20 #1–#3 | owner/governance | YES | YES | YES | Lift PAUSED; address STOP; Gate ALLOW |
| BLK-15 | §20 preflight incomplete | 3 DONE / 3 NOT DONE / 1 PENDING | §20 | multiple | YES | YES | YES | Six pre-Gate checks + Gate + seven-condition recheck |

All blockers are distinct; none collapsed into a generic Gate failure. No blocker is closed by this read-only stage.

### 11.1 §16 matrix (verify all nine)

| # | Condition | Status | Evidence |
|---|---|---|---|
| 1 | CI coverage computed for HAC + bootstrap + wild-bootstrap on size-valid DGPs | NOT SATISFIED | Confirmatory A/B not executed |
| 2 | All three CI levels within MC CI for each passing method×DGP | NOT SATISFIED | No confirmatory results |
| 3 | Both Confirmatory A (`555774268`) and B (`2026112704`) computed | NOT SATISFIED | Seeds reserved/unused |
| 4 | Methods/parameters fixed before confirmatory | SATISFIED | Prereg §2 fixed; version mismatch is BLK-02, not a criteria change |
| 5 | SHA-256 fixed before confirmatory | SATISFIED | `F79AFAF6…` recomputed and recorded |
| 6 | Independent self-audit confirms implementation correctness | NOT SATISFIED | No qualifying self-audit artifact found |
| 7 | HAC/bootstrap/wild-bootstrap each ≥1 passing method×DGP | SCIENTIFICALLY UNCERTAIN | Unexecuted results; interpretation ambiguous |
| 8 | Genuine failures documented as blockers | SATISFIED | Reading B, subsampling documented |
| 9 | Reading B for AC-N12/AC-P10 recorded and honored | SATISFIED | §4/§5, D3; `DGP_SIZE_VALID_CI` excludes them |

**§16: 4 SATISFIED (#4,#5,#8,#9); 4 NOT SATISFIED (#1,#2,#3,#6); 1 SCIENTIFICALLY UNCERTAIN (#7).** PASS requires all nine; not achievable now.

### 11.2 §20 matrix

Exactly seven rows — see §6 above. Correct count: **3 DONE / 3 NOT DONE / 1 PENDING**. Row #7 is not omitted. The phrase "Gate returned BLOCK" is **not** used: no Gate execution occurred.

---

## 12. Answers to the 24 required questions

| # | Question | Verdict | Basis |
|---|---|---|---|
| 1 | Is Stage 17's wrapper static-manifest statement correct? | **VERIFIED** (§2.3/§9.1) but **CONTRADICTED** at §20 #10 | Primary manifest line 8 lists wrapper `52d234be…`; §20 line 740 wrongly says omitted |
| 2 | Is the wrapper omitted only from runtime hashing? | **VERIFIED** | `source_content_hash_manifest()/full()` module lists 285–292, 348–355 contain no wrapper |
| 3 | Does D7 refer to T1-root or T3 repo-level manifest? | **VERIFIED: T1-root** | D7 lines 135–146; `…-rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json`, `28913cf6…` |
| 4 | Is D7 honored by actual primary artifacts? | **VERIFIED** | T1-root manifest `_manifest_hash=28913cf6…`, same 8 entries; §14 line 270 |
| 5 | Are the three manifest names/paths unambiguously distinguished? | **VERIFIED** | §5 B1 table: 28913cf6 (T1 code/root/T2), e86c052e (T3), RC3 lock |
| 6 | Is Stage 17's §20 count correct? | **CONTRADICTED** | Line 784 drops row #7 |
| 7 | What is the correct §20 count? | **VERIFIED: 3 DONE / 3 NOT DONE / 1 PENDING** | Seven rows #1–#7 |
| 8 | Can all seven §20 conditions be checked before Gate evaluation? | **CONTRADICTED (no)** | #3 is the Gate result; only six pre-Gate |
| 9 | What is the correct pre-Gate/Gate/post-Gate sequence? | **VERIFIED** | §6 C2: six pre-Gate → Gate evaluation → close #3 → seven-condition recheck |
| 10 | Does T1 Gate construction supply a Registry? | **CONTRADICTED (no)** | `gate = ExperimentGate()` serial:1145, parallel:1893; registry default None |
| 11 | Does T1 Gate construction permit `synthetic` data? | **CONTRADICTED (no)** | `permitted_data_sources = set()` by default; `synthetic` not in set |
| 12 | What static Gate checks predict failure? | **VERIFIED** | #1, #2, #3, #4, #5, #8 fail statically; verdict BLOCK predicted, not observed |
| 13 | Was any actual Gate verdict observed? | **NOT VERIFIED (none)** | No Gate call executed in Stage 17/18 |
| 14 | Is the complete runtime dependency closure represented? | **CONTRADICTED (no)** | Gate, Registry, hypotheses.jsonl, env packages omitted; wrapper absent from runtime hash |
| 15 | Should source/env/config/governance be separate provenance layers? | **VERIFIED (yes)** | §8 E1–E5; do not merge mutable registry into executable manifest |
| 16 | Is serial/parallel static parity established? | **VERIFIED** | Identical methods, params, seeds, formulas, schema; coded rtol/atol assertion |
| 17 | Is numerical equivalence established? | **NOT VERIFIED** | No test/benchmark executed in Stage 17/18 |
| 18 | Are methods/parameters shown to match frozen v1.4.0 at source level? | **VERIFIED** | §6/§9: 12 method IDs, params, comp_seed; static only |
| 19 | Does source-level matching prove statistical correctness? | **CONTRADICTED (no)** | Source parity ≠ empirical statistical proof |
| 20 | Are OD-A…OD-F necessary and sufficiently separated? | **PARTIALLY VERIFIED** | Necessary; OD-B partly resolved by D1; OD-F optional; X8 footnote conflates D6/OD-C |
| 21 | What exact owner decisions remain before implementation? | **OWNER DECISION REQUIRED** | OD-A, OD-B (confirm/copy under D1), OD-C, OD-D, OD-E; OD-F optional |
| 22 | What is the earliest authorized technical action after owner decisions? | **NOT APPLICABLE (future)** | Protocol-preserving changes on one canonical tree, then freeze + manifest; no execution authorized |
| 23 | Does original protocol-preserving feasibility remain plausible? | **PARTIALLY VERIFIED** | Plumbing correctable; statistics match; numerical equivalence + Gate/provenance unverified |
| 24 | What evidence is still required before remediation is "verified"? | **OWNER DECISION REQUIRED + NOT VERIFIED** | Owner decisions; final frozen identity/manifest; authorized regression run; self-audit; genuine critic APPROVED; six pre-Gate checks; real Gate ALLOW |

---

## 13. Evidence index

| ID | Artifact | Exact path | SHA-256 / blob / digest | Location reference |
|---|---|---|---|---|
| E1 | Frozen prereg v1.4.0-AC11 | `…\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md` (origin/main) | SHA `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`; blob `aa61b566…` | §0 line 9; §2 element 14 line 68; §14 266–272; §16 299–309; §20 362–374 |
| E2 | Owner Decisions Log | `…\B_protocols_governance\AC11_OWNER_DECISIONS_LOG.md` (origin/main) | blob `337bae45…` | D1 19–36; D6 110–129; **D7 133–147**; D8 151–164; D9 168–182; summary 186–201 |
| E3 | T1 code manifest | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\SHA256_MANIFEST.json` | raw file `A8BD608E…`; `_manifest_hash 28913cf6…`; blob-equivalent `0aefbcf6…` | lines 1–11; wrapper line 8 |
| E4 | T1 root manifest | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json` | raw file `9E84EBD5…`; `_manifest_hash 28913cf6…` | lines 1–11 |
| E5 | T2 mirror manifest | `GITHUB_CLONE\…\rc2_canonical_code\SHA256_MANIFEST.json` | blob `0aefbcf6fc41d51870408435f7aff50a0d642714` | lines 1–11 |
| E6 | T3 repo-level manifest | `GITHUB_CLONE\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | blob `f886d19f390a9e58b06a2e389692a35723983c9d`; `_manifest_hash e86c052e…` | lines 1–12 |
| E7 | Release Lock | `GITHUB_CLONE\…\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` | blob `ef1124c9cec633c4ddd519647889d51b24957fd0` | lines 2–27 |
| E8 | T1 serial runner | `…\rc2-fixed\code\run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | CONFIG 115–147; seed 126; hash calls 903–904; Gate 1145–1164 |
| E9 | T1 parallel runner | `…\rc2-fixed\code\run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | CONFIG 123–157; hash fns 243–378; callers 1048–1580; Gate 1893–1912 |
| E10 | T1 common module | `…\rc2-fixed\code\ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | `source_content_hash_files` 617–631; callers 225/234 |
| E11 | T1 wrapper | `…\rc2-fixed\code\run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` | lines 1–6; external paths 3–4 |
| E12 | External Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | `HoldoutGuard` 381–511; `__init__` 558–566; checks 624–813 |
| E13 | External Registry data | `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` | not hashed (external) | 56 lines; no `AC-11-CI-COVERAGE`; 0 APPROVED |
| E14 | Stage 17 report (published) | `…\B_protocols_governance\AC11_STAGE17_…md` (origin/main) | blob `6f8ee27f36db337f95c1d620001195ed8be132db`; SHA `37E6633406…` | §2.3 56–70; §8 304–397; §9 401–460; §12 561–623; §13 625–701; §16 754–787 |
| E15 | Stage 16 report (published) | `…\AC11_STAGE16_…md` (origin/main) | blob `4524f87a7a7c75254377f0b982488aebfc32b0be` | manifest table 244–272; D7 line 127; three-manifest distinction 61, 252–255 |
| E16 | Stop file | `D:\ft_userdata\user_data\autonomous_stop.txt` | 6 bytes, `STOP` | governance STOP |
| E17 | Git state | `D:\ft_userdata\GITHUB_CLONE` | `origin/main = 87d2f1a0f43f21fa5052fc5c15649fc27ed72783` | `git fetch`, `git log`, `git ls-tree` |

---

## 14. Independent verification (Rule C / Rule F)

Per the mandatory multi-agent policy, one **independent-critic** subagent was selected (not a confirming reviewer) to attempt to refute the five load-bearing conclusions before finalization.

- **Agent:** `independent-critic`; **Session ID:** `ses_dc2d3c83effexeinLjXIaOP77l`.
- **Mandate:** refute C1 (wrapper manifest/runtime distinction), C2 (D7 manifest identity), C3 (§20 count), C4 (Gate defaults/no executed verdict), C5 (parity evidence boundary); strict read-only, specific primary paths supplied.
- **Outcome:** **CONFIRMED 5/5** — no refutation found. The critic independently checked the manifest digest, D7 wording, §20 arithmetic (2+3+1=6≠7), the Gate constructor and checks, and method/parameter identifiers against the published preregistration blob.
- **Adversarial caveats adopted into this report:** Stage 17's "eight modules + wrapper" phrasing double-counts the wrapper (**X9**); D1/D7's "byte-consistent" wording is imprecise because the two T1 manifests are value-identical but not byte-identical (**X10**); the `e86c052e…` file is a snapshot, not a live T3 working-tree hash (recorded in §5 B1). The critic did not independently re-hash the external Gate; Stage 18 did recompute both Gate and Registry SHA-256 (§7 D1).
- **No duplicate work:** the critic ran in parallel while the coordinator drafted the report; no other specialist was engaged because all eight audit streams read the same primary artifacts and were performed by the coordinator.

## 15. Explicit read-only compliance statement

Stage 18 was conducted strictly read-only with respect to the audited system. Confirmed:

1. No Confirmatory A or B executed; seeds `555774268` and `2026112704` NOT consumed, generated, or spent.
2. Protected Holdout not opened; Phase G not accessed.
3. `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes, re-verified this stage).
4. No source code edited/created/modified in T1, T2, T3, `rc2_canonical_code/`, or any code directory.
5. No Release Lock created, activated, or modified.
6. No Research Status or `can_run_confirmatory` change.
7. No `critic_signoff`/`critic_id` change in any runner; no critic appointed; no critic review created.
8. No manifest generated, regenerated, or modified. Hash recomputation was in-memory/read-only.
9. No statistical method, acceptance criterion, DGP inventory, seed, or threshold changed.
10. No owner decision OD-A…OD-F made or recorded; no existing decision amended; no addendum to D7.
11. No development/calibration simulation, test, or benchmark executed.
12. No new code identity created.
13. Stage 8–17 reports NOT edited; frozen preregistration v1.4.0-AC11 NOT edited.
14. No Gate call made; Registry data read for inspection only.
15. Permitted operations only: static source inspection, read-only filesystem inspection, Git history/blob inspection, exact file hashing, in-memory manifest recomputation, and preparation of this separate Stage 18 report. Operational task-state metadata and temporary extracted read-only copies of published blobs were created outside the audited package; they are not source, governance, or publication artifacts.
16. This Stage 18 report is the only new artifact published to `main`.

**After this report is complete and its publication independently verified, STOP. Do not start Stage 19. Do not implement remediation. Do not change source code, Gate, Registry, manifests, tests, Release Lock, preregistration, governance, or seeds. Do not run simulations or tests. Do not make owner decisions.**

*End of Stage 18 report. Original AC-11 PASS under frozen v1.4.0-AC11 remains the objective. No PASS manufactured; no acceptance criteria altered; no owner decision pre-empted.*
