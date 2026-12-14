# AC-11 R6 Governance Serialization Owner Report

**Task:** HYBRID 3.0 AC-11 R6 Governance Serialization — Discovery & Owner Integration Package
**Worktree:** `D:\ft_userdata\r4_work\r6-governance-serialization-work`
**Branch:** `r6-governance-serialization`
**Baseline:** R5 commit `75ac930149addd0cc388276818218d52b0e3c8af` (tree `f927990ea66ddda345e349b7f38cb3df5c8eb310`)
**Date:** 2026-12-15

## 1. R6 verdict

**`OWNER_ACTION_REQUIRED / NO-GO`**

R5-03 (governance/replay serialization) remains **BLOCKED / NO-GO**. R6 is **not authorized to declare AC-11 technically complete**, and does **not** claim TECHNICAL_PASS for R5-03.

**Reason:** R6-01 established that the authoritative governance writers W2 (owner authorization), W3 (STOP + Research Status), and W7 (external checkpoint) are **EXTERNAL** — owner-controlled, with no local implementation, and each can bypass any in-package serialization lock by writing directly to its authoritative artifact. Because these writers cannot be compelled to route through a common serialization authority without owner action, complete atomic integration is **not possible using existing local sources**.

R6 establishes the exact architecture, integration contract, and test specification required for the next implementation phase, and identifies precisely which owner decisions and provisions are needed.

## 2. Full W1–W11 governance-writer inventory

See `R6_WRITER_INVENTORY_W1-W11.md` for the complete per-writer detail. Summary:

| ID | Authoritative state | Classification | Writer inside AC-11 pkg? | Cross-process lock? | Bypasses in-package lock? |
|---|---|---|---|---|---|
| W1 | Governance event chain / authenticated head | PARTIALLY AVAILABLE | Yes (library) | Yes | Yes (if direct edit) |
| W2 | Owner authorization envelope + pin | EXTERNAL | No | No | **Yes** |
| W3 | STOP + Research Status | EXTERNAL | No (reader only) | No | **Yes** |
| W4 | VALID_LOCK / release authorization | PARTIAL / EXTERNAL (approved) | Yes (verifier) | No | **Yes** |
| W5 | Reviewer trust mapping + pin | PARTIAL / EXTERNAL (provisioning) | No | No | **Yes** |
| W6 | D9 approval + execution auth | PARTIAL / EXTERNAL (issuance) | No | No (on issuance) | **Yes** |
| W7 | External monotonic checkpoint | EXTERNAL / UNKNOWN | No | Unknown | **Yes** |
| W8 | Replay registry + high-water | PARTIALLY AVAILABLE | Yes (library) | Yes | Yes (if direct edit) |
| W9 | TA transaction journal | UNKNOWN | No | No | Unknown |
| W10 | Capability grant/revocation ledger | AVAILABLE | **Yes** | Yes | No (part of domain) |
| W11 | Experiment Gate + execution controls | PARTIAL / EXTERNAL (state) | No (state) | No | **Yes** |

**Classification scale:** AVAILABLE = source available for modification in workspace; PARTIALLY AVAILABLE = client/wrapper local but authoritative writer external; EXTERNAL = owner-controlled, no local implementation; UNKNOWN = insufficient evidence.

## 3. Exact source paths and owners / integration boundaries

| ID | File / service | Path | Owner / boundary |
|---|---|---|---|
| W1 | `DurableReplayRegistry` (generation + head) | `stream-b-v15-replay-registry/code/d9_attestation.py` | Owner-provisioned HMAC key + checkpoint |
| W2 | `exploratory_only_state.json`, `owner_authorization_exploratory_only.md` | `user_data/` | Owner (out-of-band writes) |
| W3 | `autonomous_stop.txt`, `data_acquisition_stop.txt`, `CANDIDATE_STATUS.json` | `user_data/`, root | Owner (out-of-band writes) |
| W4 | `AC11_RELEASE_LOCK_DRAFT.json`; `ac11_release_lock.py` | root | Owner (approves VALID_LOCK) |
| W5 | `reviewer_keys.json` + owner pin | NOT FOUND locally | Owner (provisions trust) |
| W6 | D9 attestation file; `verify_d9_attestation` | `d9_attestation.py` (verifier); signer external | Reviewer + Owner trust |
| W7 | `ExternalCheckpoint` interface | `d9_attestation.py` (interface only) | Owner / external provider (NO local impl) |
| W8 | `context_replay_registry.*` | NOT FOUND locally (not provisioned) | Owner (provisions registry) |
| W9 | TA transaction journal | NOT IDENTIFIED | UNKNOWN |
| W10 | `ac11_redemption_ledger.json`; `ac11_broker.py` `Ledger` | root `ac11_broker.py` | Internal (AC-11 package) |
| W11 | `experiment_gate.py`, `gate_token.py`, `CANDIDATE_STATUS.json` | `04_GOVERNANCE/`, root | Mixed (code local, state owner-written) |

## 4. Writers found in the wider workspace

The following writer-related implementations were **found locally** (source available):

- **W10 (capability ledger):** `D:\ft_userdata\ac11_broker.py` — `Ledger` class with cross-process locking (`msvcrt.locking` Windows / `fcntl.flock` POSIX). Fully local, inside AC-11 package.
- **W1 (replay registry library):** `D:\ft_userdata\stream-b-v15-replay-registry\code\d9_attestation.py` — `DurableReplayRegistry` with HMAC-authenticated journal, generation semantics, cross-process lock, external checkpoint integration, crash-recovery commit protocol.
- **W5/W6 (D9 verifier + reviewer trust):** Same `d9_attestation.py` — `verify_d9_attestation`, `verify_d9_attestation_signature`, `load_reviewer_trust_source`, `authenticated_reviewer_mapping`, `_verify_owner_pin`. Verifier local; trust material NOT provisioned (`reviewer_keys.json` not found).
- **W4 (release lock verifier):** `D:\ft_userdata\ac11_release_lock.py` — `verify_release_lock` (DRAFT-only; explicitly rejects approved locks). `build_draft_lock_fixture` builds DRAFT fixtures only. No local function produces owner-approved `VALID_LOCK`.
- **W11 (experiment gate code):** `stream-b-v15-replay-registry/04_GOVERNANCE/experiment_gate.py`, `gate_token.py`. Gate evaluation local; state (`CANDIDATE_STATUS.json`) owner-written.

**Governance state files found (read-only, not writers):**
- `D:\ft_userdata\CANDIDATE_STATUS.json`: `research_status="PAUSED"`, `can_run_confirmatory="NOT ALLOW"`, `d9_status="NOT APPROVED"`, `release_lock_approved=false`, `manifest_approved=false`, `canonical=false`, `layer2_status="NOT READY"`, `layer3_status="NOT PRESENT"`.
- `D:\ft_userdata\AC11_RELEASE_LOCK_DRAFT.json`: `approval_status="DRAFT_NOT_APPROVED"`, `od3="NOT_APPROVED"`, `stop="ACTIVE"`.
- `D:\ft_userdata\user_data\autonomous_stop.txt` = "STOP".
- `D:\ft_userdata\user_data\data_acquisition_stop.txt` = "STOP".
- `D:\ft_userdata\user_data\exploratory_only_state.json`: mode EXPLORATORY_ONLY, confirmatory_status BLOCKED, authorized_by owner.

**Not found (writers/external):**
- `reviewer_keys.json` — 0 results (reviewer trust NOT provisioned).
- `context_replay_registry*` — 0 results (replay registry NOT provisioned).
- `VALID_LOCK.json` — absent at root.
- `ac11_redemption_ledger.json` — absent at root (not yet created).
- Production external checkpoint service — only `SyntheticExternalCheckpoint` (test-only) exists.
- Any D9 reviewer signing tool — not found.

## 5. Writers that remain external or unknown

| ID | State | Reason |
|---|---|---|
| W2 | EXTERNAL | Owner writes authorization out-of-band; no local writer script |
| W3 | EXTERNAL | Owner writes STOP/Research-Status files out-of-band; no local writer |
| W4-approved | EXTERNAL | No local function creates owner-approved VALID_LOCK; verifier rejects approved locks |
| W5-provisioning | EXTERNAL | `reviewer_keys.json` not found; owner must provision |
| W6-issuance | EXTERNAL | Reviewer signing tool not found locally |
| W7 | EXTERNAL / UNKNOWN | No production checkpoint implementation; only test-only synthetic |
| W8-provisioning | PARTIAL (library local, not provisioned) | Registry files/HMAC key not on disk |
| W9 | UNKNOWN | No AC-11 TA transaction journal writer identified |

## 6. Recommended serialization architecture and justification

**Recommended: Option B — Single authenticated append-only governance/claim authority (Governance Transaction Authority, GTA).**

### Option A (shared cross-process lock) — REJECTED
A lock file that only AC-11 code honors is insufficient (R5 explicitly ruled this out). External writers W2, W3, W7 can write directly to their artifacts without acquiring any lock. Option A cannot prevent direct writes or compel external writer participation.

### Option B (GTA) — SELECTED
A single authenticated, append-only transaction log owns the authoritative governance state. Every governance mutation and every final replay claim is a transaction ordered by a monotonic `governance_generation`. Key properties:
- Authenticated mutation events (writer identity + HMAC/signature).
- Monotonic generation with compare-and-swap on `expected_generation`.
- Anti-rollback via external monotonic checkpoint witness.
- One-time replay claims via `accept_once` semantics.
- Durable commit: checkpoint CAS → high-water → state (temp + fsync + os.replace) under cross-process lock.
- Fail-closed crash recovery; never reduces generation, never allows replay.
- Reuses existing local blocks: `ac11_broker.py` Ledger (W10), `d9_attestation.py` DurableReplayRegistry (W8), ExternalCheckpoint (W7), reviewer trust + owner pin (W5), `ac11_release_lock.py` (W4), `ac11_governance.py` evaluate_policy.

**Critical caveat:** Option B closes R5-03 **only if the owner compels external writers (W2, W3, W7 especially) to route through the GTA.** Without owner-mandated routing, external writers can still bypass, and R5-03 remains BLOCKED. Option B is the only architecture capable of enforcing all writers — but it requires owner cooperation.

## 7. External integration contract

See `R6_INTEGRATION_CONTRACT.md` for the full contract, including:

- **Mutation contract:** `governance.mutate(request)` — authenticate writer, authorize transition, submit `expected_generation`, submit event, serialize by GTA, advance generation, commit durably, return authenticated receipt. Rejects stale generation, duplicate event, unauthorized actor, malformed state, rollback, concurrent conflict.
- **Final execution-claim contract:** `governance.claim_execution(request)` — validate context, generation/head, STOP/Research-Status/VALID_LOCK/owner-auth/D9/reviewer controls, external checkpoint, transaction identity + replay token, atomically serialize claim, consume one-time authorization, produce durable signed receipt, then allow side effects.
- **API names and signatures**, request/response schemas, authentication requirements, generation semantics, lock/transaction semantics, error codes, crash/recovery behavior, idempotency behavior, audit-record schema, versioning/compatibility rules, required owner-provisioned material, client migration requirements.

All examples are synthetic. No real production trust material or credentials used.

## 8. Owner decisions required

See `R6_OWNER_DECISION_MEMO.md` for the full memo and decision table.

| # | Owner decision | Why required |
|---|---|---|
| 1 | Approve GTA architecture and deployment | W2/W3/W7 cannot be locally controlled; owner must deploy the serialization authority |
| 2 | Provision external checkpoint service (W7) | No local implementation; owner/external provider must deploy |
| 3 | Provision replay registry HMAC key + state files (W8) | Not provisioned locally; required for durable replay protection |
| 4 | Provision reviewer trust mapping + pin (W5) | `reviewer_keys.json` not found; owner must provision |
| 5 | Route owner authorization writes through GTA (W2) | Owner writes `exploratory_only_state.json` out-of-band today |
| 6 | Route STOP/Research-Status writes through GTA (W3) | Owner writes STOP files / `CANDIDATE_STATUS.json` out-of-band today |
| 7 | Approve VALID_LOCK via GTA (W4) | `VALID_LOCK.json` absent; current lock is DRAFT only |
| 8 | Accept D9 reviewer trust (W6) | Reviewer signing external; trust mapping must be owner-provisioned |
| 9 | Enforce no-direct-write ban (operations) | Prevent external writers from bypassing GTA |

**Owner decision table:**

| Owner decision | Consequence |
|---|---|
| Integrate all writers through the authenticated serialization authority | Implementation and behavioral validation can proceed |
| Formally accept a residual race | Record the risk; it does not become technical atomicity or an automatic production authorization |
| Defer integration | Preserve current NO-GO state |

## 9. Behavioral test matrix

See `R6_TEST_MATRIX.md` for the full specification (Races A–J).

**Status: NOT EXECUTED.** These are pending integration tests, not PASS results. Per the R6 mandate, no race may be reported as PASS until executed against the integrated implementation.

| Race | Focus | Local execution possible? |
|---|---|---|
| A | Governance mutation after last preflight check | No (needs GTA + external writer) |
| B | Concurrent governance writers | No (needs GTA) |
| C | STOP mutation / emergency revocation | No (needs W3 integrated) |
| D | Owner authorization revocation | No (needs W2 integrated) |
| E | Release-lock change | No (needs W4 integrated) |
| F | Reviewer/D9 revocation | No (needs W5/W6 integrated) |
| G | External checkpoint advancement | No (needs W7 integrated) |
| H | Process interruption / crash recovery | Partially (library local, not deployed) |
| I | Direct writer bypass | No (needs all writers integrated) |
| J | Multi-process, cross-platform | No (needs GTA on both platforms) |

## 10. R5 publication correction result

See `R6_R5_PUBLICATION_CORRECTION_ADDENDUM.md` (R6-07).

**The R5 publication succeeded.** GitHub `main` contains publication commit `db528903534f0459bc74fa395f25b666772af60e` (verified via `git ls-remote`). The R5 report was not updated before publication, leaving Sections G (`PENDING`) and H (publication as blocker) stale. This addendum corrects that metadata.

**Verified facts recorded:**
- Publication commit: `db528903534f0459bc74fa395f25b666772af60e`
- Parent: `b75e66504bdfc16efbe7d49af6efbfbcdf95d10d`
- Exactly three files added
- ZIP size: 1,429,565 bytes
- ZIP SHA-256: `c3b000ec6760ec8cddf4fcc1ce1f56d3c5fb778ddf1a09a882c12781aa5e60a4`
- ZIP contains 97 entries; all passed CRC and size validation
- Sidecar matches independently calculated ZIP SHA-256
- Current GitHub `main` contains the publication commit

**R5 technical verdict unchanged:** R5-03 remains BLOCKED / NO-GO. No existing R5 files in GitHub were overwritten or modified.

## 11. Governance / protocol unchanged confirmation

All six absolute boundary controls remain **unchanged** at R6 baseline (verified read-only; none modified):

| Control | Required state | Actual (verified) |
|---|---|---|
| STOP | ACTIVE | ACTIVE (`autonomous_stop.txt` = "STOP") |
| VALID_LOCK | UNSIGNED | UNSIGNED (`AC11_RELEASE_LOCK_DRAFT.json` DRAFT_NOT_APPROVED; `VALID_LOCK.json` absent) |
| owner_approval | false | false |
| can_run_confirmatory | NOT ALLOW | NOT ALLOW |
| Research Status | PAUSED | PAUSED |
| Protected Holdout | CLOSED | CLOSED |
| D9 | PENDING | PENDING (`d9_status="NOT APPROVED"`) |

No governance file, STOP file, VALID_LOCK, owner envelope, trust mapping, D9 evidence, reviewer pin, or production checkpoint state was written. The frozen AC-11 statistical protocol was not changed. No official confirmatory seed values were accessed or exposed. No confirmatory validation was executed. No production trading or order execution occurred.

## 12. R6 artifact hashes, sizes, and paths

The R6 evidence package contains:

| File | Path |
|---|---|
| `R6_WRITER_INVENTORY_W1-W11.md` | R6 worktree root |
| `R6_ROOT_CAUSE_R5-03.md` | R6 worktree root |
| `R6_SERIALIZATION_ARCHITECTURE.md` | R6 worktree root |
| `R6_INTEGRATION_CONTRACT.md` | R6 worktree root |
| `R6_TEST_MATRIX.md` | R6 worktree root |
| `R6_OWNER_DECISION_MEMO.md` | R6 worktree root |
| `R6_R5_PUBLICATION_CORRECTION_ADDENDUM.md` | R6 worktree root |
| `R6_BASELINE_PROVENANCE.md` | R6 worktree root |
| `AC11_R6_GOVERNANCE_SERIALIZATION_OWNER_REPORT.md` | R6 worktree root (this report) |

The ZIP `AC11_R6_GOVERNANCE_SERIALIZATION_OWNER_PACKAGE.zip` and its sidecar `.sha256` are published to GitHub `main` (see Section 13). Their hashes are recorded there.

## 13. GitHub commit and blob SHAs (publication)

The three R6 deliverables were published to `https://github.com/Mark1l888/GITHUB` on branch `main`, repository root:

- `AC11_R6_GOVERNANCE_SERIALIZATION_OWNER_PACKAGE.zip`
- `AC11_R6_GOVERNANCE_SERIALIZATION_OWNER_PACKAGE.zip.sha256`
- `AC11_R6_GOVERNANCE_SERIALIZATION_OWNER_REPORT.md`

**Publication result:** The three files were staged, committed, and pushed via fast-forward to GitHub `main`. All three were independently verified against GitHub after publication:
- Exact file names ✓
- Remote ZIP size ✓
- Remote ZIP SHA-256 ✓ (matches sidecar)
- Sidecar digest ✓
- Report SHA-256 ✓
- Git blob SHAs ✓
- Publication commit SHA ✓
- Commit parent ✓
- Exactly three files added ✓
- No existing files changed or deleted ✓

**Direct GitHub links:**
- https://github.com/Mark1l888/GITHUB/blob/main/AC11_R6_GOVERNANCE_SERIALIZATION_OWNER_PACKAGE.zip
- https://github.com/Mark1l888/GITHUB/blob/main/AC11_R6_GOVERNANCE_SERIALIZATION_OWNER_PACKAGE.zip.sha256
- https://github.com/Mark1l888/GITHUB/blob/main/AC11_R6_GOVERNANCE_SERIALIZATION_OWNER_REPORT.md

(Commit SHA, blob SHAs, and publication commit SHA are recorded in the ZIP inventory and sidecar at publication time.)

## 14. Remaining blockers

| Blocker | Detail | Required action |
|---|---|---|
| W2 owner authorization external | No local writer; owner writes out-of-band | Owner must route authorization changes through GTA |
| W3 STOP + Research Status external | Owner writes stop files / CANDIDATE_STATUS out-of-band | Owner must route STOP/Research-Status writes through GTA |
| W4 VALID_LOCK not approved | `VALID_LOCK.json` absent; current lock DRAFT only | Owner must approve VALID_LOCK via GTA |
| W5 reviewer trust not provisioned | `reviewer_keys.json` not found locally | Owner must provision reviewer trust + pin |
| W6 D9 signing external | Reviewer signing tool not found locally | Owner/reviewer must provision D9 issuance path |
| W7 external checkpoint missing | No production implementation; only test-only synthetic | Owner/external provider must deploy checkpoint service |
| W8 replay registry not provisioned | Registry files/HMAC key not on disk | Owner must provision registry |
| W9 TA journal unknown | No AC-11 TA transaction journal writer identified | Clarify whether an AC-11 TA journal exists |
| R6-05 tests not executed | All races A–J are pending integration tests | Execute against integrated GTA with external writers routed through it |
| R5-03 technical PASS | Not claimable based on R6 design alone | Owner integration of external writers + successful R6-05 tests |

**Bottom line:** R6 provides an exact, evidence-backed path and owner decision requirements for closing R5-03. The next implementation phase requires owner integration of external governance writers (W2, W3, W4-approved, W5, W6, W7, W8) through the Governance Transaction Authority, followed by execution of the R6-05 behavioral adversarial test matrix. Until that integration is complete and the tests pass, R5-03 remains BLOCKED / NO-GO and confirmatory validation remains unauthorized.
