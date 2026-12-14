# AC11 REMEDIATION R5 — INDEPENDENT AUDIT FINAL REPORT

**Project:** HYBRID 3.0 — AC-11 Security Remediation (R5)  
**Date:** 2026-12-15  
**Coordinator:** BUILD agent  
**Baseline:** R4 final commit `249d903d2951edd4868eec013a97f39db0b68f40` (tree `dfe7975f353ccead75eac596d8181ca997860af7`, parent `b74cf7a73b916e8ad76bfddc5b449d0d38be3cf0`)  
**R5 worktree/branch:** `D:\ft_userdata\r4_work\r5-remediation-work` / `r5-remediation`  
**R5 final commit:** `75ac930149addd0cc388276818218d52b0e3c8af` (tree `f927990ea66ddda345e349b7f38cb3df5c8eb310`, parent `249d903…`)

---

## A. Executive verdict

**TECHNICAL_BLOCKED / NO-GO**

The R5 full test suite is green (353 passed, 0 failed), PowerShell 5.1 passes 10/10, and the independent adversarial critic confirms R5-01 and R5-02 are closed with all bypass attempts blocked. **However**, R5-03 (governance freshness and final replay claim serialization) cannot be demonstrated as closed: the authoritative governance writers live outside the AC-11 package and honor no shared lock, so no enforceable serialization boundary across governance and the replay claim is achievable in the current architecture. Per the mandate, a critical security boundary that remains unresolved precludes TECHNICAL_PASS.

| R5 ID | Condition | Verdict |
|-------|-----------|---------|
| R5-01 | Direct replay authorization bypass closed | **PASS** (critic-verified) |
| R5-02 | All binding values independently derived/verified | **PASS** (critic-verified) |
| R5-03 | Governance freshness + claim serialization, or documented blocker | **BLOCKED / NO-GO** (documented) |
| R5-04 | Journal/registry crash recovery & idempotency safe | **PASS** |
| R5-05 | Behavioral adversarial tests | **PASS** |
| R5-06 | Full suite passes, exact accounting | **PASS** (353/353) |
| R5-07 | PowerShell 5.1 reproducible | **PASS** (10/10) |
| R5-08 | Git provenance via bundle | **PASS** (bundle OK, fresh-clone verified) |
| R5-09 | Evidence ZIP internal consistency | **PASS** (CRC + sidecar verified) |
| R5-10 | Frozen protocol/governance unchanged | **PASS** |

Because R5-03 remains a **critical unresolved security boundary**, the overall verdict is **TECHNICAL_BLOCKED / NO-GO**, not TECHNICAL_PASS. External owner provisioning (an authenticated governance serialization source) is required to close R5-03; that is separate from technical test completion.

---

## B. R5 security findings

### B.1 R5-01 — Direct replay-consumption authorization bypass (CLOSED / PASS)

**Original vulnerability.** `DurableReplayRegistry.authorize_consumption(attestation_id)` (`d9_attestation.py` R4 line ~1136) was a public mutator that granted replay-consumption authority from a bare string, adding it to an in-memory set (`self._authorized_consumptions.add(attestation_id)`). `consume_context()` checked only set membership. Any in-process caller with a registry reference could self-authorize and consume without `ta_begin → ta_prepare → ta_commit`. The existing R4 test `test_r4_07_consume_context_requires_ta_authorization` only tested direct consumption without first calling `authorize_consumption` — insufficient.

**Reproducer (R5 adversarial test `tests/test_r5_adversarial.py::test_r5_01_02`).** Calling `registry.authorize_consumption(token_hash)` directly now raises `ReplayRegistryNotProvisioned` (tombstone), and a subsequent `consume_context` still fails; the context remains `ISSUED_PENDING`. Against R4, the same call would have succeeded.

**Root cause.** Authorization was a public string→set operation with no proof of Transaction Authority origin, no transaction/context/instance binding, no durable grant, and no PREPARED-state verification.

**Implemented correction.**
- `authorize_consumption()` is now a **fail-closed tombstone** that always raises `ReplayRegistryNotProvisioned` (direct ID-based authorization removed).
- A sealed `ConsumptionCapability` dataclass (HMAC-MAC-bound) is minted **only** by `mint_consumption_capability()` in `ta_prepare()`, after the PREPARED journal record is durable. It binds: transaction ID, replay token hash, binding hash, issuance digest, registry instance ID, journal identity, journal seq/generation, and a nonce.
- The registry independently authenticates the PREPARED journal record via the owner-provisioned TA journal HMAC key before granting (no circular trust — registry re-derives its own `_instance_id` from its provisioned material).
- A durable, HMAC-authenticated grant ledger (`capability_grants.json`) transitions GRANTED → USED atomically under the registry cross-process lock; grants are revoked on `ta_abort`.
- `consume_context()` requires a valid `ConsumptionCapability`; a bare ID or `None` is rejected.

**Adversarial test proving correction.** `tests/test_r5_adversarial.py` covers all 11 mandatory scenarios: direct consume without capability (fails), direct `authorize_consumption` rejected, forged capability rejected, different transaction ID rejected, capability from another registry instance rejected, authorization from a different transaction rejected, valid TA transaction succeeds, aborted transaction cannot authorize, PREPARED transaction cannot authorize a different context, restart/recovery cannot authorize an unauthorized transaction, concurrent double-claim yields exactly one winner, and a bare string cannot be used as a capability. All pass.

**Independent critic verdict:** R5-01 PASS — all 9 bypass attempts BLOCKED (see `r5_investigation/independent_critic_review.md`).

**Remaining limitation.** None for R5-01; the boundary protects ordinary supported-API callers and object-level forgery. It does not (and cannot) protect against arbitrary malicious code execution inside the same process — this is explicitly documented as the Python threat model and is out of scope.

---

### B.2 R5-02 — TA binding fields not independently re-derived (CLOSED / PASS)

**Original vulnerability.** `_validate_ctx_against_stored_bindings()` (`ta_coordinator.py` R4 line ~677) reconstructed the canonical binding dictionary from `stored_data` (values already stored in the journal at `ta_begin`) and hashed that against the hash originally written from the same dict — a circular self-check for 10 of 15 fields (`project_id`, `nonce`, `issuance_digest`, `evidence_digest`, `governance_head`, `reviewer_mapping`, `release_runner_identity`, `provider_identity`, `provider_generation`, `registry_identity`), plus `policy_identity` transitively. `ta_prepare` performed **no** binding validation at all. `_validate_binding_fields` allowed 9 fields to be empty (only 6 non-empty). `provider_generation` was a hard-coded `""`; `release_runner_identity` was a static descriptive string.

**Reproducer (R5 adversarial test `test_r5_02_02`).** Supplying `provider_generation=""` at `ta_begin` now raises `TransactionAuthorityError` ("must be a non-empty str"). Against R4, an empty `provider_generation` was accepted.

**Root cause.** Binding values were copied from the caller-supplied/stored record and re-hashed against themselves; no field was genuinely re-derived from an authoritative live source at prepare/commit.

**Implemented correction.** Introduced `_derive_binding_values()` — the single component allowed to produce binding values — deriving all 15 fields from authoritative sources at every stage:
1. `project_id` — TA config (`self._project_id`), cross-checked against registry + provider + governance scope.
2. `protocol` — `ctx.protocol()`, asserted `== self._protocol`.
3. `series` — `ctx.series()`.
4. `scope` — `ctx.scope()`.
5. `nonce` — `_v15_issuance_nonce(ctx)` (SHA-256 over series|protocol|release|scope|issued_at|expires_at).
6. `replay_token_hash` — `sha256(ctx.token())` (C4-D: `transaction_id ==` this).
7. `issuance_digest` — durable registry `find_context_entry(token_hash)["issuance_digest"]` (HMAC-authenticated).
8. `evidence_digest` — `sha256(canonical_json(ctx.evidence_hashes()))`.
9. `governance_head` — `ctx.evidence()["governance_head_hash"]` (sealed into context; live governance re-validation at prepare).
10. `policy_identity` — `ctx.release_hash()` (manifest digest, owner-signed).
11. `reviewer_mapping` — `registry._reviewer_mapping_sha256` (owner-provisioned file).
12. `release_runner_identity` — `project/protocol/SHA-256(exact runner module bytes)`, symlink-checked.
13. `provider_identity` — `registry._checkpoint_provider_fingerprint` (owner-provisioned).
14. `provider_generation` — **live** `ExternalCheckpoint.read_generation()` from the authenticated external checkpoint.
15. `registry_identity` — `registry._registry_identity()`.

`_validate_binding_fields` now requires all 15 fields non-empty in production. `ta_prepare` re-derives live identity fields and compares to stored (fail-closed on mismatch). `ta_commit` compares all 15 derived fields to stored and re-computes the canonical hash. Idempotent retry re-validates (provider_generation compared to stored post-consume, by design).

**Adversarial test proving correction.** `test_r5_02_01`–`test_r5_02_07`: empty replay_token_hash, empty provider_generation, empty runner identity, provider_generation change between prepare/commit (fail-closed), ta_commit derives all bindings from ctx, runner identity matches executing module bytes, all 15 fields re-checked on commit (each tampered field fails closed). All pass.

**Independent critic verdict:** R5-02 PASS — all 6 bypass attempts BLOCKED.

**Remaining limitation.** No in-repo production `ExternalCheckpoint` subclass exists; provider_generation can only be live-derived if an owner-provisions an authenticated external checkpoint with an authenticated `read_generation()`. If that provider lacks the required interface, production fails closed (documented in R5-02 design). Production remains blocked until owner provisions the external checkpoint trust material.

---

### B.3 R5-03 — Governance/replay race (BLOCKED / NO-GO)

**Original vulnerability.** `run_confirmation()` calls `_revalidate_current_governance()` then `ta_begin/ta_prepare/ta_commit`. Governance and the replay registry use separate records/locks, so a governance change can occur after the last revalidation but before the replay claim. The R4 test `test_no_atomicity_claim_between_governance_and_claim` used only `inspect.getsource()` substring assertions and explicitly documented the race as unresolved.

**Investigation (R5-03 design).** Inventory of every writer of authoritative governance state:
- `ac11_governance.py` — read-only verifier (`build_approved_lock()` returns a dict; `read_governance_state()` diagnostics only). No writer.
- `ac11_release_lock.py` — read-only verifier. No writer.
- STOP / Research-Status / `VALID_LOCK.json` / reviewer mapping / D9 evidence / external monotonic checkpoint — all **external / owner-provisioned** (governance trust bundle, owner envelope, release lock). None of these external writers honors any in-package lock.
- In-repo replay registry and TA journal each lock a **different** file (`<state_path>.lock` vs `transaction_journal.json.lock`) via `_cross_process_file_lock`.

No single enforceable serialization boundary across all writers is achievable: the governance writers live outside the package and none honors a shared lock. Options A (shared lock honored by every writer) and B (single append-only source) require owner-controlled external changes. Option C (validating governance generation under the in-repo claim lock) is a window-reducing mitigation only, not atomicity.

**Disposition.** R5-03 is **BLOCKED / NO-GO**. The residual race (governance can change between revalidation and claim) is explicitly documented as unresolved, not claimed fixed. Production fail-closed behavior is preserved: STOP remains ACTIVE, Research Status PAUSED, can_run_confirmatory NOT ALLOW. No owner approvals or governance state were fabricated.

**Required to close.** Owner decision: make all external governance writers append through one authenticated serialization source/lock that the final replay claim also honors, or formally accept the residual governance/replay window as a production risk.

---

### B.4 R5-04 — Review journal recovery and transaction lifecycle (PASS)

**Assessed.** `ta_begin`/`ta_prepare`/`ta_commit`/`ta_abort`; journal authentication and monotonic sequence; registry/journal cross-process locks; crash recovery between registry consumption and journal COMMITTED; idempotent retry; duplicate transaction IDs; concurrent transactions; registry rollback and external checkpoint freshness; Series A/B isolation.

**Crash-recovery guarantee.** Recovery distinguishes: (a) registry CONSUMED but journal has no COMMITTED → ambiguous "claim-before-COMMITTED", raised as `TransactionRecoveryRequired` (owner resolution, fail-closed); (b) recent non-terminal transaction within the recovery lease → presumed live, left untouched (no auto-abort of a genuinely live PREPARED transaction); (c) stale non-terminal transaction outside the lease → safely aborted. A consumed context can never return to ISSUED_PENDING; duplicate transaction IDs are rejected; idempotent retry with a different context fails closed; series isolation enforced (one series' capability cannot consume another's context).

**Adversarial tests added** (`tests/test_r5_adversarial.py` R5-04): modified context rejected while PREPARED (context remains ISSUED_PENDING, transaction not committed), idempotent retry with same context succeeds, duplicate transaction ID rejected, consume-without-capability fails closed, series isolation (Series A capability cannot touch Series B context). All pass.

---

## C. Test evidence

### C.1 Full-suite command
```
C:\Program Files\Python312\python.exe -m pytest tests/ -v --tb=short --junitxml=<results.xml>
```
Run from `D:\ft_userdata\r4_work\r5-remediation-work`.

### C.2 Environment and versions
- Python 3.12.10 (`C:\Program Files\Python312\python.exe`)
- pytest 9.2.0, pluggy 1.7.0, numpy 2.5.5, cryptography 51.0.1
- Platform: Windows-11-10.0.26300-SP0 (win32)
- pytest.ini: `[pytest]` (empty), rootdir = worktree

### C.3 Collected count / results
- Collected: **353** items (all accounted for: 0 failed, 0 skipped, 0 errors, 0 xfailed, 0 xpassed)
- Passed: **353**
- Baseline R4 (historical, preserved): 328 passed in 44.83s
- R5 full suite: **353 passed in 53.14s** (328 baseline + 25 new adversarial)
- Raw log saved: `r5_evidence_build\r5_final_full_suite_raw.log`
- Structured results: `r5_evidence_build\r5_final_results.xml` (JUnit)

Per-module pass counts: test_replay_registry 38, test_r4_remediation 34, test_mutation_harness 32, test_bootstrap_receipt 27, test_r5_adversarial 25, test_v15_execution_context 25, test_package_layout 24, test_final_claim_ordering 24, test_execution_context 17, test_ta_coordinator 15, plus smaller modules.

### C.4 Targeted adversarial results
`tests/test_r5_adversarial.py`: **25 passed** (R5-01 ×12, R5-02 ×7, R5-04 ×6). Independent targeted re-run: 74 passed across adversarial + ta_coordinator + r4_remediation modules.

### C.5 PowerShell 5.1 results
Script: `tests/v15/test_ps_trust_chain.ps1`  
Transcript saved: `r5_evidence_build\powershell_51_transcript.txt`  
**10/10 passed** (RSA key generation, public-key export/re-import, SHA-256, RSA-PKCS1-v1.5/SHA-256 sign+verify, wrong-key reject, tampered-payload reject, wrong-OID reject, synthetic trust chain Layer0→Root→Bootstrap, modified-root-body reject, production launcher parses with zero parser errors).  
Result: PASSED — 10 of 10 tests passed, exit 0.

### C.6 Evidence preservation
Failing logs are preserved if any test fails; no failed run was replaced by a later successful run while omitting earlier evidence. (No failures occurred in the final R5 run.)

---

## D. Git provenance

| Item | Value |
|------|-------|
| R4 baseline commit | `249d903d2951edd4868eec013a97f39db0b68f40` |
| R4 baseline tree | `dfe7975f353ccead75eac596d8181ca997860af7` |
| R4 baseline parent | `b74cf7a73b916e8ad76bfddc5b449d0d38be3cf0` |
| R5 final commit | `75ac930149addd0cc388276818218d52b0e3c8af` |
| R5 final tree | `f927990ea66ddda345e349b7f38cb3df5c8eb310` |
| R5 parent | `249d903d2951edd4868eec013a97f39db0b68f40` (R4 baseline) |
| R5 branch | `r5-remediation` |

**Git bundle verification (independent, fresh clone):**
- `git bundle verify r5_remediation.bundle` → OK ("...is okay", records a complete history)
- Fresh temp clone: bundle verified, `r5-remediation` branch resolves to `75ac930…`
- Clone tree `f927990…` matches reported R5 tree
- R4 parent chain preserved (parent = `249d903…`)
- Checked-out source matches files in the R5 evidence package (e.g. `code/d9_attestation.py` 2119 lines in both)

The bundle includes only the `r5-remediation` branch and its ancestry back to the verified R4 baseline — no unrelated branches or history. The R4 ZIP was a source snapshot (not a Git bundle); R5 provenance is independently verifiable via the included bundle.

---

## E. Governance and protocol

Explicit before/after comparison — **all protected states remained unchanged**:

| Control | Before (R4 baseline) | After (R5) | Changed? |
|---------|----------------------|------------|----------|
| STOP | ACTIVE | ACTIVE | No |
| VALID_LOCK | UNSIGNED | UNSIGNED | No |
| owner_approval | false | false | No |
| can_run_confirmatory | NOT ALLOW | NOT ALLOW | No |
| Research Status | PAUSED | PAUSED | No |
| Protected Holdout | CLOSED | CLOSED | No |
| D9 | PENDING | PENDING | No |

Confirmed:
- No official confirmatory validation was run.
- No official seed values were accessed, printed, extracted, derived, or exposed.
- No production or production-config changes were made.
- The isolated R5 worktree contains no unintended modification to protected governance state (`VALID_LOCK.json` remains an UNSIGNED template with placeholder runner/config hashes explicitly rejected by `verify_lock_signature()`).
- The STOP file `user_data/autonomous_stop.txt` was not touched.

---

## F. Evidence package

Three artifacts (all rebuilt from verified R5 final state):

| Artifact | Local path | Byte size | Local SHA-256 | Git blob SHA | GitHub blob URL | Raw URL |
|----------|-----------|-----------|---------------|--------------|-----------------|---------|
| ZIP | `...r5_evidence_build\AC11_REMEDIATION_R5_INDEPENDENT_AUDIT.zip` | 1,429,565 | `c3b000ec6760ec8cddf4fcc1ce1f56d3c5fb778ddf1a09a882c12781aa5e60a4` | — (pre-publish) | — | — |
| Sidecar | `...AC11_REMEDIATION_R5_INDEPENDENT_AUDIT.zip.sha256` | 128 | matches ZIP digest | — | — | — |
| Report | `...AC11_REMEDIATION_R5_FINAL_REPORT.md` | — | — | — | — | — |

**ZIP contents (97 entries):** complete R5 source snapshot (code/, tests/, root), full raw test log, structured JUnit results, environment info, PowerShell 5.1 transcript, adversarial-targeted log, investigation design reports (R5-01/02/03/05), independent critic review, Git bundle (`r5_remediation.bundle`) + provenance metadata, complete artifact inventory (96 entries with path/size/SHA-256).

**Zero-byte file handling:** No empty source/test files are packaged as evidence. Zero-byte entries in the R4 ZIP (`SEED_EXPOSURE_INCIDENT_NOTE.md`, `mutation_results.json`, empty `tests/test_execution_context.py` which collects 0 tests, and 8× placeholder `V16_*.md` docs) were identified as accidental placeholders in the R4 audit and are intentionally carried as historical artifacts only where tracked; no new zero-byte evidence files were created for R5.

**Integrity:** ZIP CRC verified OK (`testzip` returned None); every entry's CRC and uncompressed size valid; sidecar SHA-256 independently recalculated and matches.

---

## G. GitHub publication

**PENDING** — artifacts are built locally but not yet published. To be published to `https://github.com/Mark1l888/GITHUB` on branch `main`:
- Previous `main` HEAD: to be fetched at publish time
- Publication commit: `Add AC-11 R5 final remediation evidence package` (fast-forward, exactly 3 new files)
- Files: the ZIP, sidecar, and final report (zero unrelated changes)

Post-publication verification (remote `main`): all three filenames exist in root; blob/raw URLs resolve; remote ZIP size + SHA-256 match local; remote report matches local; remote blob SHAs match local Git blob SHAs; publication commit present on `main` with expected parent.

---

## H. Remaining blockers

**Technical blockers (R5 scope):**
1. **R5-03 BLOCKED — Governance/replay race.** No enforceable serialization boundary across governance and the replay claim is achievable because all authoritative governance writers (governance trust bundle, owner envelope, STOP/Research-Status, VALID_LOCK, reviewer mapping/D9 evidence, external monotonic checkpoint) live outside the AC-11 package and honor no shared lock. Required: owner decision to route all governance writers through one authenticated serialization source/lock that the final replay claim also honors, or formal acceptance of the residual window. Production remains fail-closed; STOP ACTIVE, all governance states unchanged.

**External owner-provisioning blockers (separate from technical completion):**
2. **Production trust material not provisioned.** No production `ExternalCheckpoint` subclass exists in-repo; `provider_generation` cannot be live-derived from an authenticated production provider until the owner provisions the external checkpoint trust anchor/fingerprint. Production fails closed until then.
3. **No owner approval / confirmatory authorization.** `owner_approval=false`, `can_run_confirmatory=NOT ALLOW`, Research Status PAUSED, Protected Holdout CLOSED, D9 PENDING — all unchanged and required to remain so. A test suite cannot substitute for owner-supplied production trust material.
4. **Publication to GitHub `main`.** The three R5 artifacts are built locally and verified (ZIP CRC + sidecar match) but have not yet been pushed to `https://github.com/Mark1l888/GITHUB` branch `main`. This is a required final step.

**Distinction:** Items 1 is a technical blocker (prevents TECHNICAL_PASS). Items 2–4 are external owner-provisioning / publication steps, distinct from technical test completion.

---

## I. Methodology & self-review

Applied the FULL-SCOPE INVESTIGATION → COMPLETE DEFECT INVENTORY → CONSOLIDATED REMEDIATION → FULL SELF-VERIFICATION → EVIDENCE-BASED COMPLETION standard and the Hybrid Research Protocol stages A–F. After each correction: reviewed the complete diff, tested positive/negative/malformed/stale/replayed/substituted contexts, tested concurrency and crash recovery, re-ran affected existing tests, then the full suite. The independent critic (separate subagent) adversarially reviewed R5-01/R5-02 and confirmed all 15 bypass attempts BLOCKED. No assertion was weakened to match behavior; no test was altered to agree with an unverified claim; no unsupported security claim was made.

---

*End of report.*
