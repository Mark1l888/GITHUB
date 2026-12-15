# AC-11 R7 GTA Architecture Corrective Report

**Task:** HYBRID 3.0 AC-11 R7 GTA Architecture Correction
**Worktree:** `D:\ft_userdata\r4_work\r7-gta-architecture-correction-work`
**Branch:** `r7-gta-architecture-correction`
**Baseline:** R5 commit `75ac930149addd0cc388276818218d52b0e3c8af` (tree `f927990ea66ddda345e349b7f38cb3df5c8eb310`)
**R7 source commit:** `4baa81ab7d6333caeac2c3e2d51bba7e6d642f7f`
**R7 source tree:** `f6d9a9e527d33d49690d582cb2fd76c128214439`
**R7 source parent:** `75ac930149addd0cc388276818218d52b0e3c8af`
**Date:** 2026-12-15

## A. Verdict

`ARCHITECTURE_CORRECTED / OWNER_ACTION_REQUIRED`

R7 corrects all R6 defects, identifies the R5 TransactionAuthority journal (W9 is not UNKNOWN),
distinguishes the replay registry from the governance event log, classifies W10 from actual ledger
semantics, recommends Topology B (centralized GTA with transactional database), specifies a durable
intent/WAL crash-recovery protocol, addresses direct-write prevention, defines STOP/fencing and
post-claim dispatch semantics, and passes all 27 reference-model invariant and crash-point tests.

**R7 must NOT declare R5-03 fixed and must NOT declare AC-11 TECHNICAL_PASS.** R5-03 remains
`OWNER_ACTION_REQUIRED` until the owner provisions external writers and routes them through the GTA.

## B. R6 Defects

Each defect below includes the actual evidence, the correction, and remaining limitations.

### B-1: Incorrect R6 artifact inventory (R6-INV-01 through R6-INV-05)

| Defect | Actual evidence | Correction | Remaining limitation |
|---|---|---|---|
| R6-INV-01: Inventory self size/hash wrong | `R6_ARTIFACT_INVENTORY.md` claimed 3,125 bytes / `E37B515B...`; actual is 3,265 bytes / `235C6258959D7D33F8938127848840941E929C7514226821A35B82EBF404557D` | R7 inventory (`R7_ARTIFACT_INVENTORY.md`) excludes itself; self-record in report only | None |
| R6-INV-02: Entry count inconsistency | Section 2 lists 10 entries; Section 3 says "9 artifacts" | R7 inventory consistently states 16 payload documents | None |
| R6-INV-03: Declared total size mismatch | R6 declared 122,799 bytes; actual 10-entry sum is 132,874 bytes (9 docs = 129,609) | R7 total = sum of payload documents, excluding inventory | None |
| R6-INV-04: Stale self-record | Self-hash/size inside inventory is circular and stale | Non-self-referential design; no self-size/self-hash inside inventory | None |
| R6-INV-05: Missing commit/blob SHAs | Sidecar contains only ZIP SHA-256 + filename; no publication commit or blob SHAs | R7 sidecar = ZIP digest + filename only; commit/blob SHAs in report | Report's own blob SHA is self-referential (see Section J) |

ZIP verified: 46,579 bytes, SHA-256 `9FC0CF21FB269E20DCFE0E5D9B6F2CFC62C5EA201186F804DF68A00250F0CCF3`, 10 entries, all CRC and size checks passed.

### B-2: R6 misclassified W9 (TA transaction journal) as UNKNOWN

**Actual evidence:** `code/ta_coordinator.py` contains a complete `TransactionAuthority` with:
- `ta_begin`/`ta_prepare`/`ta_commit`/`ta_abort`/`status` methods
- HMAC-authenticated append-only journal (schema `ac11-transaction-journal-v1`)
- States: BEGIN/PREPARED/COMMITTED/ABORTED
- Cross-process file locking, external checkpoint verification, idempotent retry, crash recovery
- Journal high-water mark (`.journal_highwater.json`)
- Atomic write: temp + fsync + os.replace
- Invoked at runtime by `run_ac11_confirmatory.py` (production_mode=True)
- Journal path: `transaction_journal.json`; key: `transaction_journal.key`

**Correction:** W9 is AVAILABLE / PARTIALLY AVAILABLE (not UNKNOWN). The TA journal is a candidate
component of the GTA transaction store.

**Limitation:** Journal files are not provisioned on disk (owner must provision journal key + external
checkpoint for production mode).

## C. R5/R6 Source Reconciliation

### C-1: TransactionAuthority / TA journal (W9)

| Item | Finding |
|---|---|
| Source path | `code/ta_coordinator.py` (R7 worktree) and `r5-remediation-work\code\ta_coordinator.py` |
| Package membership | Listed in `PACKAGE_MODULES`; built into V16 ZIP |
| Runtime invocation | `run_ac11_confirmatory.py` lines 2817-2844: `ta_begin → ta_prepare → ta_commit` |
| Journal format | Schema `ac11-transaction-journal-v1`, HMAC-authenticated, seq-monotonic records |
| Crash recovery | `_recover_locked`: BEGIN/PREPARED → COMMITTED/ABORTED/unresolvable; recovery lease 60s |
| Rollback detection | N-07: independent `.journal_highwater.json` |
| Tests | `tests/test_r4_remediation.py`, `test_r5_adversarial.py`, `test_ta_coordinator.py`, `test_governance_race.py` |

### C-2: Replay registry (W8)

| Item | Finding |
|---|---|
| Source path | `code/d9_attestation.py` — `DurableReplayRegistry` class |
| Schema | `ac11-d9-durable-replay-registry-v2` |
| State files | `replay_registry.json`, `replay_registry.key`, `replay_registry.highwater.json` (NOT provisioned) |
| Methods | `accept_once`, `issue_context`, `consume_context`, `_commit_locked`, `mint_consumption_capability` |
| Commit order | checkpoint CAS → high-water → state (temp + fsync + os.replace) |
| Classification | PARTIALLY AVAILABLE — library present, not provisioned |

### C-3: Governance event chain (W1)

| Item | Finding |
|---|---|
| Source path | `code/ac11_governance.py` |
| Schema | `ac11-governance-event-v1` |
| Nature | Reader only — never creates/updates/deletes production governance records |
| Per-type sequences | D9, STOP, RESEARCH_STATUS, CAN_RUN_CONFIRMATORY (NOT a single global counter) |

### C-4: External checkpoint (W7)

| Item | Finding |
|---|---|
| Source path | `code/d9_attestation.py` — `ExternalCheckpoint` ABC (lines 579-657) |
| Implementation | `SyntheticExternalCheckpoint` (TEST-ONLY, in-memory, lines 660-763) |
| Production | NOT available — owner must provision |

### C-5: Broker ledger (W10)

| Item | Finding |
|---|---|
| Source path | `ac11_broker.py` — `Ledger` class |
| Schema | `ac11-stage8-redemption-ledger-v1` |
| State file | `ac11_redemption_ledger.json` (NOT created) |
| Lock | `msvcrt.locking` LK_NBLCK (Windows) / `fcntl.flock` LOCK_EX (POSIX) |
| Semantics | Single-use nonce redemption (capability ledger) — NOT a governance transaction ledger |

### C-6: STOP / Research Status (W3)

| Item | Finding |
|---|---|
| Source path | `ac11_common.py` `interpret_stop_file()` (reader only); `ac11_governance.py` `load_authoritative_state()` |
| State files | `autonomous_stop.txt` = "STOP"; `data_acquisition_stop.txt` = "STOP"; `CANDIDATE_STATUS.json` (research_status=PAUSED) |
| Writer | Owner (external, out-of-band) — no local writer |

### C-7: Experiment Gate (W11)

| Item | Finding |
|---|---|
| Source path | `gate/experiment_gate.py` — `ExperimentGate.can_run_confirmatory()` |
| Nature | Evaluation only (read-only verdict) |
| State | `CANDIDATE_STATUS.json` (owner-written) |

## D. Recommended GTA Topology

**Topology B — Centralized GTA with transactional database.**

| Aspect | Specification |
|---|---|
| Physical deployment | Single GTA service host; transactional database same host or dedicated DB host |
| GTA process identity | Dedicated `gta-service` OS service account |
| Client authentication | `writer_id` + `writer_proof` (HMAC-SHA256) verified against owner-provisioned trust |
| Authoritative storage | One transactional database (serializable isolation, WAL durability) |
| Transaction isolation | Serializable DB transactions; generation CAS inside one transaction |
| Lock/transaction scope | One DB transaction per `governance.mutate` / `governance.claim_execution` |
| External checkpoint | Owner-provisioned; CAS + lookup; accessed only through GTA service identity |
| Network failure | Fail-closed; idempotent retry with same transaction_id + digest |
| Replication/failover | Not claimed (Topology B is single-node) |
| Supported platforms | Windows Server or Linux (GTA host); Windows or POSIX (clients over network) |
| Threat model | Mitigates direct-write bypass, TOCTOU, stale generation, replay, rollback. Does NOT mitigate trusted admin who can replace GTA binary/trust material. |

**Why not Topology A:** Local `msvcrt`/`fcntl` lock cannot serialize cross-host clients or compel external writers.

**Why not Topology C:** Distributed consensus not required; Topology B is the smallest sufficient topology.

**Owner dependency:** R5-03 remains NO-GO unless the owner compels all external writers (W2, W3, W7 especially) to route through the GTA API.

## E. Commit Protocol

### Phase 1 — Prepare (durable intent)
1. Authenticate writer; 2. Acquire GTA transaction domain; 3. Read current generation;
4. Validate expected_generation; 5. Validate mutation/claim; 6. Construct canonical payload;
7. Bind transaction_id, event_id, digest, expected generation, new generation, idempotency key;
8. Persist authenticated durable PREPARED intent (WAL); 9. Commit PREPARED (WAL fsync);
10. Intent recoverable independently.

### Phase 2 — External checkpoint (idempotent CAS)
11. Idempotent CAS bound to: transaction_id, expected generation, new generation, digest;
12. Checkpoint rejects stale/conflicting transactions; 13. Timeout resolved via `lookup(txn_id)`
or idempotent retry; 14. Never interpret unknown timeout as success.

### Phase 3 — Finalize (authoritative commit)
15. Persist committed event/claim record; 16. Update generation + high-water; 17. Persist outcome;
18. Fsync durable state; 19. Produce authenticated commit receipt; 20. Only after durable commit may
protected side effects be considered committed.

### Crash points modeled (all 13)
CP-1 through CP-13 as specified in `R7_COMMIT_PROTOCOL.md`. Recovery never guesses, never reduces
generation, never discards successful CAS, never reuses txn_id with different digest, never accepts
replay token twice.

## F. Direct-Write and STOP Security

### Direct-write prevention
- GTA is sole authoritative source; legacy files are projections or inputs
- NTFS ACL / POSIX mode 0600 on database and trust material; `gta-service` only writer
- `_check_no_symlink_or_junction` on all GTA paths; path resolution from `__file__`
- Atomic temp+fsync+os.replace for projections
- Direct-write detection before every protected claim (governance_head_hash validation)
- Honest limitation: no resistance against trusted admin who can replace GTA binary/trust material

### 10 adversarial tests
All specified in `R7_THREAT_MODEL.md` (tests 1-10).

### STOP/fencing semantics
Lifecycle: `CONTEXT_ISSUED → CLAIM_PENDING → CLAIM_COMMITTED → SIDE_EFFECT_ADMITTED → COMPLETED`

| STOP timing | Semantics |
|---|---|
| Before claim | Claim fails (CLAIM_STALE_GENERATION / CLAIM_GOVERNANCE_BLOCKED) |
| During pending claim | Claim fails; STOP wins generation race |
| After claim, before dispatch | Dispatch fenced; executor verifies generation + fencing token |
| After dispatch | Not reversible (honest limitation) |
| During multi-step execution | Remaining steps blocked; admitted steps not reversed |
| Process restart | Claim re-validated against current generation + STOP |

Claim receipt binds: transaction_id, claim_id, governance generation, governance head digest,
replay-token digest, execution context digest, issuance digest, expiration, fencing token.

## G. Reference-Model Tests

**Command:** `py R7_REFERENCE_MODEL_TESTS.py`

**Environment:** Windows, Python 3.12.10, synthetic state and keys only. No production credentials,
no production governance files, no confirmatory validation.

**Results:** 27 passed, 0 failed, 0 error, 27 total.

| Category | Count | Result |
|---|---|---|
| Invariants (1-14) | 14 | All PASS |
| Crash points (CP-1 to CP-13) | 13 | All PASS |
| Total | 27 | All PASS |

**Raw log:** `R7_RAW_TEST_LOG.txt`
**Structured results:** `R7_TEST_RESULTS.json`
**Reference model:** `R7_REFERENCE_MODEL.py`
**Test driver:** `R7_REFERENCE_MODEL_TESTS.py`

**Limitations:** Single-process model; synthetic in-memory checkpoint; design consistency only;
not production deployment evidence.

## H. Owner Actions

| # | Action | Required by | Gate |
|---|---|---|---|
| 1 | Approve GTA architecture (Topology B) | System owner | G1 |
| 2 | Deploy GTA service + transactional database | Infrastructure owner | G4 |
| 3 | Provision `governance.key` (HMAC) | Security owner | G3 |
| 4 | Provision external checkpoint service (W7) | Owner / external provider | G3/G4 |
| 5 | Provision checkpoint fingerprint | Security owner | G3 |
| 6 | Provision replay registry HMAC key + state (W8) | Security owner | G3 |
| 7 | Provision reviewer trust mapping + pin (W5) | Owner | G3 |
| 8 | Provision owner authorization pin | Owner | G3 |
| 9 | Route W2 (owner authorization) through GTA | Owner | G5 |
| 10 | Route W3 (STOP + Research Status) through GTA | Owner | G5 |
| 11 | Approve VALID_LOCK via GTA (W4) | Owner | G5 |
| 12 | Accept D9 reviewer trust (W6) | Reviewer + Owner | G5 |
| 13 | Enforce no-direct-write ban | Operations owner | G5 |
| 14 | Migrate legacy consumers to GTA projections/API | Writer owners | G5 |

**What remains impossible without owner cooperation:** If external owners cannot route all writers
through the central GTA service, R5-03 remains NO-GO.

## I. Governance

All six absolute boundary controls remain unchanged (verified read-only; none modified):

| Control | Required | Before R7 | After R7 |
|---|---|---|---|
| STOP | ACTIVE | ACTIVE | ACTIVE |
| VALID_LOCK | UNSIGNED | UNSIGNED | UNSIGNED |
| owner_approval | false | false | false |
| can_run_confirmatory | NOT ALLOW | NOT ALLOW | NOT ALLOW |
| Research Status | PAUSED | PAUSED | PAUSED |
| Protected Holdout | CLOSED | CLOSED | CLOSED |
| D9 | PENDING | PENDING | PENDING |

No production governance state or protocol was changed. No official confirmatory validation was
executed. No production keys, credentials, or seeds were accessed.

## J. Evidence Package and GitHub Publication

### Deliverables

| File | Path |
|---|---|
| R7 corrective package ZIP | `AC11_R7_GTA_ARCHITECTURE_CORRECTIVE_PACKAGE.zip` |
| ZIP sidecar | `AC11_R7_GTA_ARCHITECTURE_CORRECTIVE_PACKAGE.zip.sha256` |
| R7 corrective report | `AC11_R7_GTA_ARCHITECTURE_CORRECTIVE_REPORT.md` |

### ZIP contents (16 payload documents)

1. `R7_R6_SOURCE_RECONCILIATION.md`
2. `R7_R5_TA_JOURNAL_TRACE.md`
3. `R7_W1_W11_INVENTORY.md`
4. `R7_ARCHITECTURE.md`
5. `R7_COMMIT_PROTOCOL.md`
6. `R7_THREAT_MODEL.md`
7. `R7_STOP_FENCING.md`
8. `R7_API_SCHEMAS.md`
9. `R7_OWNER_CONTRACT.md`
10. `R7_OWNER_DECISION_MEMO.md`
11. `R7_GOVERNANCE_UNCHANGED.md`
12. `R7_ARTIFACT_INVENTORY.md`
13. `R7_REFERENCE_MODEL.py`
14. `R7_REFERENCE_MODEL_TESTS.py`
15. `R7_RAW_TEST_LOG.txt`
16. `R7_TEST_RESULTS.json`

### Inventory self-exclusion

`R7_ARTIFACT_INVENTORY.md` lists the 16 payload documents above and explicitly excludes itself.
The inventory's own size and SHA-256 are recorded here, not inside the inventory:

| Field | Value |
|---|---|
| Inventory file | `R7_ARTIFACT_INVENTORY.md` |
| Inventory size | 5,638 bytes |
| Inventory SHA-256 | `B4D52D2DCD87048087A94D853478C3286D65C3CD6DBD3011E55A73654F17BB0D` |

No guessed self-hash or stale self-size appears inside the inventory.

### Publication (TO BE FILLED AFTER GITHUB PUBLICATION)

| Field | Value |
|---|---|
| Target repository | `https://github.com/Mark1l888/GITHUB` |
| Target branch | `main` |
| Target directory | Repository root |
| Publication commit SHA | `aab02fc25bcc625378df291ee497af618f551118` |
| Publication commit parent | `f30571433cb8300c55f3703d11683b7cc3c8139f` |
| ZIP blob SHA | `c9a285e41d63de6aebda355497fb3b0dbf0ad4c5` |
| Sidecar blob SHA | `1706027e10fc83867641277631eac2cf93a647e3` |
| Report blob SHA | `7ffa358d0aa9a6951609fdfd6970af97f5bad632` |
| ZIP byte size | 63,680 |
| ZIP SHA-256 | `EEDE07D38A84B6F3FB8E6B0602AABEDDC2F8C6AEA238E588BB3DD22C32CD7669` |
| Files added | Exactly 3 |
| Existing files modified | 0 |
| Existing files deleted | 0 |

### Direct GitHub links (TO BE FILLED)

- ZIP: https://github.com/Mark1l888/GITHUB/blob/main/AC11_R7_GTA_ARCHITECTURE_CORRECTIVE_PACKAGE.zip
- Sidecar: https://github.com/Mark1l888/GITHUB/blob/main/AC11_R7_GTA_ARCHITECTURE_CORRECTIVE_PACKAGE.zip.sha256
- Report: https://github.com/Mark1l888/GITHUB/blob/main/AC11_R7_GTA_ARCHITECTURE_CORRECTIVE_REPORT.md

### Post-publication verification (COMPLETED)

Verified directly against GitHub `main` (commit `aab02fc25bcc625378df291ee497af618f551118`):
- Exact three file names on `main` ✓
- ZIP byte size: 63,680 ✓
- Downloaded ZIP SHA-256: matches local `EEDE07D3...` ✓
- Sidecar contents match ✓
- Report SHA-256: matches local ✓
- All three Git blob SHAs recorded ✓
- Publication commit SHA and parent recorded ✓
- Exactly three files added, zero modified, zero deleted ✓
- Current `main` contains the publication commit ✓

**Note:** The publication commit SHA and blob SHAs are recorded in this report, NOT in the ZIP
inventory or sidecar. The sidecar contains only the ZIP digest and filename.

## K. Source References

- `code/ta_coordinator.py` — R5 TransactionAuthority (W9)
- `code/d9_attestation.py` — DurableReplayRegistry (W8), ExternalCheckpoint (W7), reviewer trust (W5)
- `code/ac11_broker.py` — Ledger capability/redemption ledger (W10)
- `code/ac11_governance.py` — Governance event chain reader (W1)
- `code/ac11_release_lock.py` — Release lock verifier (W4)
- `gate/experiment_gate.py` — Experiment Gate (W11)
- `run_ac11_confirmatory.py` — Runtime TA invocation (production_mode=True)
- R6 documents: `R6_WRITER_INVENTORY_W1-W11.md`, `R6_SERIALIZATION_ARCHITECTURE.md`,
  `R6_INTEGRATION_CONTRACT.md`, `R6_TEST_MATRIX.md`, `R6_OWNER_DECISION_MEMO.md`,
  `R6_ROOT_CAUSE_R5-03.md`, `R6_BASELINE_PROVENANCE.md`, `R6_ARTIFACT_INVENTORY.md`
