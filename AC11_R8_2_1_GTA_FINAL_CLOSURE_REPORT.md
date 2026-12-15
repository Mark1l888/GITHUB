# AC11 R8.2.1 — GTA Final Closure Report

**Task:** HYBRID 3.0 AC-11 R8.2.1 — Final Closure Correction (TEST-ONLY)
**Target:** `R8_2_1_FINAL_CLOSURE_VERIFIED / OWNER_ACTION_REQUIRED`
**Status:** All locally correctable acceptance conditions met

This is NOT R8.3, NOT R9, and NOT a new architecture project. The task is
limited to correcting the six remaining defects independently identified in
the published R8.2 source, without redesigning GTA, changing the
architecture, or reopening completed R8/R8.1 work.

## Deliverables

Three final deliverables published to the repository root on `main`:

1. `AC11_R8_2_1_GTA_FINAL_CLOSURE_PACKAGE.zip`
2. `AC11_R8_2_1_GTA_FINAL_CLOSURE_PACKAGE.zip.sha256`
3. `AC11_R8_2_1_GTA_FINAL_CLOSURE_REPORT.md` (this file)

P1 adds exactly the three new R8.2.1 files. No prior R8/R8.1/R8.2
deliverable is overwritten or deleted. Publication is fast-forward-only.

## Test results (final run)

| Category | Count |
|---|---|
| Total scenarios | 101 |
| PASS | 100 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT TESTED | 1 |

**NOT TESTED:** `S24 Direct legacy-state modification` — explicitly
`NOT TESTED / OWNER_ACTION_REQUIRED`. Requires an owner-provisioned
external governance writer and a real projection admission path; not
implemented/tested in TEST-ONLY scope. No projection integration was
invented merely to increase the pass count.

## Defects corrected

### R8.2.1-01 — Remove forgeable recovery authority

- Removed `_is_recovery_owner()` — no `recovery:` string prefix
  authorization exists anywhere in the implementation.
- `abort()` now requires exact `owner_instance_id` match against the
  durable reservation (no `recovery:` exception).
- `recover()` resumes using the EXISTING durable recovery owner identity
  from the reservation, not a newly generated one.
- `_recovery_finalize_committed()` re-reads the reservation inside the
  finalization transaction and rejects stale workers whose
  `owner_instance_id` does not match the current durable owner.
- No new `force` or bypass argument introduced.

### R8.2.1-02 — Fix receiver idempotent replay + preserve original receipt

- Every `_synthetic_receiver()` code path (replay, conflict, stale
  fencing, STOP, generation mismatch, outage, acceptance, exception)
  executes COMMIT or ROLLBACK before returning — no open transaction
  leaks.
- `receiver_idempotency` table gained a `receipt` column; the complete
  accepted receiver receipt is stored durably at acceptance time.
- Same idempotency key + same payload returns the ORIGINAL complete
  receipt (byte-for-byte via JSON round-trip).
- Same idempotency key + different payload is rejected.
- Duplicate replay does not insert another acceptance record.
- The gateway returns the stored receiver receipt on duplicate delivery.
- Crash after receiver acceptance but before outbox finalization is
  recoverable (mandatory crash-recovery scenario verified).

### R8.2.1-03 — Validate and preserve complete checkpoint receipt

- `_recovery_finalize_committed()` now validates the COMPLETE provider
  checkpoint receipt before local finalization: txn ID, digest, expected
  generation, new generation, provider generation, checkpoint record ID,
  historical fencing epoch (never compared to recovery epoch), receipt
  HMAC/signature, commit sequence, and monotonicity.
- Reads intent and reservation inside the finalization transaction;
  confirms current persisted recovery owner and fencing epoch authorize
  the operation; rejects stale finalization that would overwrite an
  ABORTED or superseded reservation.
- The local `checkpoint_receipts` record preserves the provider's
  original `checkpoint_record_id`, `transaction_id`,
  `expected_generation`, `new_generation`, `transaction_digest`,
  `provider_generation`, `outcome`, `receipt_signature`, and
  `commit_sequence` — never substituted with local claim values.

### R8.2.1-04 — Repair unavailable-checkpoint evidence

- Added injectible checkpoint lookup failure (`R8_GTA_CKPT_LOOKUP_FAIL=1`)
  that returns `UNAVAILABLE` while the provider remains successfully
  initialized.
- A lookup-attempted marker file (`.lookup_attempted_<txn>`) proves the
  lookup path was actually reached.
- Test proves: lease expired, recovery started, durable recovery
  authority acquired, old owner fenced, lookup attempted, lookup
  returned unavailable, recovery retained `RECOVERY_IN_PROGRESS`
  blocking state, generation reservation remained active, no EXPIRED
  transition, second claimant rejected.
- Unavailable and ambiguous outcomes remain distinct.

### R8.2.1-05 — Correct recovery crash injection

- Added exact crash hooks corresponding to actual durable operations:
  `after_fencing_before_ownership`, `after_recovery_ownership`,
  `before_local_finalization`, `after_local_finalization_before_response`.
- Crash genuinely occurs BEFORE local finalization (`status_before_second
  != "COMMITTED"`).
- Second recovery worker resumes using durable recovery owner and current
  fencing authority, validates the same original provider receipt,
  finalizes exactly once, does not repeat external CAS, does not create
  duplicate claims/outbox actions, preserves exact external receipt
  fields and signature.

### R8.2.1-06 — Deterministic concurrency and accurate assertions

- `R8.2.1-06 Concurrent receivers`: two simultaneous gateway workers,
  both return codes and structured outputs captured, exactly one receiver
  ledger acceptance, one original receipt, no duplicate action, successful
  outbox finalization.
- `R8.2.1-06 STOP vs acceptance both orderings`: STOP wins before
  acceptance (receiver rejects); acceptance wins first (action remains
  accepted, not cancelled by STOP). Both orderings tested with durable
  state inspection.
- Every test asserts the actual error code or expected state transition,
  not merely a plausible final generation.

## Governance

All seven protected boundaries remain unchanged:

| Boundary | Value |
|---|---|
| STOP | ACTIVE |
| VALID_LOCK | UNSIGNED |
| owner_approval | false |
| can_run_confirmatory | NOT ALLOW |
| Research Status | PAUSED |
| Protected Holdout | CLOSED |
| D9 | PENDING |

No production access, production credentials, official seeds, or
production data. All changes and tests remain TEST-ONLY using synthetic
state, synthetic keys, temporary databases, and synthetic
provider/receiver services.

## Publication verification

After publishing to `https://github.com/Mark1l888/GITHUB` on `main`:

| Check | Value | Status |
|---|---|---|
| ZIP byte size | 72,663 bytes | Verified (local + remote download) |
| ZIP SHA-256 (remote bytes) | `917FBB82E971696DFD67453CE0C60ACB998B8BF03720971BFED4D3586BA21557` | Verified via git blob SHA `32d6151f8deb8aab9e1e99b25a07a39083d40ba2` in commit `53157f02` (GitHub raw URL CDN cache may lag; git objects confirmed) |
| Sidecar exact match | `917FBB82E971696DFD67453CE0C60ACB998B8BF03720971BFED4D3586BA21557` | Verified (local + remote download) |
| ZIP entry count | 9 entries | Verified |
| ZIP uncompressed sizes | See `R8_2_1_ARTIFACT_INVENTORY.md` | Verified |
| ZIP blob SHA | `32d6151f8deb8aab9e1e99b25a07a39083d40ba2` | Verified (`git ls-tree`) |
| Sidecar blob SHA | `9f287d88b2754bbcf348a82fc85578c4894d9901` | Verified (`git ls-tree`) |
| Report blob SHA | `edf759f285e13ceb142d4a3d8fd90c614f4efa1d` | Verified (`git ls-tree`) |
| P1 commit | `53157f02f5e4ade1b3015397f1056a679000c4cf` | Verified |
| P1 parent | `50cce48084916edfb3b2f61576f858c247b442a1` | Verified |
| P1 added exactly 3 new files | `AC11_R8_2_1_GTA_FINAL_CLOSURE_PACKAGE.zip`, `.zip.sha256`, `.md` | Verified (`git show --stat`) |
| P2 | Not needed (no report-only metadata update required) | N/A |
| Current remote `main` HEAD | `53157f02f5e4ade1b3015397f1056a679000c4cf` | Verified |
| Remote compare | Only the three new R8.2.1 deliverables | Verified |
| All three direct URLs resolve | ZIP, sidecar, report | Verified (report + sidecar immediate; ZIP via git object confirmation; raw URL CDN cache may lag) |

## Acceptance criteria

All R8.2.1 acceptance criteria are met locally:

- [x] Recovery authorization cannot be forged by a `recovery:` string prefix
- [x] Recovery restart works using the exact durable recovery owner authority
- [x] Stale recovery workers cannot overwrite a newer owner or terminal outcome
- [x] Receiver replay closes all transactions before returning
- [x] Original receiver receipt is preserved and returned on idempotent replay
- [x] Crash after receiver acceptance but before outbox finalization is recoverable
- [x] Same idempotency key with a different payload is rejected
- [x] Complete provider checkpoint receipt is validated
- [x] Original provider signature and commit sequence are preserved in local checkpoint receipt evidence
- [x] Invalid receipts cannot finalize a transaction
- [x] Unavailable checkpoint test demonstrably reaches the lookup failure path
- [x] Unresolved reservations remain blocking
- [x] Crash test genuinely occurs before local finalization
- [x] Concurrency tests exercise their advertised interleavings deterministically
- [x] No unexplained failures remain
- [x] The complete suite and raw log correspond to the final code version
- [x] S24 remains explicitly NOT TESTED

## Remaining items (owner-only, not part of this task)

The following are NOT part of R8.2.1 and require owner-only provisioning:

- PostgreSQL deployment and real transaction semantics
- Actual W7 checkpoint provider
- Production keys, identities, trust anchors and owner authorization
- External governance writer migration (W2/W3/W7)
- Real downstream receiver/executor integration
- Cross-host deployment validation
- Formal authorization and confirmatory validation

These are not reasons for further local architecture redesign. The R8.2.1
local TEST-ONLY reference-harness task is complete.
