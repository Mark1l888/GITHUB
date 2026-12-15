# AC11 R8.2 GTA Fencing, Recovery and Outbox Verification Report

**Task:** HYBRID 3.0 AC-11 R8.2 — Targeted Fencing, Recovery and Outbox Verification
**Date:** 2026-12-15
**Repository:** `https://github.com/Mark1l888/GITHUB`
**Branch:** `main` (working copy: detached worktree at `9ab2f15`, the R8.1/P2 state)
**Implementation:** `R8_2_REFERENCE_IMPLEMENTATION.py` (TEST-ONLY)
**Test suite:** `R8_2_TEST_SUITE.py` (TEST-ONLY, 71 scenarios)

---

## A. Final verdict

**`R8_2_REFERENCE_HARNESS_VERIFIED / OWNER_ACTION_REQUIRED`**

All required local corrections and tests pass. The corrected TEST-ONLY reference harness
implements real provider-side fencing, lease expiry at every authority boundary, genuine
recovery ownership takeover with fencing-epoch advancement, fail-closed behavior for unknown
checkpoint outcomes, commit finalization that binds complete state (no generic `force=True`
bypass), and a real STOP/receiver-acceptance linearization with durable receiver-side
idempotency. The corrected suite passes 70 of 70 executable scenarios; 0 failed, 0 blocked;
1 scenario (S24) is explicitly NOT TESTED / OWNER_ACTION_REQUIRED.

The remaining work is owner provisioning, PostgreSQL deployment, actual W7/provider
integration, external writer migration, downstream receiver integration, cross-host
validation, and formal authorization — all OWNER_ACTION_REQUIRED and outside this TEST-ONLY
scope. No R8.3 or R9 redesign cycle is initiated.

---

## B. Corrections actually completed

| # | Correction | Source | Regression test |
|---|---|---|---|
| R8.2-01 | Provider-side fencing is a real rejection rule. Removed the no-op `pass` fencing check; the checkpoint root carries a durable `fencing_epoch` validated at the CAS linearization point under the exclusive lock; stale epoch rejected by the provider even after a prior DB ownership check; recovery advances fencing before DB owner transfer; deterministic barrier drives the exact TOC/TOU interleaving. | `R8_2_REFERENCE_IMPLEMENTATION.py` `SyntheticCheckpointService.cas()`, `advance_fencing_epoch()`; `GTAStore.prepare()`, `checkpoint_cas()` | `R8.2-01 Stale fencing rejected after takeover`, `R8.2-01 TOC/TOU short-TTL`, `R8.2-01 Old owner cannot CAS/commit after takeover`; T1, T2, T7 |
| R8.2-02 | Lease expiry enforced at CAS, commit, abort, and renewal boundaries inside the `BEGIN IMMEDIATE` transaction; UTC ISO-8601 expiry comparison; expired lease cannot be renewed; renewal and takeover serialize at the durable transaction boundary. | `GTAStore.checkpoint_cas()`, `commit()`, `abort()`, `renew_lease()` | `R8.2-02 CAS after lease expiry before recovery`; `R8.2-02 Commit after lease expiry before recovery`; `R8.2-02 Renewal at/after lease expiry`; `R8.2-02 Renewal wins before takeover`; `R8.2-02 Recovery takeover wins first`; T10–T12 |
| R8.2-03 | Genuine atomic recovery takeover: unique recovery owner identity, fencing epoch incremented monotonically and durably (provider first, then DB), reservation/intent updated consistently; COMMITTED receipt never converted to ABORTED; crash-resumable without duplicate external CAS; **specific defect fixed** — unavailable/ambiguous checkpoint leaves the reservation blocking and does NOT mark EXPIRED / free the generation. | `GTAStore.recover()`, `_recovery_finalize_committed()` | `R8.2-03 Expired lease + COMMITTED recovery takeover`; `R8.2-03 Expired lease + NOT_FOUND safe abort`; `R8.2-03 checkpoint unavailable blocked`; `R8.2-03 ambiguous lookup blocked`; `R8.2-03 Old owner all operations rejected`; `R8.2-03 Recovery crash after takeover`; `R8.2-03 Recovery crash after receipt before finalize`; T13–T20 |
| R8.2-04 | Commit finalization binds complete state (intent/reservation status, owner, fencing epoch, lease, txn ID, digest, generation, receipt); `transaction_outcomes` and `checkpoint_receipts` recorded; no generic `force=True` bypass — recovery uses an explicit narrowly-scoped `_recovery_finalize_committed()` authority. | `GTAStore.commit()`, `_recovery_finalize_committed()` | `R8.2-04 Commit binds complete state`; `R8.2-04 No generic force bypass`; T8, T15 |
| R8.2-05 | STOP/receiver acceptance linearization at the durable idempotency ledger insert; `receiver_idempotency` table with UNIQUE(idempotency_key); receiver independently validates fencing/STOP/governance at acceptance; exactly one accepted action for two concurrent gateway workers; receiver outage leaves outbox ADMITTED/retryable; accepted action not cancelled by STOP. | `GTAStore.action_gateway()`, `_synthetic_receiver()`, `receiver_idempotency` table | `R8.2-05 Concurrent gateway exactly one accepted`; `R8.2-05 Duplicate retry returns original receipt`; `R8.2-05 Stale fencing rejected at receiver`; `R8.2-05 Receiver outage and safe retry`; `R8.2-05 STOP before authorization`; `R8.2-05 STOP after acceptance not cancelled`; T28, T29, T54–T58 |
| R8.2-06 | Test suite repaired: T1 (prepare serialization), T2 (idempotent replay + complete receipt), T6 (actual recovery worker, exact receipt, exactly-once), T7 (valid owner authority), T23/T27/T54/T55/T57 names corrected, T30/T31/S22/S23 use authorized owner, S24 marked NOT TESTED / OWNER_ACTION_REQUIRED. | `R8_2_TEST_SUITE.py` | All repaired scenarios; S24 = NOT TESTED |

---

## C. Behavior of every required adversarial interleaving (R8.2-07)

1. **Old owner passes local validation; recovery takes over; old owner resumes before provider CAS** — `R8.2-01 TOC/TOU short-TTL` (PASS). File barrier pauses `checkpoint_cas()` after the DB ownership commit and before the provider CAS; recovery takes over (fencing advanced); the resumed old owner presents a stale epoch and the provider rejects it with `FENCING_STALE_EPOCH`; no generation advance or committed record from the old owner; recovery completes under its new authority.
2. **Lease renewal races with recovery takeover** — `R8.2-02 Renewal wins before takeover` / `R8.2-02 Recovery takeover wins first` (PASS). Renewal before the recovery linearization prevents takeover; takeover after expiry wins; old owner's renewal rejected after takeover.
3. **Expired owner attempts commit before recovery starts** — `R8.2-02 Commit after lease expiry before recovery` (PASS). Rejected with `LeaseExpiredError`; no commit.
4. **STOP races with claim commit using a genuinely authorized owner** — T30, S22 (PASS). Commit passes `--owner-id` matching the prepared reservation; exactly one consistent outcome (commit won or STOP won, not both).
5. **STOP races with downstream receiver acceptance** — `R8.2-05 STOP before authorization` (PASS). STOP set before gateway; delivery rejected, outbox remains ADMITTED.
6. **Two gateway workers deliver the same outbox record simultaneously** — `R8.2-05 Concurrent gateway exactly one accepted`, T55 (PASS). Simultaneous `run_impl_bg` gateway workers; exactly one accepted action via the durable idempotency ledger.
7. **Recovery crashes immediately after durably acquiring ownership** — `R8.2-03 Recovery crash after takeover, second worker resumes` (PASS). `crash_at="after_recovery_ownership"`; second worker resumes safely.
8. **Recovery crashes after checkpoint receipt validation but before local reconciliation** — `R8.2-03 Recovery crash after receipt before finalize` (PASS). `crash_at="cas_after_commit_before_response"` then `crash_at="after_resolving_committed"`; second worker completes without another external CAS.
9. **Checkpoint lookup becomes unavailable while a lease is expired** — `R8.2-03 checkpoint unavailable blocked` (PASS). Reservation remains blocking; generation not freed.
10. **Provider CAS commits durably but its response is lost** — T5, T40, T6 (PASS). `crash_at="cas_after_commit_before_response"`; durable commit survives; recovery reconciles exactly once.
11. **Receiver accepts an action durably but the gateway response is lost** — `R8.2-05 Duplicate retry returns original receipt` (PASS). Idempotent replay returns the original receipt without repeating the effect.

Crash injection occurs at actual durable boundaries (lock, read, write, fsync, replace, commit, response), never after a function has returned.

---

## D. Tests run and accounting

**Test command:**
```
py R8_2_TEST_SUITE.py
```
with `R8_GTA_DIR` set to a fresh temporary directory per scenario. Each scenario runs CLI
commands as separate OS processes against a shared durable SQLite database + synthetic
checkpoint file.

**Environment:**
- Platform: Windows (nt)
- Python: 3.12.10
- Separate OS processes: Yes
- Synthetic state/checkpoint: Yes
- Production credentials used: No

**Results: 70 passed, 0 failed, 0 blocked, 1 not tested, 71 total**

| Category | Count |
|---|---|
| PASS | 70 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT TESTED | 1 |
| Total | 71 |

The 1 NOT TESTED scenario is **S24** (direct legacy-state modification): the R8.2
implementation does not read `governance_projection.json`, so writing it proves nothing.
Direct legacy-writer protection requires an owner-provisioned external governance writer
and a genuine synthetic projection/admission path actually read and integrity-validated by
the implementation. It is marked NOT TESTED / OWNER_ACTION_REQUIRED and no claim is made
that S24 proves direct-write protection.

**No scenario is marked PASS unless** valid authority was established, the target code path
was reached, the required interleaving occurred, and durable state was inspected. There are
no unexplained failures. All scenario names describe actual operations executed with
durable-state inspection.

Raw log: `r82_raw_test_log.txt` (in package). Structured results: `r82_test_results.json`
(in package), including a test-to-requirement coverage matrix.

---

## E. Unresolved defects / evidence limitations

None of the required R8.2 corrections are unresolved. The following limitations are explicit
and NOT concealed:

1. **Platform:** Testing executed on Windows (nt) only. Linux was not available in this
   development setup, so cross-platform verification is NOT claimed (permitted: "Run on a
   Linux environment as well only if one is already available...").
2. **Synthetic model:** Provider-side fencing, recovery takeover, and receiver idempotency
   are verified against the TEST-ONLY synthetic checkpoint/receiver, not against a real W7
   provider or external executor. SQLite/file-backed services are not proof of PostgreSQL,
   an external W7 provider, or production cross-host behavior.
3. **S24:** Direct legacy-writer protection is NOT TESTED / OWNER_ACTION_REQUIRED.

---

## F. Distinction: TEST-ONLY reference vs production readiness

This is a TEST-ONLY reference harness. It uses synthetic state, synthetic keys, an isolated
temporary SQLite database, and synthetic checkpoint/receiver services. It is NOT a
production implementation and must never be connected to production credentials, governance
files, or checkpoint services. Passing these tests does NOT establish production readiness.
Production readiness requires the owner-only dependencies in section G.

---

## G. Governance and production-boundary confirmation

R8.2 made no production changes. Production control state was not accessed or
independently re-verified during R8.2.

| Control | Required state | R8.2 action |
|---|---|---|
| STOP | ACTIVE | Unchanged; not accessed |
| VALID_LOCK | UNSIGNED | Unchanged; not accessed |
| owner_approval | false | Unchanged; not accessed |
| can_run_confirmatory | NOT ALLOW | Unchanged; not accessed |
| Research Status | PAUSED | Unchanged; not accessed |
| Protected Holdout | CLOSED | Unchanged; not accessed |
| D9 | PENDING | Unchanged; not accessed |

All seven protected controls remain in their required states. No production governance
files, keys, credentials, or external writers were accessed or modified.

---

## H. Owner-only dependencies still outstanding

1. PostgreSQL deployment (production GTA behavior not proven by SQLite).
2. W7 checkpoint service (actual external provider).
3. External governance writers / writer migration (W2/W3/W7); owner identity & trust.
4. Production keys and identities (HMAC, signing keys, trust anchors).
5. Downstream receiver/executor integration.
6. Cross-host deployment validation.
7. Confirmatory validation (`can_run_confirmatory = NOT ALLOW`; not executed).

These are documented as `OWNER_ACTION_REQUIRED`; no owner approval is simulated.

---

## I. R8.1 publication metadata discrepancy (recorded, not repaired)

The published R8.1 report contains stale publication metadata: it states P2 was not needed
and identifies P1 (`c4996b0...`) as current HEAD. The actual current `main` at the
independent review is `9ab2f15d0689496c98cacb906c537963d0d9876e` (P2 report-only). The
actual current report blob SHA is `2b7e12a2694c57e9f1a88c5dfd1472c1a95fac3f`, while the R8.1
report text states `2a3cbe7b7bce0d0f83ef4889c4608787ac6f28f2`.

This discrepancy is recorded in the R8.2 report. The R8.1 artifacts were NOT repaired or
rewritten (per the R8.2 mandate to preserve all pre-existing R8/R8.1 deliverables).

R8.1 publication facts:
- Published R8.1 ZIP: 49,829 bytes, SHA-256
  `9EC1067A97A4C4AD9066D61EB564F84758743A7190C57D556802349AC9B7C23E`, 10 entries
  (all CRC-32 and uncompressed sizes independently validated).
- R8.1 ZIP Git blob SHA: `687bdce5c26e1fbad4c1b25de8da06495b41f473`.
- R8.1 sidecar Git blob SHA: `f7ddbb5b03ac3430c91a773e3e3e61e25fcfb042`.
- P1: `c4996b098eacfad0a4113c5cbf4c5fe073487bd8` (parent `e6a7fbe7e6b82c0309c49db3f86596d9aadae810`).
- P2 report-only: `9ab2f15d0689496c98cacb906c537963d0d9876e`.

---

## J. R8.2 artifact verification

| Field | Value |
|---|---|
| ZIP filename | `AC11_R8_2_GTA_FENCING_RECOVERY_OUTBOX_VERIFICATION_PACKAGE.zip` |
| ZIP byte size | 70,314 bytes |
| ZIP SHA-256 | `ACAF7725C0BC73B929939274962D06F86AA000C7345CBCB672E4FF11D598C49E` |
| ZIP SHA-256 (cross-check, PowerShell Get-FileHash) | `ACAF7725C0BC73B929939274962D06F86AA000C7345CBCB672E4FF11D598C49E` |
| Sidecar filename | `...PACKAGE.zip.sha256` |
| Sidecar content | `ACAF7725C0BC73B929939274962D06F86AA000C7345CBCB672E4FF11D598C49E` |
| Sidecar == ZIP SHA-256 | MATCH |
| ZIP entry count | 12 (11 payload documents + artifact inventory) |
| ZIP CRC-32 / uncompressed size | All entries independently verified (match) |
| ZIP Git blob SHA | `859ad7d4e18f17bf8e6d209a3e268d9be9f27f31` |
| Sidecar Git blob SHA | `d01f045c4d4cfa3c47c426d08edb2ef26601a1ce` |

The ZIP contains no production secrets, real credentials, official seeds, private keys, or
production data.

---

## K. Publication

P1 commit SHA: `8a8935751717befcb71c5f27306f3fbb41d603a7`
P1 parent: `9ab2f15d0689496c98cacb906c537963d0d9876e` (current `main` at review, the R8.1 P2 state)
P2: report-only commit (this commit) updating the report with the actual P1 SHA and
final publication metadata; P2 parent = P1. P2 modifies only the R8.2 report.
Current `main` HEAD: to be verified after push against remote `main`.

**Direct URLs (after publication):**
- `https://github.com/Mark1l888/GITHUB/blob/main/AC11_R8_2_GTA_FENCING_RECOVERY_OUTBOX_VERIFICATION_PACKAGE.zip`
- `https://github.com/Mark1l888/GITHUB/blob/main/AC11_R8_2_GTA_FENCING_RECOVERY_OUTBOX_VERIFICATION_PACKAGE.zip.sha256`
- `https://github.com/Mark1l888/GITHUB/blob/main/AC11_R8_2_GTA_FENCING_RECOVERY_OUTBOX_VERIFICATION_REPORT.md`

The report's own final Git blob SHA is intentionally NOT included in this report (no
circular self-reference).

---

## L. Local completion decision

**LOCAL WORK IS COMPLETE.**

All R8.2 correction areas (R8.2-01 through R8.2-06) have been implemented, reproduced from
the R8.1 source, corrected, and tested. The corrected TEST-ONLY reference harness
demonstrates the properties claimed: real provider-side fencing, lease expiry at every
authority boundary, genuine recovery takeover, fail-closed unknown-checkpoint handling,
complete-state commit finalization without a force bypass, and a real STOP/receiver
linearization with durable idempotency.

The suite result is 70 passed, 0 failed, 0 blocked, 1 not tested (S24 =
OWNER_ACTION_REQUIRED). All required adversarial interleavings pass with deterministic
barriers and crash injection at durable boundaries.

The remaining items are owner-only (PostgreSQL, W7 provider, external writer migration,
production keys/identities, downstream receiver, cross-host validation, confirmatory
authorization). No further local redesign work is initiated; no R8.3 or R9 cycle.
