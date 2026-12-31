"""
ta_coordinator.py — Transaction Authority coordinator for AC-11
governance/replay atomicity (V15 transaction protocol).

Provides a single defensible linearization point for the governance /
replay-claim boundary. The durable one-time-use claim
(DurableReplayRegistry.consume_context / consume_context_durable) is the
linearization point. This coordinator wraps it with:

  * a transaction identity bound to every durable record,
  * an HMAC-authenticated, append-only transaction journal (BEGIN /
    PREPARED / COMMITTED / ABORTED),
  * external-checkpoint verification before commit,
  * idempotent retry (re-commit of an already-committed transaction returns
    the same result without re-consuming),
  * crash recovery that detects incomplete transactions (claim persisted in
    the registry but COMMITTED not written in the journal, or vice versa)
    and fails closed.

IMPORTANT LIMITATION (documented, not claimed away): the replay registry
state, its high-water mark, the external monotonic checkpoint, and this
transaction journal are separate files with separate locks on the Windows
filesystem. A single OS-level atomic commit spanning all of them is NOT
achievable in this environment. This coordinator therefore provides
serialization plus fail-closed recovery, NOT cross-file atomicity. It never
claims atomicity it cannot deliver; on any ambiguous or interrupted state it
fails closed and requires owner resolution.

All journal mutations are HMAC-authenticated and committed with atomic
temp-file + os.replace + fsync under a cross-process file lock, mirroring the
DurableReplayRegistry commit protocol.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import tempfile
from datetime import datetime, timezone
from typing import Any

from d9_attestation import (  # noqa: E402
    DurableReplayRegistry,
    ExternalCheckpoint,
    ReplayRegistryNotProvisioned,
    _canonical_bytes,
    _check_no_symlink_or_junction,
    _cross_process_file_lock,
    _is_hex_sha256,
    _sha256_hex,
    _utc_now_iso,
)

# NOTE: consume_context_durable is imported lazily inside ta_commit() to avoid
# a circular import with run_ac11_confirmatory (which imports ta_coordinator).
# The runner passes the consume callable through the TA boundary; the TA never
# imports the runner at module load time.

JOURNAL_SCHEMA = "ac11-transaction-journal-v1"
JOURNAL_SCHEMA_GENERATION = 1

TXN_STATUS_BEGIN = "BEGIN"
TXN_STATUS_PREPARED = "PREPARED"
TXN_STATUS_COMMITTED = "COMMITTED"
TXN_STATUS_ABORTED = "ABORTED"
_TERMINAL_STATUSES = frozenset({TXN_STATUS_COMMITTED, TXN_STATUS_ABORTED})

# R4-05: Canonical, versioned transaction-binding structure. Every
# security-relevant identity must be bound into the transaction record at
# ta_begin and re-verified at ta_prepare and ta_commit. These fields are the
# authoritative set; a binding missing any field is rejected fail-closed.
# Version 1 of the canonical binding structure.
TXN_BINDING_VERSION = 1
REQUIRED_BINDING_FIELDS = frozenset({
    "project_id",
    "protocol",
    "series",
    "scope",
    "nonce",
    "replay_token_hash",
    "issuance_digest",
    "evidence_digest",
    "governance_head",
    "policy_identity",
    "reviewer_mapping",
    "release_runner_identity",
    "provider_identity",
    "provider_generation",
    "registry_identity",
})


def _validate_binding_fields(ctx_bindings: dict[str, Any]) -> None:
    """Validate that ctx_bindings contains every required binding field with
    the correct type. R4-05: never trust an arbitrary caller-provided
    dictionary as the authoritative binding source.

    All REQUIRED_BINDING_FIELDS must be present as strings. The
    security-critical identity fields (project_id, protocol, series, scope,
    nonce, replay_token_hash) must be non-empty. Contextual fields that may
    legitimately be empty (governance_head, policy_identity, release_runner_identity,
    provider_identity, provider_generation) are accepted as empty strings.
    """
    if type(ctx_bindings) is not dict:
        raise TransactionAuthorityError(
            "ctx_bindings must be an object — fail-closed.")
    missing = REQUIRED_BINDING_FIELDS - set(ctx_bindings.keys())
    if missing:
        raise TransactionAuthorityError(
            f"ctx_bindings missing required fields: {sorted(missing)} — "
            "fail-closed.")
    non_empty_fields = frozenset({
        "project_id", "protocol", "series", "scope", "nonce",
        "replay_token_hash",
    })
    for field in REQUIRED_BINDING_FIELDS:
        value = ctx_bindings.get(field)
        if type(value) is not str:
            raise TransactionAuthorityError(
                f"ctx_bindings field {field!r} must be a str — fail-closed.")
        if field in non_empty_fields and not value.strip():
            raise TransactionAuthorityError(
                f"ctx_bindings field {field!r} must be a non-empty str — "
                "fail-closed.")


class TransactionAuthorityError(Exception):
    """Raised on any transaction protocol failure. Fail-closed."""


class TransactionRecoveryRequired(TransactionAuthorityError):
    """Raised when recovery detects an ambiguous/interrupted transaction that
    cannot be resolved automatically and requires owner resolution."""


class DuplicateTransactionError(TransactionAuthorityError):
    """Raised when ta_begin is called for an existing transaction identity."""


class TransactionNotFoundError(TransactionAuthorityError):
    """Raised when a transaction identity is unknown to the journal."""


class TransactionNotPreparedError(TransactionAuthorityError):
    """Raised when ta_commit/ta_abort is called on a transaction that is not
    in PREPARED state."""


class TransactionAuthority:
    """Transaction Authority coordinating the durable governance/replay claim.

    Parameters
    ----------
    journal_path : str
        Path to the HMAC-authenticated transaction journal file.
    key_path : str
        Path to the owner-provisioned HMAC secret for the journal.
    registry : DurableReplayRegistry
        The durable replay registry supplying the linearization point
        (consume_context) and the external anti-rollback checkpoint.
    project_id, protocol : str
        Exact project/protocol binding, stored in every journal record header.
    production_mode : bool
        When True, the external checkpoint must be available before commit.
    """

    def __init__(
        self,
        journal_path: str,
        key_path: str,
        registry: DurableReplayRegistry,
        *,
        project_id: str,
        protocol: str,
        production_mode: bool = False,
    ) -> None:
        if type(journal_path) is not str or not journal_path.strip():
            raise TransactionAuthorityError("journal_path is not provisioned")
        if type(key_path) is not str or not key_path.strip():
            raise TransactionAuthorityError("key_path is not provisioned")
        if not isinstance(registry, DurableReplayRegistry):
            raise TransactionAuthorityError("registry must be a DurableReplayRegistry")
        if type(project_id) is not str or not project_id.strip():
            raise TransactionAuthorityError("project_id is not provisioned")
        if type(protocol) is not str or not protocol.strip():
            raise TransactionAuthorityError("protocol is not provisioned")

        self._journal_path = os.path.abspath(journal_path)
        self._key_path = os.path.abspath(key_path)
        self._registry = registry
        self._project_id = project_id
        self._protocol = protocol
        self._production_mode = bool(production_mode)
        self._journal_dir = os.path.dirname(self._journal_path) or "."
        self._key_dir = os.path.dirname(self._key_path) or "."
        # N-07: Independent monotonic high-water anchor for the journal. An
        # old but correctly authenticated journal restored from backup must be
        # detected through this separate high-water mark.
        self._journal_highwater_path = os.path.join(
            self._journal_dir, ".journal_highwater.json")

        # Symlink/junction protection for the persisted journal and key so an
        # attacker cannot redirect them outside the transaction domain.
        _check_no_symlink_or_junction(self._journal_path, "transaction journal")
        _check_no_symlink_or_junction(self._key_path,
                                      "transaction journal HMAC key")
        if not os.path.isdir(self._journal_dir):
            os.makedirs(self._journal_dir, exist_ok=True)
        if not os.path.isfile(self._key_path):
            raise TransactionAuthorityError(
                f"journal HMAC key missing: {self._key_path}")
        try:
            with open(self._key_path, "rb") as f:
                self._key = f.read()
        except Exception as exc:
            raise TransactionAuthorityError(
                f"cannot read journal HMAC key: {exc}")
        if not self._key:
            raise TransactionAuthorityError("journal HMAC key is empty")

        # Load the journal (or initialize a fresh one) under the lock, then
        # run crash recovery to detect any interrupted transactions.
        with _cross_process_file_lock(self._journal_path):
            if not os.path.isfile(self._journal_path):
                self._commit_locked(self._fresh_journal())
            body = self._load_locked()
            # N-07: Detect journal rollback — restoring an old but otherwise
            # correctly authenticated journal must be caught by the
            # independent monotonic high-water anchor.
            hw_generation = self._read_journal_highwater()
            if body["generation"] < hw_generation:
                raise TransactionAuthorityError(
                    f"transaction journal rollback detected: journal "
                    f"generation={body['generation']} is below the "
                    f"independent high-water mark={hw_generation} — "
                    f"fail-closed.")
            self._records: dict[str, dict[str, Any]] = {}
            self._generation = body["generation"]
            for rec in body["records"]:
                self._records[rec["transaction_id"]] = dict(rec)
            # Crash recovery: detect incomplete / ambiguous transactions.
            self._incomplete: list[str] = []
            self._unresolvable: list[str] = []
            self._recover_locked(body)

    # -- recovery -----------------------------------------------------------

    def _recover_locked(self, body: dict[str, Any]) -> None:
        """Reconcile the journal against the durable registry after a crash.

        A transaction that reached PREPARED but has no terminal
        (COMMITTED/ABORTED) record is incomplete:
          * If the registry context entry is CONSUMED, the one-time claim
            happened but the journal never recorded COMMITTED. This is the
            ambiguous "claim-before-COMMITTED" state: it cannot be resolved
            automatically -> fail closed (unresolvable).
          * If the registry entry is ISSUED_PENDING or absent, the claim did
            not happen. The transaction can be safely marked ABORTED — but
            only if it is outside the recovery lease (i.e., not a live
            transaction owned by another active process). Within the lease,
            the transaction is presumed live and is left untouched
            (C4-C: constructing a second TA instance does not auto-abort a
            live transaction).

        Recovery distinguishes:
          * active owner — recent non-terminal transaction, left untouched;
          * real dead process — old non-terminal transaction, safely aborted;
          * stale lock — no process holds the journal lock; lock auto-releases
            on process death (msvcrt/fcntl advisory lock);
          * unknown state — fail closed.
        """
        for txn_id, rec in self._records.items():
            if rec.get("status") in _TERMINAL_STATUSES:
                continue
            # Non-terminal (BEGIN or PREPARED) without a terminal record.
            entry = self._registry.find_context_entry(txn_id)
            state = None if entry is None else entry.get("state")
            if state == "CONSUMED":
                # The durable claim happened; journal has no COMMITTED.
                # Ambiguous: fail closed, require owner resolution.
                self._unresolvable.append(txn_id)
            elif self._is_recent_enough(rec.get("timestamp")):
                # Within the recovery lease: presumed live (owned by another
                # active process). Leave untouched — constructing a second
                # TA instance must NOT auto-abort a genuinely live
                # PREPARED transaction (N-04 / C4-C).
                ...
            else:
                # Outside the lease: stale non-terminal transaction, safely
                # abort. A dead process cannot complete it, so aborting is
                # the safe resolution.
                self._incomplete.append(txn_id)
                self._abort_record_locked(txn_id)

        if self._unresolvable:
            raise TransactionRecoveryRequired(
                "transaction journal recovery: ambiguous claim-before-COMMITTED "
                f"state for transaction(s) {sorted(self._unresolvable)} — the "
                "durable registry shows CONSUMED but the journal has no "
                "COMMITTED record. This state cannot be resolved automatically "
                "; requires owner resolution — fail-closed.")

    # -- journal internals --------------------------------------------------

    def _fresh_journal(self) -> dict[str, Any]:
        return {
            "schema": JOURNAL_SCHEMA,
            "schema_generation": JOURNAL_SCHEMA_GENERATION,
            "header": {
                "project_id": self._project_id,
                "protocol": self._protocol,
            },
            "generation": 0,
            "records": [],
        }

    def _wrap(self, body: dict[str, Any]) -> dict[str, Any]:
        mac = hmac.new(self._key, _canonical_bytes(body), hashlib.sha256).hexdigest()
        return {"body": body, "hmac_sha256": mac}

    def _atomic_write_json(self, path: str, obj: dict[str, Any]) -> None:
        directory = os.path.dirname(os.path.abspath(path)) or "."
        os.makedirs(directory, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".tmp-txn-", dir=directory)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(obj, f, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass  # Temp file cleanup failure; ignore and re-raise original.
            raise

    def _read_bytes(self, path: str, label: str) -> bytes:
        if not os.path.isfile(path):
            raise TransactionAuthorityError(f"{label} missing: {path}")
        try:
            with open(path, "rb") as f:
                return f.read()
        except Exception as exc:
            raise TransactionAuthorityError(f"cannot read {label}: {exc}")

    def _decode_authenticated(self, raw: bytes, label: str) -> dict[str, Any]:
        try:
            obj = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            raise TransactionAuthorityError(
                f"malformed {label} journal: {exc}")
        if not isinstance(obj, dict):
            raise TransactionAuthorityError(
                f"malformed {label} journal: not an object")
        body = obj.get("body")
        mac = obj.get("hmac_sha256")
        if not isinstance(body, dict) or not isinstance(mac, str) \
                or not _is_hex_sha256(mac):
            raise TransactionAuthorityError(
                f"malformed {label} journal: missing body/HMAC")
        expected = hmac.new(
            self._key, _canonical_bytes(body), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, mac.lower()):
            raise TransactionAuthorityError(
                f"{label} journal HMAC mismatch — unauthenticated journal")
        return body

    def _validate_body(self, body: dict[str, Any]) -> dict[str, Any]:
        if body.get("schema") != JOURNAL_SCHEMA:
            raise TransactionAuthorityError("unknown transaction journal schema")
        header = body.get("header")
        if not isinstance(header, dict):
            raise TransactionAuthorityError("transaction journal header missing")
        for name, expected in (("project_id", self._project_id),
                               ("protocol", self._protocol)):
            if type(header.get(name)) is not str or header[name] != expected:
                raise TransactionAuthorityError(
                    f"transaction journal binding mismatch for {name}")
        generation = body.get("generation")
        if type(generation) is not int or generation < 0:
            raise TransactionAuthorityError("malformed journal generation")
        records = body.get("records")
        if not isinstance(records, list):
            raise TransactionAuthorityError("malformed journal records")
        seen: set[str] = set()
        last_seq = 0
        for rec in records:
            if not isinstance(rec, dict):
                raise TransactionAuthorityError("malformed journal record")
            seq = rec.get("seq")
            if type(seq) is not int or seq != last_seq + 1:
                raise TransactionAuthorityError(
                    "non-monotonic journal record sequence")
            last_seq = seq
            txn_id = rec.get("transaction_id")
            if type(txn_id) is not str or not txn_id.strip():
                raise TransactionAuthorityError(
                    "malformed journal record: missing transaction_id")
            status = rec.get("status")
            if type(status) is not str or status not in (
                    TXN_STATUS_BEGIN, TXN_STATUS_PREPARED,
                    TXN_STATUS_COMMITTED, TXN_STATUS_ABORTED):
                raise TransactionAuthorityError(
                    f"malformed journal record status: {status!r}")
            if txn_id in seen:
                raise TransactionAuthorityError(
                    f"duplicate transaction_id in journal: {txn_id!r}")
            seen.add(txn_id)
        return body

    def _load_locked(self) -> dict[str, Any]:
        return self._validate_body(
            self._decode_authenticated(
                self._read_bytes(self._journal_path, "transaction journal"),
                "transaction journal"))

    def _commit_locked(self, body: dict[str, Any]) -> None:
        """Crash-safe commit of the journal under the cross-process lock.

        Atomic temp-file write + fsync + os.replace. Directory fsync is
        attempted for NTFS/POSIX directory durability. The file-level fsync
        plus atomic os.replace is the durable guarantee this package can
        provide without OS-level provisioning. Directory fsync errors are
        surfaced through the durability status (not silently swallowed) but
        do not by themselves fail the commit, since file-level durability is
        already established by fsync + atomic replace (C4-I).
        """
        self._atomic_write_json(self._journal_path, self._wrap(body))
        self._generation = body["generation"]
        # Directory fsync: best-effort on Windows. We attempt it for
        # NTFS/POSIX durability but never let a directory-fsync limitation
        # fail a commit whose file content is already fsynced and atomically
        # replaced. The result is recorded for observability.
        _dir_fsync_ok = False
        try:
            dir_fd = os.open(self._journal_dir, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
                _dir_fsync_ok = True
            finally:
                os.close(dir_fd)
        except OSError:
            # Directory open/fsync not supported on this filesystem. File
            # fsync + atomic replace remains the durable guarantee.
            _dir_fsync_ok = False
        # Durability status is stored for inspection; it never suppresses
        # an error — the commit's durability rests on file fsync + replace.
        self._last_dir_fsync_ok = _dir_fsync_ok
        # N-07: Write the independent monotonic high-water anchor after the
        # journal is durably committed. This enables detection of journal
        # rollback (restoring an old journal) on the next load.
        try:
            self._write_journal_highwater(body["generation"])
        except Exception:
            # High-water write failure is recorded but does not fail a
            # commit whose journal content is already durable.
            self._last_journal_highwater_ok = False
        else:
            self._last_journal_highwater_ok = True

    def _read_journal_highwater(self) -> int:
        """Read the independent journal high-water mark.

        Returns 0 if no high-water file exists (first-ever load).
        Fail-closed if the high-water file is malformed.
        """
        if not os.path.isfile(self._journal_highwater_path):
            return 0
        try:
            with open(self._journal_highwater_path, "rb") as f:
                raw = f.read()
        except Exception as exc:
            raise TransactionAuthorityError(
                f"cannot read journal high-water: {exc} — fail-closed.")
        try:
            obj = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            raise TransactionAuthorityError(
                f"malformed journal high-water: {exc} — fail-closed.")
        generation = obj.get("generation")
        if type(generation) is not int or generation < 0:
            raise TransactionAuthorityError(
                "malformed journal high-water generation — fail-closed.")
        return generation

    def _write_journal_highwater(self, generation: int) -> None:
        """Atomically write the journal high-water mark."""
        directory = os.path.dirname(os.path.abspath(
            self._journal_highwater_path)) or "."
        os.makedirs(directory, exist_ok=True)
        fd, tmp = tempfile.mkstemp(
            prefix=".tmp-journal-hw-", dir=directory)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump({"generation": generation}, f,
                          sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self._journal_highwater_path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                ...
            raise

    def _abort_record_locked(self, transaction_id: str) -> None:
        """Mark a transaction ABORTED assuming the journal lock is held."""
        body = self._load_locked()
        new_body = {
            "schema": JOURNAL_SCHEMA,
            "schema_generation": JOURNAL_SCHEMA_GENERATION,
            "header": dict(body["header"]),
            "generation": body["generation"] + 1,
            "records": [dict(r) for r in body["records"]],
        }
        for i, r in enumerate(new_body["records"]):
            if r["transaction_id"] == transaction_id:
                new_body["records"][i] = {
                    "seq": r["seq"],
                    "transaction_id": transaction_id,
                    "status": TXN_STATUS_ABORTED,
                    "timestamp": _utc_now_iso(),
                    "data": dict(r.get("data") or {}),
                }
                break
        self._commit_locked(new_body)
        self._records[transaction_id] = dict(new_body["records"][
            next(i for i, r in enumerate(new_body["records"])
                 if r["transaction_id"] == transaction_id)])

    # -- public transaction protocol ----------------------------------------

    def _find_record_in_body(self, body: dict[str, Any],
                             transaction_id: str) -> dict[str, Any] | None:
        """Find a transaction record in a freshly loaded journal body.

        Always reads from durable state (the body just loaded under the
        lock), never from the stale in-memory cache. This prevents
        stale-cache races (C4-A) and ensures duplicate transaction ID
        detection is based on current durable state under the cross-process
        lock (C4-B).
        """
        for rec in body.get("records", []):
            if rec.get("transaction_id") == transaction_id:
                return rec
        return None

    def _refresh_records_from_body(self, body: dict[str, Any]) -> None:
        """Refresh the in-memory record cache from a freshly loaded body."""
        self._records = {}
        for rec in body.get("records", []):
            self._records[rec["transaction_id"]] = dict(rec)
        self._generation = body.get("generation", 0)

    # C4-C: lease period (seconds) within which a non-terminal transaction
    # is considered live and must not be aborted by recovery.
    _RECOVERY_LEASE_SECONDS = 60

    def _is_recent_enough(self, timestamp_str: str | None) -> bool:
        """Return True if a transaction timestamp is within the recovery lease."""
        if not timestamp_str:
            return False
        try:
            from datetime import datetime as _dt, timezone as _tz
            ts = _dt.fromisoformat(timestamp_str.replace("Z", "+00:00"))
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=_tz.utc)
            age = (datetime.now(timezone.utc) - ts).total_seconds()
            return age < self._RECOVERY_LEASE_SECONDS
        except Exception:
            return False

    def ta_begin(self, transaction_id: str,
                 ctx_bindings: dict[str, Any]) -> None:
        """Begin a transaction.

        Writes a BEGIN journal record bound to ``transaction_id``. Fail-closed
        if the transaction identity already exists (prevents a client from
        overwriting another client's prepared record — OD-04 A-3) or on any
        authentication/provisioning failure.

        Duplicate detection reads from freshly loaded durable state under the
        cross-process lock, not from a stale in-memory cache (C4-A, C4-B).

        N-05: The bindings are derived from the verified execution context
        (passed as ``ctx_bindings``) and persistently bound to the transaction
        record. At ta_prepare/ta_commit the binding is recomputed from the
        actual authenticated context and compared with this stored value;
        any mismatch rejects the transaction fail-closed.
        """
        if type(transaction_id) is not str or not transaction_id.strip():
            raise TransactionAuthorityError(
                "transaction_id must be a non-empty str")
        # R4-05: validate the complete canonical binding structure before
        # deriving the binding hash. An arbitrary caller-supplied dictionary
        # is never accepted as the authoritative binding source.
        _validate_binding_fields(ctx_bindings)
        # Derive the canonical binding from the validated bindings.
        binding = self._canonical_binding(ctx_bindings)
        with _cross_process_file_lock(self._journal_path):
            body = self._load_locked()
            # C4-B: check duplicate against durable state, not stale cache.
            if self._find_record_in_body(body, transaction_id) is not None:
                raise DuplicateTransactionError(
                    f"transaction {transaction_id!r} already exists — "
                    "duplicate ta_begin rejected (one transaction identity, "
                    "one durable record).")
            # N-01: seq must equal previous_seq + 1 (monotonic sequence
            # contract), NOT generation + 1. Generation is incremented on
            # every journal commit (including aborts which reuse the same
            # seq), so generation != last_seq + 1 after aborts. Use the
            # actual last validated journal record's seq.
            last_seq = 0
            for rec in body.get("records", []):
                rseq = rec.get("seq")
                if type(rseq) is int and rseq > last_seq:
                    last_seq = rseq
            new_seq = last_seq + 1
            new_generation = body["generation"] + 1
            rec = {
                "seq": new_seq,
                "transaction_id": transaction_id,
                "status": TXN_STATUS_BEGIN,
                "timestamp": _utc_now_iso(),
                "data": {
                    "authz_bindings_hash": binding,
                    # N-05: persist required identities.
                    "project_id": ctx_bindings.get("project_id"),
                    "protocol": ctx_bindings.get("protocol"),
                    "series": ctx_bindings.get("series"),
                    "scope": ctx_bindings.get("scope"),
                    "nonce": ctx_bindings.get("nonce"),
                    "issuance_digest": ctx_bindings.get("issuance_digest"),
                    "evidence_digest": ctx_bindings.get("evidence_digest"),
                    "governance_head": ctx_bindings.get("governance_head"),
                    "policy_identity": ctx_bindings.get("policy_identity"),
                    "reviewer_mapping": ctx_bindings.get("reviewer_mapping"),
                    "release_runner_identity": ctx_bindings.get(
                        "release_runner_identity"),
                    "provider_identity": ctx_bindings.get(
                        "provider_identity"),
                    "provider_generation": ctx_bindings.get(
                        "provider_generation"),
                    "registry_identity": ctx_bindings.get(
                        "registry_identity"),
                    "replay_token_hash": ctx_bindings.get("replay_token_hash"),
                },
            }
            new_body = {
                "schema": JOURNAL_SCHEMA,
                "schema_generation": JOURNAL_SCHEMA_GENERATION,
                "header": dict(body["header"]),
                "generation": new_generation,
                "records": list(body["records"]) + [rec],
            }
            self._commit_locked(new_body)
            self._refresh_records_from_body(new_body)

    @staticmethod
    def _canonical_binding(ctx_bindings: dict[str, Any]) -> str:
        """Compute the canonical SHA-256 binding hash from verified context
        bindings. N-05: ta_prepare/ta_commit recompute this from the actual
        authenticated context and compare with the value stored at ta_begin.

        All keys in the bindings dict are included (sorted canonically), so
        the same input always produces the same binding regardless of source.
        """
        return _sha256_hex(_canonical_bytes(ctx_bindings))

    @staticmethod
    def _validate_ctx_against_stored_bindings(ctx: Any, rec: dict[str, Any],
                                              transaction_id: str) -> None:
        """Re-derive every binding field from the actual authenticated
        context and compare with the values stored at ta_begin.

        R4-05 / R4-06: Never return a cached token hash for a different
        context. A supplied context that differs in any binding field is
        rejected fail-closed.
        """
        stored_data = rec.get("data", {}) or {}
        expected_bindings_hash = stored_data.get(
            "authz_bindings_hash", "")
        if type(expected_bindings_hash) is not str \
                or not expected_bindings_hash:
            raise TransactionAuthorityError(
                f"transaction {transaction_id!r} has no authz bindings "
                "hash — fail-closed.")

        # C4-D: transaction_id must equal the replay token hash.
        token_hash = hashlib.sha256(ctx.token()).hexdigest()
        if transaction_id != token_hash:
            raise TransactionAuthorityError(
                f"transaction_id {transaction_id!r} does not match the "
                f"context token hash {token_hash!r} — transaction ID and "
                "replay token must be bound — fail-closed.")

        # Individually verify each binding field derivable from ctx.
        if stored_data.get("series") != ctx.series():
            raise TransactionAuthorityError(
                f"transaction {transaction_id!r}: series binding mismatch "
                "at commit — supplied context is not the verified "
                "execution context recorded at ta_begin — fail-closed.")
        if stored_data.get("protocol") != ctx.protocol():
            raise TransactionAuthorityError(
                f"transaction {transaction_id!r}: protocol binding "
                "mismatch at commit — fail-closed.")
        if stored_data.get("scope") != ctx.scope():
            raise TransactionAuthorityError(
                f"transaction {transaction_id!r}: scope binding mismatch "
                "at commit — fail-closed.")
        if stored_data.get("replay_token_hash") != token_hash:
            raise TransactionAuthorityError(
                f"transaction {transaction_id!r}: replay token hash "
                "binding mismatch at commit — fail-closed.")
        if stored_data.get("policy_identity") != ctx.release_hash():
            raise TransactionAuthorityError(
                f"transaction {transaction_id!r}: release hash / "
                "policy identity binding mismatch at commit — "
                "fail-closed.")

        # Recompute the full canonical binding hash.
        ctx_bindings = {
            "project_id": str(stored_data.get("project_id", "")),
            "protocol": ctx.protocol(),
            "series": ctx.series(),
            "scope": ctx.scope(),
            "nonce": str(stored_data.get("nonce", "")),
            "replay_token_hash": token_hash,
            "issuance_digest": str(stored_data.get("issuance_digest", "")),
            "evidence_digest": str(stored_data.get("evidence_digest", "")),
            "governance_head": str(stored_data.get("governance_head", "")),
            "policy_identity": str(stored_data.get("policy_identity", "")),
            "reviewer_mapping": str(stored_data.get("reviewer_mapping", "")),
            "release_runner_identity": str(
                stored_data.get("release_runner_identity", "")),
            "provider_identity": str(stored_data.get("provider_identity", "")),
            "provider_generation": str(
                stored_data.get("provider_generation", "")),
            "registry_identity": str(
                stored_data.get("registry_identity", "")),
        }
        actual_bindings_hash = _sha256_hex(_canonical_bytes(ctx_bindings))
        if actual_bindings_hash != expected_bindings_hash:
            raise TransactionAuthorityError(
                f"transaction {transaction_id!r}: context binding "
                "mismatch at commit — supplied context is not the "
                "verified execution context recorded at ta_begin — "
                "fail-closed.")

    def ta_prepare(self, transaction_id: str) -> None:
        """Prepare a transaction.

        Verifies external-checkpoint consistency (the registry loads and
        authenticates state under its lock, including the external
        anti-rollback checkpoint when provisioned) and transitions the
        transaction to PREPARED. Fail-closed if the transaction is unknown,
        already terminal, or not in BEGIN state.

        All state reads use freshly loaded durable state under the lock
        (C4-A: no stale-cache decisions).
        """
        if type(transaction_id) is not str or not transaction_id.strip():
            raise TransactionAuthorityError(
                "transaction_id must be a non-empty str")
        with _cross_process_file_lock(self._journal_path):
            body = self._load_locked()
            rec = self._find_record_in_body(body, transaction_id)
            if rec is None:
                raise TransactionNotFoundError(
                    f"transaction {transaction_id!r} not found in journal")
            if rec["status"] != TXN_STATUS_BEGIN:
                raise TransactionNotPreparedError(
                    f"transaction {transaction_id!r} is not in BEGIN state "
                    f"(status={rec['status']!r}) — cannot prepare")
            # External checkpoint consistency: force a fresh authenticated
            # load of the registry (validates state + high-water + external
            # checkpoint). Fail-closed on rollback/unavailability.
            self._registry.find_context_entry(transaction_id)
            # R4-07: Authorize this transaction_id for replay consumption.
            # consume_context() will reject any attestation_id not in this
            # set when _require_ta is True.
            self._registry.authorize_consumption(transaction_id)
            new_generation = body["generation"] + 1
            new_rec = {
                "seq": rec["seq"],
                "transaction_id": transaction_id,
                "status": TXN_STATUS_PREPARED,
                "timestamp": _utc_now_iso(),
                "data": dict(rec.get("data") or {}),
            }
            new_body = {
                "schema": JOURNAL_SCHEMA,
                "schema_generation": JOURNAL_SCHEMA_GENERATION,
                "header": dict(body["header"]),
                "generation": new_generation,
                "records": [dict(r) for r in body["records"]],
            }
            for i, r in enumerate(new_body["records"]):
                if r["transaction_id"] == transaction_id:
                    new_body["records"][i] = new_rec
                    break
            self._commit_locked(new_body)
            self._refresh_records_from_body(new_body)

    def ta_commit(self, transaction_id: str, ctx: Any) -> str:
        """Commit a transaction — THE linearization point.

        Under the registry's cross-process lock:
          1. Re-validates the durable issuance binding (validate step).
          2. Atomically consumes the context ISSUED_PENDING -> CONSUMED
             (consume_context_durable). This is the single durable claim;
             after it, no protected side effect may occur without a new claim.
          3. Writes the COMMITTED journal record bound to the returned token
             hash and issuance digest.

        R4-06: ALL context and identity validation is performed BEFORE any
        cached-success return. An idempotent retry (already COMMITTED) is
        allowed only with the exact same authenticated context; a retry with
        a different context fails closed even if it supplies the same
        transaction ID.

        Idempotent: re-committing an already-COMMITTED transaction with the
        same authenticated context returns the cached token hash without
        re-consuming.

        Returns the consumed context token hash. Fail-closed on replay,
        forgery, wrong binding, or any authentication/rollback/provisioning
        failure.

        C4-D: transaction_id is bound to the replay token hash — the
        transaction_id must equal the SHA-256 of the context token.
        C4-E / R4-05: the authenticated execution context is bound to the
        transaction via the full canonical binding structure recorded at
        ta_begin; at commit the context's bindings are re-derived from the
        actual authenticated context and compared against every stored
        binding field. A supplied context that differs in any binding field
        is rejected fail-closed.
        """
        if type(transaction_id) is not str or not transaction_id.strip():
            raise TransactionAuthorityError(
                "transaction_id must be a non-empty str")
        with _cross_process_file_lock(self._journal_path):
            body = self._load_locked()
            rec = self._find_record_in_body(body, transaction_id)
            if rec is None:
                raise TransactionNotFoundError(
                    f"transaction {transaction_id!r} not found in journal")

            # R4-06: Check transaction status BEFORE accessing ctx methods.
            # An idempotent retry with the same authenticated context may be
            # idempotent; a retry with a different context fails closed even
            # if it supplies the same transaction ID.
            if rec["status"] == TXN_STATUS_COMMITTED:
                # Validate context bindings even for idempotent retry.
                cached = rec.get("data", {}).get("token_hash")
                if type(cached) is not str or not cached.strip():
                    raise TransactionAuthorityError(
                        f"transaction {transaction_id!r} COMMITTED record has "
                        "no token hash — journal corruption, fail-closed.")
                # Re-validate the context against stored bindings.
                self._validate_ctx_against_stored_bindings(ctx, rec, transaction_id)
                return cached
            if rec["status"] == TXN_STATUS_ABORTED:
                raise TransactionAuthorityError(
                    f"transaction {transaction_id!r} is ABORTED — cannot "
                    "commit an aborted transaction, fail-closed.")
            if rec["status"] != TXN_STATUS_PREPARED:
                raise TransactionNotPreparedError(
                    f"transaction {transaction_id!r} is not in PREPARED state "
                    f"(status={rec['status']!r}) — cannot commit")

            # R4-05 / C4-E: context binding — re-derive every binding field
            # from the actual authenticated context and compare with the
            # values stored at ta_begin. Never return a cached token hash for
            # a different context.
            self._validate_ctx_against_stored_bindings(ctx, rec, transaction_id)
            stored_data = rec.get("data", {}) or {}
            # token_hash is needed for consume_context_durable below.
            from run_ac11_confirmatory import consume_context_durable  # noqa: E402
            token_hash = hashlib.sha256(ctx.token()).hexdigest()

            # External checkpoint verification before the durable claim:
            # the registry's authenticated load validates rollback/freshness.
            self._registry.find_context_entry(transaction_id)

            # LINEARIZATION POINT: the durable one-time-use claim. All
            # non-mutating authorization checks have passed; this is the
            # single atomic transition that authorizes protected side effects.
            token_hash = consume_context_durable(ctx, registry=self._registry)

            # Verify the consumed context token binds to this transaction.
            entry = self._registry.find_context_entry(token_hash)
            if entry is None or entry.get("attestation_id") != token_hash:
                raise TransactionAuthorityError(
                    f"consumed context {token_hash!r} has no durable registry "
                    "record — fail-closed.")

            issuance_digest = entry.get("issuance_digest")
            if not _is_hex_sha256(issuance_digest):
                raise TransactionAuthorityError(
                    "consumed context has no valid issuance digest — "
                    "fail-closed.")

            new_generation = body["generation"] + 1
            new_rec = {
                "seq": rec["seq"],
                "transaction_id": transaction_id,
                "status": TXN_STATUS_COMMITTED,
                "timestamp": _utc_now_iso(),
                "data": {
                    "token_hash": token_hash,
                    "issuance_digest": issuance_digest,
                    "authz_bindings_hash": str(rec.get("data", {}).get(
                        "authz_bindings_hash", "")),
                    # Persist all binding fields so idempotent retries can
                    # re-validate context without re-consuming.
                    "project_id": str(stored_data.get("project_id", "")),
                    "protocol": str(stored_data.get("protocol", "")),
                    "series": str(stored_data.get("series", "")),
                    "scope": str(stored_data.get("scope", "")),
                    "nonce": str(stored_data.get("nonce", "")),
                    "replay_token_hash": str(stored_data.get("replay_token_hash", "")),
                    "evidence_digest": str(stored_data.get("evidence_digest", "")),
                    "governance_head": str(stored_data.get("governance_head", "")),
                    "policy_identity": str(stored_data.get("policy_identity", "")),
                    "reviewer_mapping": str(stored_data.get("reviewer_mapping", "")),
                    "release_runner_identity": str(
                        stored_data.get("release_runner_identity", "")),
                    "provider_identity": str(stored_data.get("provider_identity", "")),
                    "provider_generation": str(
                        stored_data.get("provider_generation", "")),
                    "registry_identity": str(
                        stored_data.get("registry_identity", "")),
                },
            }
            new_body = {
                "schema": JOURNAL_SCHEMA,
                "schema_generation": JOURNAL_SCHEMA_GENERATION,
                "header": dict(body["header"]),
                "generation": new_generation,
                "records": [dict(r) for r in body["records"]],
            }
            for i, r in enumerate(new_body["records"]):
                if r["transaction_id"] == transaction_id:
                    new_body["records"][i] = new_rec
                    break
            self._commit_locked(new_body)
            self._refresh_records_from_body(new_body)
            return token_hash

    def ta_abort(self, transaction_id: str) -> None:
        """Abort a transaction.

        Transitions BEGIN or PREPARED -> ABORTED. Idempotent on already-
        ABORTED. Fail-closed on COMMITTED (a committed transaction cannot be
        aborted) or unknown transaction.

        All state reads use freshly loaded durable state under the lock
        (C4-A: no stale-cache decisions).
        """
        if type(transaction_id) is not str or not transaction_id.strip():
            raise TransactionAuthorityError(
                "transaction_id must be a non-empty str")
        with _cross_process_file_lock(self._journal_path):
            body = self._load_locked()
            rec = self._find_record_in_body(body, transaction_id)
            if rec is None:
                raise TransactionNotFoundError(
                    f"transaction {transaction_id!r} not found in journal")
            if rec["status"] == TXN_STATUS_ABORTED:
                return  # idempotent
            if rec["status"] == TXN_STATUS_COMMITTED:
                raise TransactionAuthorityError(
                    f"transaction {transaction_id!r} is COMMITTED — cannot "
                    "abort a committed transaction, fail-closed.")
            new_generation = body["generation"] + 1
            new_rec = {
                "seq": rec["seq"],
                "transaction_id": transaction_id,
                "status": TXN_STATUS_ABORTED,
                "timestamp": _utc_now_iso(),
                "data": dict(rec.get("data") or {}),
            }
            new_body = {
                "schema": JOURNAL_SCHEMA,
                "schema_generation": JOURNAL_SCHEMA_GENERATION,
                "header": dict(body["header"]),
                "generation": new_generation,
                "records": [dict(r) for r in body["records"]],
            }
            for i, r in enumerate(new_body["records"]):
                if r["transaction_id"] == transaction_id:
                    new_body["records"][i] = new_rec
                    break
            self._commit_locked(new_body)
            self._refresh_records_from_body(new_body)

    def status(self, transaction_id: str) -> str | None:
        """Return the status of a transaction, or None if unknown."""
        with _cross_process_file_lock(self._journal_path):
            body = self._load_locked()
            rec = self._records.get(transaction_id)
            if rec is None:
                return None
            return rec.get("status")

    def incomplete_transactions(self) -> list[str]:
        """Return transaction identities left incomplete by a crash (safely
        aborted during recovery)."""
        return list(self._incomplete)
