# HYBRID 3.0 — AC-11 AUTONOMOUS RECOVERY CAMPAIGN — STAGE 25: STAGE 24 ERRATA, CODE-TRACK RECONCILIATION & INDEPENDENT AUDIT SOURCE EXPORT

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Campaign:** Autonomous AC-11 Recovery Campaign, Stage 25  
**Repository:** `Mark1l888/GITHUB`, branch `main`  
**Stage 24 commit (origin/main head):** `08a306779691e21e79b135f94b051b2302d95d07`  
**Stage 23 commit (parent of Stage 24):** `e1d8c7b2dcc0dd9d6019153d1af447615b751deb`  
**Date:** 2026-12-04  
**Status:** Evidence report — OD-C decision basis established; no owner decision made; no governance state modified  
**Classification:** Errata + reconciliation + source-export preparation. No protected operation performed.

---

## 0. Executive conclusion

Stage 25 resolves the factual and authority ambiguities discovered in Stage 24, establishes an accurate code-track decision basis, and prepares the actual local source files required for a complete independent critic package.

**Headline results:**

| Question | Answer |
|----------|--------|
| Stage 24 commit verified? | YES — `08a30677` = current `origin/main` head; parent = Stage 23 `e1d8c7b` |
| Stage 24 report published? | YES — one new file on `origin/main` at commit `08a30677` |
| Gate terminology corrected? | YES — no actual Gate verdict; static prediction only |
| D1 vs D1' resolved by scope/authority? | YES — D1 operative for Track A; D1' applies to separate Track B cycle |
| Code tracks A/B/C compared? | YES — three distinct tracks, not conflated |
| P-9 manifest finding correctly scoped? | YES — T1/RC2 manifest NOT stale; Stage 23 candidate stale for 3 entries |
| Previous RC2 critic NOT APPROVED reconciled? | YES — Independent Final Methodological Review (NOT APPROVED) mapped to defects |
| §15 reviewer wording interpreted? | YES — names ChatGPT/OpenAI; OpenAI included in dual-reviewer plan |
| Local source export created? | YES — `AC11_CRITIC_SOURCE_EXPORT_STAGE25.zip` |
| OD-C chosen for the owner? | NO — decision options presented, owner decides |
| Gate invoked? | NO |
| Confirmatory executed? | NO |

**No PASS is claimed.** No frozen methodology was altered. No protected operation (confirmatory execution, seed consumption, Gate evaluation, checkpoint resume, holdout access) was performed. No Gate or Registry was modified. D1 was not superseded. The default campaign scope remains **Track A: original frozen v1.4.0-AC11 (RC2)** unless the owner explicitly decides otherwise.

---

## 1. Verified Stage 24 commit and publication

| Item | Verified value | Source |
|------|---------------|--------|
| Stage 24 commit SHA | `08a306779691e21e79b135f94b051b2302d95d07` | `git rev-parse origin/main` |
| Stage 24 commit type | commit | `git cat-file -t` |
| Stage 24 commit message | "Add AC-11 Stage 24 autonomous recovery campaign owner decision readiness report" | `git log` |
| Stage 24 parent commit | `e1d8c7b2dcc0dd9d6019153d1af447615b751deb` (Stage 23) | `git log origin/main` |
| Stage 23 == origin/main at Stage 24 time | YES (then) | Stage 24 report Section 1.1 |
| Current `origin/main` | `08a30677` (Stage 24) | `git rev-parse origin/main` |
| Local `main` branch | `1b9f2449fb1cdf7aba678710d24192bcca23e285` (STALE, behind origin/main) | `git rev-parse main` |
| Stage 24 report path | `AC11_AUTONOMOUS_RECOVERY_CAMPAIGN_STAGE24_OWNER_DECISION_READINESS.md` | Stage 24 report Section 21 |
| Stage 24 report SHA-256 | `6EF02472D12AE71C1478BAEBA7828A857C0461F6212171D965264E61552B1468` | Stage 24 report Section 16 |
| Stage 24 report byte count | 27321 | Stage 24 report Section 1.2 |

The Stage 24 report was already published as one new file on `origin/main` (commit `08a30677`). Stage 25 does **not** modify or replace it (per Section 10 of the mandate: "Do not modify or replace the Stage 24 report"). Stage 25 publishes only its own new report file (Section 11).

---

## 2. Corrected Gate status terminology (erratum)

### 2.1 The Stage 24 inconsistency

Stage 24 contains two statements that cannot be used interchangeably:

1. **Section 6 (§20 matrix, line 259):** Precondition #3 (`can_run_confirmatory = ALLOW`) current status recorded as `**NOT DONE** (Gate returns BLOCK)` — phrased as if an actual Gate result exists.
2. **Section 9 (line 429):** "`**No real Gate evaluation is performed.** Static prediction of BLOCK/ALLOW is not an actual verdict.`"
3. **Section 9.2 (line 406):** "`Current callers pass ... → Gate returns BLOCK.`" — a static read-only inference, not an invocation.
4. **Section 2 (line 122):** "`Test isolation confirmed: no real main() call, no Gate invocation...`"

These are contradictory if read literally: either a Gate evaluation returned BLOCK, or no Gate evaluation occurred. Stage 25 resolves this.

### 2.2 Corrected classification

Based on the actual Stage 24 source evidence and all Gate call sites inspected (read-only only):

- **No actual Gate invocation occurred.** The runner's `main()` was never executed; `ExperimentGate.can_run_confirmatory()` was inspected statically, not called with an authorized governance context.
- **There is NO ACTUAL GATE VERDICT.**
- The static inspection establishes at most `STATICALLY_PREDICTED_BLOCK` (equivalently `EXPECTED_TO_BLOCK`): empty hypothesis registry (`AC-11-CI-COVERAGE` not registered), `critic_signoff=None`, `critic_id=None`, no registered hypothesis, no owner signature verification, `OWNER_AUTHENTICITY = NOT ESTABLISHED`. Under `ExperimentGate.can_run_confirmatory()`, an actual authorized invocation would be expected to return BLOCK — but this is a prediction, not a verdict.
- Only a **separately authorized actual invocation** may establish `GATE_VERDICT_BLOCK` or `GATE_VERDICT_ALLOW`.

### 2.3 Required terminology replacements (Stage 24 erratum)

Every Stage 24 occurrence where a static prediction could be mistaken for an actual Gate verdict must be read as corrected below:

| Stage 24 wording (as published) | Corrected classification |
|---------------------------------|--------------------------|
| "`can_run_confirmatory = ALLOW` ... **NOT DONE** (Gate returns BLOCK)" | Precondition #3 open; static prediction `EXPECTED_TO_BLOCK`; no actual Gate verdict |
| "`ExperimentGate.can_run_confirmatory()` ... Currently `critic_signoff=None`, empty registry → BLOCK" | Static read-only inference; `STATICALLY_PREDICTED_BLOCK`; not a Gate verdict |
| "`Current callers pass ... → Gate returns BLOCK`" | Static prediction `EXPECTED_TO_BLOCK`; no invocation performed |
| "`can_run_confirmatory` | NOT ALLOW (in-memory Gate computation)" | Static in-memory computation; `STATICALLY_PREDICTED_BLOCK`; not a verdict |
| "Gate returns BLOCK" (any occurrence) | Replace with: static prediction of BLOCK / `EXPECTED_TO_BLOCK`; actual verdict pending authorized invocation |

**§20 precondition #3 remains OPEN** until an actual, separately authorized Gate evaluation has taken place. Stage 25 did **not** invoke the Gate (mandatory stop, Section 12). The corrected terminology must be carried into the Stage 25 report and any downstream owner decision docket.

---

## 3. D1 versus D1' scope and authority analysis

### 3.1 Authoritative files inspected

| File | Role |
|------|------|
| `01_PREREGISTRATION/AC11_PREREGISTRATION_V1_4_0_AC11.md` (GITHUB) | Frozen v1.4.0-AC11 preregistration; §14, §15, §16, §20 |
| `04_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md` (GITHUB) | Append-only Owner Decisions Log (D1–D9), 2026-11-29 |
| `04_GOVERNANCE/AC11_OWNER_DECISION_MEMO.md` (GITHUB) | D1'–D9' v1.4.1-RC1 critic remediation decisions, 2026-11-29 |
| `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` (GITHUB) | Consolidated dossier confirming D1–D9 status and RC2 canonical |
| Owner Trust Root documents (`AC11_OWNER_TRUST_ROOT_FINAL_DECISION_PACKAGE.md`, `..._COMPLETE_CRITIC_DOSSIER_20261202`, et al.) | Authenticity requirements; `OWNER_AUTHENTICITY = NOT ESTABLISHED` |

### 3.2 D1 — original v1.4.0-AC11 path (Owner Decisions Log, Entry D1)

- **Formulation:** Designate one canonical AC-11 code version whose SHA-256 is recorded in the execution manifest and used for all confirmatory calculations and checkpoint/resume provenance; archive other versions read-only (never delete).
- **Option taken:** A — Designate `AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` (release candidate RC2) as the **sole canonical code base**.
- **Rationale:** RC2 is a versioned respin of RC1; all RC2 code files are byte-identical to RC1. RC2 fixes residual DEFECT-015 (top-level manifest). RC1 preserved read-only, never used as executable source.
- **Consequences:** RC2 source manifest hash `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` recorded in execution manifest. RC2 ZIP SHA-256 `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c` verified. All 8 executable modules match `code\SHA256_MANIFEST.json`.
- **Status (dossier):** DONE — RC2 designated.

### 3.3 D1' — v1.4.1-RC1 path (Owner Decision Memo)

- **Decision D1':** Designate `AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\code\` as the canonical code base **for the next independent review**.
- **Rationale:** RC2 is frozen as a historical artifact. RC1 contains all critic remediation fixes (DEFECT-016 through DEFECT-022). RC2 preserved read-only and NOT used as a source of executable code.
- **Decision D2':** v1.4.1-RC1-DRAFT is the proposed preregistration for the next review cycle. It is **NOT FROZEN**. v1.4.0-AC11 remains FROZEN as a historical artifact.
- **Consequence (D2'):** When independently approved, this DRAFT will be FROZEN and SHA-256 recorded. Until then, confirmatory execution remains NOT ELIGIBLE.
- **Decision D9':** Independent critic signoff = APPROVED required on v1.4.1-RC1-DRAFT + RC1 code. The previous NOT APPROVED verdict (RC2) must be overturned by a new independent review.

### 3.4 Determinations

| Question | Determination |
|----------|---------------|
| 1. Does D1 remain operative for the original frozen v1.4.0-AC11 acceptance? | **YES.** D1 (RC2 canonical) is recorded in the append-only Owner Decisions Log and v1.4.0-AC11 §17 ("Code version ... RC2 ... D1 — OWNER DECISION"). The consolidated dossier confirms D1 DONE. The dossier explicitly states: "Uже принятые решения D1–D9 ... не выводятся на повторное решение владельцу — их область действия не изменяется" (decisions D1–D9 are not re-submitted to the owner; their scope is unchanged). |
| 2. Does D1' apply only to the separate v1.4.1-RC1 review cycle? | **YES.** D1'–D9' are scoped to the v1.4.1-RC1 critic-remediation cycle (DRAFT preregistration, RC1 code, new independent re-review). They do not alter D1 for the original v1.4.0-AC11 target. |
| 3. Is there an explicit authenticated owner decision that supersedes D1 for the original v1.4.0 target? | **NO.** No such decision was found. D1' designates RC1 for a *different* cycle; it does not supersede D1 for the original v1.4.0-AC11 acceptance. Stage 25 does **not** authenticate any owner decision (per mandate) and does **not** silently supersede D1. |
| 4. Do Owner Trust Root authenticity requirements affect the evidentiary status of D1'? | **YES, as a caveat.** The Trust Root establishes `OWNER_AUTHENTICITY = NOT ESTABLISHED` (no owner key, no anchor file, no signature verification). D1' is recorded in the Owner Decision Memo, but its authenticity is not cryptographically established. This affects evidentiary weight but does not, by itself, supersede D1. Authentication of owner decisions is outside Stage 25's scope (mandate: do not authenticate). |
| 5. Is the Stage 24 wording "D1 conflict" accurate or does it require correction? | **PARTIALLY accurate, requires correction.** D1 (RC2) and D1' (RC1) are mutually exclusive *code-identity* designations, but they belong to **separate versioned review tracks** (original frozen v1.4.0-AC11 vs. v1.4.1-RC1 remediation), not two contradictory decisions about the same release. The accurate statement is: "D1 and D1' designate different canonical code bases for different review tracks; D1 remains operative for Track A, D1' applies to Track B. OD-C must decide whether to retain D1 (Track A) for the original frozen acceptance." Stage 25 does not resolve OD-C; it presents the options. |

---

## 4. Track A / Track B / Track C comparison

The report does **not** conflate the three tracks. Default campaign scope remains **Track A**.

| Dimension | Track A — Original frozen AC-11 | Track B — v1.4.1-RC1 remediation cycle | Track C — Stage 23 working-copy candidate |
|-----------|--------------------------------|------------------------------------------|-------------------------------------------|
| Preregistration | v1.4.0-AC11, FROZEN, SHA `F79AFAF6…EA2E` | v1.4.1-RC1-DRAFT, NOT FROZEN | v1.4.0-AC11 (frozen) compatible, but not re-frozen |
| Code identity | T1/RC2 (`...rc2-fixed\code\`), D1 designated | RC1 (`...v1.4.1-rc1\code\`), D1' designated for next review | Stage 23 working copy (`AC11_STAGE23_WORK\code\`), not designated canonical |
| Code manifest hash | `28913cf6…` (frozen, self-consistent) | `517dc9f6…` (recorded in RC1 `AC11_SOURCE_MANIFEST_SHA256.json`) | `28913cf6…` static file, but stale for 3 entries vs actual Stage 23 files |
| Preregistration compatibility | YES (native) | No (separate DRAFT, incompatible with frozen v1.4.0-AC11 per D2' rationale) | YES (uses frozen v1.4.0-AC11), but P-4 not in T1 |
| Statistical design | 12 methods, Reading B, D1–D9 | 12 methods, remediated defects | 12 methods, P-4 enforcement added |
| Seed allocation | confirm_A=555774268 (fresh), confirm_B=2026112704 (reserved), 2026112703 consumed | Same seeds (D6'), CONFIG updated in RC1 | Same seeds documented; P-4 enforces preregistration hash before seed init |
| Critic history | Previous RC2 independent critic: NOT APPROVED | Requires new independent re-review (D9') | No critic review yet |
| Gate/Registry requirements | §20 preconditions 1–7; Gate candidate `experiment_gate.py` | Same + RC1-specific remediation | Same; P-4 enforcement present in runner |
| Execution eligibility | NOT ELIGIBLE (§20 preconditions 1,2,3,4 open) | NOT ELIGIBLE (DRAFT not frozen; critic PENDING) | NOT ELIGIBLE (not canonical; not designated) |
| Owner decisions required | OD-C (retain D1 or adopt new identity), OD-D, OD-E, OD-STOP, OD-GATE, OD-CONF | D1'–D9' already recorded; new critic approval needed | OD-C required to adopt Stage 23 identity (would change code identity) |
| Manifest staleness (P-9) | N/A — T1/RC2 manifest self-consistent, NOT stale | N/A — separate manifest | Stage 23 static manifest stale for 3 entries (2 runners + wrapper) |
| P-4 enforcement | NOT in frozen T1/RC2 code | YES (RC1 remediation) | YES (Stage 23) |

**Key distinction:** Track A is the only track bound to the original frozen v1.4.0-AC11 acceptance pathway (D1, RC2, frozen preregistration). Track B is a separate remediation cycle with a non-frozen draft. Track C is a working-copy candidate with P-4 implemented but a stale manifest and no canonical designation; adopting it would create a new code identity and is not automatically compatible with the original frozen RC2 identity.

---

## 5. Original frozen RC2 identity requirements (Track A)

The frozen v1.4.0-AC11 preregistration binds the original pathway to RC2:

- **§0 / header:** Canonical code RC2 (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`); ZIP SHA-256 `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c`; code manifest hash `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`.
- **§14 (SHA-256 fixation):** Preregistration SHA-256 recorded before any confirmatory calculation. Code SHA-256 manifest (`code\SHA256_MANIFEST.json`) **matches the actual RC2 source files** (verified by `test_manifest_gate.py`). Top-level `AC11_SOURCE_MANIFEST_SHA256.json` consistent with `code\SHA256_MANIFEST.json` (RC2 fixed residual DEFECT-015). All 8 executable modules covered, including `ac11_runner_common.py` and both runners.
- **§15 (Independent reproduction rules):** Full source SHA-256 manifest recorded; per-DGP checkpointing; independent recomputation of aggregates from per-DGP files. Confirmatory B is the confirmation run of Confirmatory A (neither substitutes). **Clean-room independent reproduction by a separate reviewer/auditor (different model provider — ChatGPT/OpenAI); external pre-results timestamp on the preregistration; independent re-verification.** Serial vs parallel equivalence verified (exact float match, rtol=1e-12, atol=1e-15).
- **§16 (Conditions: PASS/FAIL/BLOCKED/COMPLETED):** 9 conjunctive conditions for COMPLETED (AC-11).
- **§20 (Governance and critic preconditions):** 7 preconditions, all must hold before confirmatory. Precondition 6: "Canonical code RC2 designated — DONE." Precondition 3: "`can_run_confirmatory = ALLOW` — NOT DONE" (actual Gate result required).

**Raw-byte verification of T1/RC2 identity (Stage 25):** The `code\SHA256_MANIFEST.json` (`A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D`, 835 bytes) records `_manifest_hash = 28913cf6…` and hashes for the 8 executable modules. Direct raw-byte SHA-256 of every T1/RC2 code file matches the manifest exactly. **Therefore the original T1/RC2 frozen manifest is self-consistent and is NOT stale.** Stage 25 does **not** state that T1's original frozen RC2 manifest is stale (the raw-byte evidence contradicts that).

---

## 6. Stage 23 P-9 scope and manifest evidence

### 6.1 Raw-byte hash verification (all three code trees)

The table below lists raw-byte SHA-256 for every code file in each tree (computed with `Get-FileHash -Algorithm SHA256`, no normalization). `make_manifest.py` is a legacy standalone helper, excluded from the runtime import closure; `SHA256_MANIFEST.json` is the static manifest itself.

| File | T1/RC2 hash | Stage 21 hash | Stage 23 hash | Manifest (static) records | Match vs manifest? |
|------|-------------|---------------|---------------|---------------------------|--------------------|
| `ac11_runner_common.py` | DF4CA44C… | DF4CA44C… | DF4CA44C… | df4ca44c… | YES all |
| `dev_tasks.py` | 0088CE79… | 0088CE79… | 0088CE79… | 0088ce79… | YES all |
| `dgp_ac.py` | DD2AA58C… | DD2AA58C… | DD2AA58C… | dd2aa58c… | YES all |
| `run_ac11_confirmatory.py` | F9601335… | ECE7F8DE… | D98C0BDE… | f9601335… | T1 YES; S21 NO; S23 NO |
| `run_ac11_confirmatory_parallel.py` | 88E1D4F4… | 328075E2… | 251394FD… | 88e1d4f4… | T1 YES; S21 NO; S23 NO |
| `run_main_wrapper.py` | 52D234BE… | C0D9A600… | C0D9A600… | 52d234be… | T1 YES; S21 NO; S23 NO |
| `stats_ac.py` | F0491342… | F0491342… | F0491342… | f0491342… | YES all |
| `stats_ac_ci.py` | C2840C37… | C2840C37… | C2840C37… | c2840c37… | YES all |
| `SHA256_MANIFEST.json` | A8BD608E… | A8BD608E… | A8BD608E… | (self) | identical file across trees |

### 6.2 P-9 scoping determinations

| Distinction | Determination |
|-------------|---------------|
| 1. Original T1/RC2 static manifest | **Self-consistent, NOT stale.** Matches all 8 T1 executable modules. |
| 2. Stage 21 working-copy manifest | Same static content (`A8BD608E…`), but stale for 3 entries relative to Stage 21 actual files (serial runner, parallel runner, wrapper all differ from T1). |
| 3. Stage 23 candidate manifest | Same static content (`A8BD608E…`), stale for **3 entries** relative to Stage 23 actual files: `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`. |
| 4. Top-level source manifest | `AC11_SOURCE_MANIFEST_SHA256.json` (top-level) consistent with `code\SHA256_MANIFEST.json` in RC2 (DEFECT-015 fix). |
| 5. Runtime dynamic source hashing | `source_content_hash_manifest()` dynamically reads actual imported module files at runtime; checkpoint/resume provenance is self-consistent (hashes what is actually executed). The gap is only in the *static recorded manifest*. |

### 6.3 Correction to Stage 24 P-9 finding

Stage 24 Section 3.2 reported the static manifest as stale for **2 modified runner files** and asserted "All other 7 files match." Raw-byte evidence shows:

- The 2 runner files are indeed stale (manifest records T1 hashes `F9601335…` / `88E1D4F4…`; Stage 23 actuals `D98C0BDE…` / `251394FD…`).
- **Additionally, `run_main_wrapper.py` is stale:** manifest records T1 hash `52D234BE…` (307 bytes); Stage 23 actual is `C0D9A600…` (349 bytes). Stage 24's Section 7 E1 table acknowledged the Stage 23 wrapper hash (`C0D9A600…`) but Section 3.2 omitted it from the stale count.

**Corrected P-9 finding:** The Stage 23 static manifest is stale for **3 entries** (2 runners + `run_main_wrapper.py`), not 2. This is a **Stage 23 candidate issue**, not a defect in the original T1/RC2 identity. The T1/RC2 frozen manifest remains self-consistent.

### 6.4 Manifest-regeneration analysis (on paper only; not implemented)

Regenerating `SHA256_MANIFEST.json` for Stage 23 would produce a different `_manifest_hash` and thus a **new code identity**. It cannot be done while preserving the original frozen RC2 release bundle identity. Options evaluated on paper:

| Option | Preserves original frozen T1/RC2 identity? | Notes |
|--------|-------------------------------------------|-------|
| Separately hashed preflight launcher | Yes (external to T1) | Adds a verification layer; T1 bytes untouched |
| Immutable external verification layer | Yes (external to T1) | Verifies T1 bytes against recorded manifest; no T1 modification |
| Execution wrapper with controlled entry points | Yes (wrapper external; T1 untouched) | Controls entry without changing T1 |
| New code identity + separately approved preregistration | **No** — changes identity | Requires new preregistration/freeze; Track B/C, not Track A |

**No architecture was implemented.** No manifest was regenerated. T1, Stage 23, and frozen documents were not modified.

---

## 7. Previous independent critic NOT APPROVED verdict — evidence and defect mapping

### 7.1 Source documents

The Stage 24 report did not adequately distinguish the prior RC2 negative critic result from the absence of a later APPROVED signoff. Stage 25 inspected the complete source documents supporting the Owner Decision Memo statement:

- **Independent Final Methodological Review** (`AC11_INDEPENDENT_FINAL_METHODOLOGICAL_REVIEW.md`, `AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\00_START_HERE\`), dated 01.12.2026, reviewer model provider Anthropic/Claude. SHA-256 `F32668CC2FED5B2F71FD6E082CA18BB9A2D199B6C365078C63928FF64B7BEF9B` (per Source Authority Matrix, primary). **Overall verdict: NOT APPROVED** ("требуется ревизия; блокеры не устранены" — revision required; blockers not resolved).
- **AC-11 Defect Ledger** (`04_GOVERNANCE/AC11_DEFECT_LEDGER.md`, GITHUB) — defects fixed in v1.4.1-RC1 (DEFECT-016 through DEFECT-022) and open defects (DEFECT-023, H-04).
- **AC-11 Critical Remediation Report** (`04_GOVERNANCE/AC11_CRITICAL_REMEDIATION_REPORT.md`) — per-defect detail.
- **Owner Decision Memo** (`04_GOVERNANCE/AC11_OWNER_DECISION_MEMO.md`) — D1'–D9'; RC2 frozen historical artifact; previous RC2 critic NOT APPROVED; new approval required.
- **RC1 preregistration draft** (`research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\docs\AC11_PREREGISTRATION_V1_4_1_RC1_DRAFT.md`) — confirms the independent critic review of RC2/v1.4.0-AC11 found critical technical defects; lists remediation 1–7.

### 7.2 Defect mapping (DEFECT-016 through DEFECT-023 and related)

| ID | Severity | Exact original finding | Exact source affected | Addressed by Stage 21? | Addressed by Stage 23? | Remains unresolved? | Relevant to v1.4.0 acceptance? | Belongs to v1.4.1-RC1 redesign? | Requires independent re-review? |
|----|----------|------------------------|----------------------|------------------------|------------------------|---------------------|--------------------------------|-----------------------------------|---------------------------------|
| DEFECT-016 | CRITICAL | Seed routing: CONFIG seeds still had confirm_A=2026112703 (CONSUMED) instead of fresh 555774268 | CONFIG seeds / `resolve_confirmatory_base_seed` | NO | NO (P-4 does not touch seeds) | YES (fixed in RC1 only) | YES — seed governance is §20 precondition-adjacent | YES | YES |
| DEFECT-017 | CRITICAL | comp_seed missing beta1_true: positive-control variants shared bootstrap streams | `comp_seed()` | NO | NO | YES (fixed in RC1 only) | YES — per-computation RNG seed (§2 elem 20) | YES | YES |
| DEFECT-018 | CRITICAL | Preregistration identity: `source_content_hash_preregistration()` pointed to v1.3.0-AC11 | preregistration identity function | NO | PARTIAL (Stage 23 P-4 points to v1.4.0-AC11) | NO for P-4 scope | YES — §14/§20 precondition 5 | YES | YES |
| DEFECT-019 | CRITICAL | Experiment Gate: no registry, empty permitted_data_sources, critic_signoff=None, critic_id=None | `ExperimentGate()` | NO | NO | YES (fixed in RC1 only) | YES — §20 precondition 3 | YES | YES |
| DEFECT-020 | CRITICAL | HAC invalid-CI: `hac_ci_from_stats()` allowed se=+Inf → [-Inf,+Inf] covering interval | `hac_ci_from_stats()` / `_coverage_from_ci()` | NO | NO | YES (fixed in RC1 only) | YES — HAC validity, coverage acceptance | YES | YES |
| DEFECT-021 | CRITICAL | Provenance: source hash not compared against pinned release manifest | provenance verification | NO | NO | YES (fixed in RC1 only) | YES — provenance closure, manifest consistency | YES | YES |
| DEFECT-022 | MEDIUM | Multiple-testing metadata: Gate passed multiplicity_method="holm" not auto-applied to CI-coverage family | CONFIG multiplicity_method | NO | NO | YES (fixed in RC1 only, set to "none") | YES — Gate integration | YES | YES |
| DEFECT-023 | MEDIUM | Multiple testing: false acceptance not controlled by fixed MC band; δ not selected | `AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | NO | NO | YES (OPEN) | YES — S-01 false acceptance, claim-bearing family | YES (E.6a–E.6d) | YES |

**P-4 completion does NOT resolve DEFECT-016 through DEFECT-023.** P-4 (frozen preregistration hash enforcement) is complete and independently verified, but it addresses only the preregistration-identity/hash aspect (related to DEFECT-018's detection). It does not address seed routing, comp_seed, HAC validity, provenance-vs-pinned-manifest, Gate integration, multiple-testing metadata, or DEFECT-023 false acceptance. Those remain part of the v1.4.1-RC1 remediation cycle and require independent re-review.

### 7.3 Specific references inspected (all confirmed present)

- DEFECT-016 through DEFECT-023 — in Defect Ledger and Critical Remediation Report.
- S-01 / false acceptance — DEFECT-023; fixed MC band is failure-to-reject, not false-acceptance control; δ not selected (Open Decision).
- Method applicability — positive DGP applicability not specified (43–61 cells/series METHOD APPLICABILITY NOT SPECIFIED); Owner Decision Request D1–D13 pending.
- HAC validity — DEFECT-020; hac_fixed_lag coverage FAIL on most DGPs in original validation.
- Seed routing — DEFECT-016; confirm_A=2026112703 consumed.
- `comp_seed` — DEFECT-017; missing beta1_true.
- Family definition — claim-bearing family F; candidate 633 cells not automatically frozen (E.6c).
- δ and equivalence testing — DEFECT-023/S-01; δ not selected; equivalence testing not implemented.
- Provenance closure — DEFECT-021; source hash vs pinned manifest.
- Manifest consistency — DEFECT-015 (fixed in RC2); P-9 Stage 23 stale-manifest gap is separate.
- Gate integration — DEFECT-019/022; Gate candidates not reconciled (P-7).

The prior NOT APPROVED verdict is preserved as historical evidence. It is **not** overwritten or misrepresented as APPROVED/PENDING without distinguishing the review cycle (RC2 review = NOT APPROVED; no later APPROVED signoff exists).

---

## 8. §15 independent-reviewer wording interpretation

### 8.1 Exact frozen wording

Preregistration v1.4.0-AC11 §15:

> "Clean-room independent reproduction by a separate reviewer/auditor (different model provider — ChatGPT/OpenAI); external pre-results timestamp on the preregistration; independent re-verification."

### 8.2 Literal operational meaning

- The wording **names ChatGPT/OpenAI specifically** as the example of a "different model provider."
- The implementation provider for this campaign is this agent (NVIDIA Nemotron model). ChatGPT/OpenAI is a different model provider from the implementation provider, so the independence requirement is satisfiable by including an OpenAI-based reviewer.
- The planned audit uses **two** independent reviewers: ChatGPT/OpenAI and Claude Sonnet/Opus (Anthropic), both receiving the same final ZIP with identical SHA-256. Because ChatGPT/OpenAI is one of the two, the literal §15 naming is satisfied on paper.

### 8.3 Ambiguity recording (owner/methodology clarification)

The frozen wording specifically says "(different model provider — ChatGPT/OpenAI)." It is ambiguous whether:
- §15 requires **OpenAI specifically** (as named), or
- §15 requires merely **a provider independent from the implementation provider** (OpenAI given as an example).

Stage 25 does **not** silently reinterpret the frozen wording. Because the dual-reviewer plan includes ChatGPT/OpenAI, the literal named provider is covered. If the owner later intends to rely on Claude/Anthropic alone (without OpenAI), that would require an owner/methodology clarification, because §15 names ChatGPT/OpenAI specifically.

**Clean-room reproduction status:** NOT COMPLETE. The later post-confirmatory clean-room reproduction is a separate obligation requiring actual artifacts and independent recomputation. Merely having both models inspect the archive does **not** constitute §15 clean-room reproduction. This remains blocked pending confirmatory execution outputs.

---

## 9. Technical compatibility of each code-track option (OD-C context)

| OD-C option | Description | Preserves T1/RC2 frozen identity? | P-4 in frozen code? | Manifest impact | Compatible with original frozen v1.4.0-AC11? |
|-------------|-------------|-----------------------------------|---------------------|-----------------|-----------------------------------------------|
| Option A | Adopt RC2 as-is (T1 unchanged) | **YES** | NO | None (manifest already self-consistent) | YES — native Track A |
| Option B | Adopt Stage 23 as frozen implementation | **NO** (new code identity) | YES | Requires regenerating SHA256_MANIFEST.json (new `_manifest_hash`) | NO — new identity, not original frozen RC2 |
| Option C | Hybrid: keep RC2 canonical, P-4 as separate layer | **YES** | NO (P-4 not in frozen identity) | None | YES — but ambiguous what is "frozen" |

**Recommendation (presented, not imposed):** Option A preserves the existing D1 decision and the frozen RC2 identity with zero technical risk to Track A, but leaves P-4 enforcement outside the canonical code. Option B is technically strongest for P-4 but requires OD-C to replace T1, regenerate the manifest, and establish a new code identity — moving away from the original frozen RC2 identity. **Stage 25 makes no OD-C recommendation binding on the owner; the owner decides.**

---

## 10. Explicit OD-C decision options and consequences

**OD-C — Code identity (decision for the owner, not made by Stage 25):**

- **Exact question:** Which exact candidate source becomes the frozen AC-11 implementation — RC2 (T1, D1 designation, original frozen identity) or Stage 23 working copy (P-4 complete, requires new code identity and manifest regeneration)?
- **Why needed:** D1 designates RC2; D1' designates RC1 for a separate cycle; P-4 enforcement exists only in Stage 23. Frozen code identity must be settled before manifest regeneration, Release Lock, or OD-D can proceed.
- **Options:**
  - **A) Adopt RC2 as-is:** T1 preserved; P-4 protection absent from canonical code; §15 manifest integrity weaker (manifest self-consistent but P-4 not in code). Zero risk to frozen identity.
  - **B) Adopt Stage 23 as frozen implementation:** New code identity; regenerate `SHA256_MANIFEST.json` (resolves P-9's 3 stale entries); P-4 in frozen code; requires owner to replace T1 designation. Moves away from original frozen RC2 identity.
  - **C) Hybrid:** Keep RC2 canonical; document P-4 as separate enforcement layer not in T1. Preserves T1 identity but P-4 not part of frozen identity; ambiguity about what is "frozen."
- **Consequence of A:** T1 preserved; P-4 absent from canonical code; §20 precondition 6 (RC2) stays DONE.
- **Consequence of B:** New code identity; P-9 resolved via manifest regeneration; P-4 in frozen code; D1 designation effectively replaced (requires owner decision).
- **Consequence of C:** T1 preserved; P-4 not part of frozen identity; residual ambiguity.
- **Dependencies:** OD-C must precede any manifest regeneration or Release Lock.
- **Does NOT authorize:** Release Lock creation, new preregistration, confirmatory execution, Gate modification.
- **Default:** Track A (Option A / retain D1) unless the owner explicitly decides otherwise.

---

## 11. Issues requiring owner clarification

1. **§15 exact provider:** Does "(different model provider — ChatGPT/OpenAI)" require ChatGPT/OpenAI specifically, or merely any provider independent from the implementation provider? (Dual-reviewer plan includes OpenAI, so literal naming is covered on paper; a Claude-only path would need clarification.)
2. **D1/D1' authenticity:** `OWNER_AUTHENTICITY = NOT ESTABLISHED` (no owner key, no anchor file). Owner decision evidentiary status is affected; authentication is outside Stage 25 scope.
3. **OD-C code identity:** Retain D1/RC2 (Track A) or adopt Stage 23 identity (new code identity)? Default = retain D1.
4. **External pre-results timestamp (M-01):** NOT OBTAINED; §15 item 6 and Release Lock readiness blocked.
5. **DEFECT-023 / S-01 (false acceptance):** OPEN; δ not selected; equivalence testing not implemented; blocks claim-bearing PASS.
6. **Release Lock:** No operative governance mandates a Release Lock for the original frozen pathway; owner must decide whether to adopt the Trust Root architecture (E.1–E.5).
7. **Research Status / STOP:** PAUSED / STOP remain; §20 preconditions 1 and 2 open.

---

## 12. Local source-export archive (Section 8 of mandate)

The actual Stage 23 working-copy source files are not included in the Stage 23 GitHub report commit, so the final critic ZIP cannot be fully assembled from GitHub-only files. Stage 25 created a separate local source-export archive containing the raw-byte evidence.

### 12.1 Archive identity

| Attribute | Value |
|-----------|-------|
| Archive path | `D:\ft_userdata\AC11_CRITIC_SOURCE_EXPORT_STAGE25.zip` |
| Byte size | 238,573 bytes |
| File count | 45 |
| Archive SHA-256 | `78914CD6F8AE6CF6F2847130B88BD1F7FE5249486EACA5D2369DDFCA9DEA1A9A` |

### 12.2 Contents (source identities)

**A — T1/RC2 canonical RC2** (`research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`):
`ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `make_manifest.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`, `SHA256_MANIFEST.json`, `stats_ac.py`, `stats_ac_ci.py` + `T1_RC2_CODE_SHA256_INVENTORY.txt`.
8 manifest-covered executable modules; code manifest hash `28913cf6…`; self-consistent (NOT stale).

**B — Stage 21 baseline** (`AC11_STAGE21_WORK\code\`): same 10 files + `STAGE21_CODE_SHA256_INVENTORY.txt`. Before/after inventories byte-identical.

**C — Stage 23 working copy** (`AC11_STAGE23_WORK\code\`): complete source tree (both runners, wrapper, shared runner code, statistical modules, DGP modules, `SHA256_MANIFEST.json`) + `tests\test_p4_preregistration_enforcement.py` + copied frozen preregistration `AC11_PREREGISTRATION_V1_4_0_AC11.md` + `PREREGISTRATION_SHA256_PROOF.txt` (SHA `F79AFAF6…EA2E`, matches frozen v1.4.0-AC11) + section code/test inventories.

**D — Local evidence:** `stage21_before_inventory.json`, `stage21_after_inventory.json`, `stage23_after_inventory.json`, `RUNTIME_ENVIRONMENT.txt` (PowerShell 5.1, Python 3.12.10, NumPy), `PATH_AND_IMPORT_RESOLUTION.md`.

### 12.3 Export constraints honored

- Raw bytes only; no line-ending normalization; no source file modified.
- No manifests regenerated; `SHA256_MANIFEST.json` copied byte-identical.
- No `main()` executed; no Gate evaluated; no seeds initialized/consumed/advanced; no checkpoint resume; no holdout access; no protected computation.
- No credentials, tokens, private keys, `.env` secrets, or protected data (scanned; none present).
- `__pycache__` compiled bytecode caches excluded (derived, not source).
- No files outside the required export scope included (verified).
- No duplicate paths or ambiguous source identities (verified).

### 12.4 Export integrity evidence

1. Every file's raw-byte SHA-256 recorded in `EXPORT_FILE_INVENTORY.csv` and `EXPORT_SHA256SUMS.txt` inside the archive.
2. ZIP passes integrity testing (open-read OK).
3. Extracting the ZIP into a clean temporary directory reproduces every recorded file hash (45/45 checked, 0 mismatches).
4. No duplicate paths (verified).
5. No out-of-scope files (verified).

The owner will provide this source-export archive to ChatGPT for construction of the final consolidated critic ZIP. **Do NOT publish this ZIP to GitHub.**

---

## 13. Explicit statement: no Gate or Confirmatory operation performed

Stage 25 performed **none** of the following (mandatory stop, Section 12):

- No Gate evaluation (no `GATE_VERDICT_BLOCK` or `GATE_VERDICT_ALLOW`; static prediction only = `STATICALLY_PREDICTED_BLOCK` / `EXPECTED_TO_BLOCK`).
- No Confirmatory Series A or B execution.
- No seed consumption, initialization, or advancement.
- No checkpoint resume.
- No protected holdout access.
- No numerical equivalence / serial-parallel equivalence benchmark execution.
- No Release Lock creation or activation.
- No Gate or Registry selection or modification.
- No independent critic appointment or approval.
- No STOP/PAUSED lift.
- No preregistration or frozen-document modification.
- No manifest regeneration.

The output of Stage 25 makes the next owner decision (OD-C) unambiguous and prepares the actual source export for independent review. The ultimate target remains a genuine AC-11 PASS under the exact frozen v1.4.0-AC11 acceptance pathway unless the owner explicitly changes that objective.

---

## 14. Current AC-11 status

| Dimension | Status |
|-----------|--------|
| Technical correctness (P-4) | VERIFIED (INDEPENDENTLY_VERIFIED, 12/12); P-9 gap identified (Stage 23 manifest stale for 3 entries; T1/RC2 manifest NOT stale) |
| Methodological correctness | §15/§16/§20 matrices built; output-dependent §16 criteria unsatisfied (blocked, require confirmatory execution) |
| Governance correctness | All owner decisions identified; none made on owner's behalf; D1 operative for Track A; D1' applies to separate Track B cycle |
| Evidence correctness | Hashes verified; static manifest stale (P-9, Stage 23 only); no external timestamp (M-01); OWNER_AUTHENTICITY = NOT ESTABLISHED |

**Overall AC-11 status: BLOCKED_BY_OWNER_DECISION.** AC-11 PASS is NOT established and cannot be claimed.

Path to PASS (Track A, default):
1. OD-C code identity decision (retain D1/RC2 or adopt new identity) — unblocks P-9 manifest and OD-D.
2. OD-D Gate/Registry selection.
3. OD-E independent critic APPROVED (previous RC2 verdict was NOT APPROVED; new review required).
4. OD-STOP: Research Status lifted from PAUSED, `autonomous_stop.txt` addressed.
5. Actual Gate evaluation → ALLOW (precondition #3 of 7; not a prediction).
6. External pre-results timestamp (M-01).
7. Confirmatory Series A (seed 555774268) + Series B (seed 2026112704).
8. Serial/parallel numerical equivalence (rtol=1e-12, atol=1e-15).
9. Clean-room independent reproduction (different provider — ChatGPT/OpenAI per §15).
10. All 9 §16 criteria satisfied (conjunctive).

No step has been falsely represented as complete. No PASS is claimed.

---

*End of Stage 25 report.*
