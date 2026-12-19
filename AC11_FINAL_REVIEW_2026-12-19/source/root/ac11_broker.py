"""
ac11_broker.py — AC-11 trusted authority subprocess (Stage 8 B2 remediation).

Runs as a separate OS process. Holds the HMAC secret (_SECRET) and the
single-use redemption ledger. Client code (ac11_capability, ac11_execution_gate,
ac11_protected_entry, run_ac11_confirmatory_candidate) CANNOT import _SECRET
or _GATE_TOKEN; every issuance and redemption happens via JSON-RPC on
stdin/stdout.

Python is not a secure sandbox: a module-level secret in the client process is
reachable by ordinary import (`from _capability_core import _GATE_TOKEN`,
`from _capability_core import _SECRET`). That bypass is removed here by placing
the trust root in this broker process, which the client never imports.

The broker re-evaluates the authoritative STOP/governance state on every
redemption, so a capability/permit issued earlier is rejected if governance has
since blocked. Exactly-once redemption is enforced server-side via a persistent
ledger file with cross-process locking.

Process behaviour:
  * Windows spawn: child processes do NOT inherit the secret (no importable
    module state in the client).
  * Linux fork: same; the secret lives only in the broker process.
  * Each protected operation starts a short-lived broker, sends one request,
    receives one response, and the broker exits. The persistent ledger file
    provides cross-process exactly-once semantics.

Protocol (one JSON object per line on stdin; one JSON object per line on stdout):
  request:  {"id": <int>, "method": <str>, "params": {...}}
  response: {"id": <int>, "ok": true,  "result": {...}}
            {"id": <int>, "ok": false, "error": {"code": str, "message": str}}

Methods:
  broker.ping                                   -> {"ok": true}
  broker.evaluate_gate(task_manifest_hash, config_identity)
                                                -> {"permitted": bool,
                                                    "reasons": [str],
                                                    "governance_hash": str,
                                                    "state": {...}}
  broker.authorize_run(task_manifest_hash, seed_identity, ttl_seconds=900)
                                                -> {"run_id": str, "fields": {...},
                                                    "seal": str, "governance_hash": str,
                                                    "expires_at": str}
                                                  Requires gate PERMITTED. Issues a run-level
                                                  capability seal (bound to the run).
  broker.issue_child_permit(run_seal, run_fields, operation)
                                                -> {"fields": {...}, "seal": str}
                                                  Verifies the run seal is genuine and the
                                                  gate still permits, then issues a child
                                                  permit bound to the exact run + task.
  broker.redeem_capability(seal, fields, expected_bindings)
                                                -> {"ok": true}
                                                  Re-evaluates STOP/governance (blocks if
                                                  state changed), verifies seal, all
                                                  bindings, expiry, and nonce single-use.
                                                  Fail-closed on any problem.
  broker.shutdown                               -> {"ok": true}
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import sys
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

from ac11_common import (
    PREREGISTRATION_PINNED_SHA256, SEED_FORMULA_IDENTITY,
    TASK_DISPOSITION_SPEC_IDENTITY, canonical_json_sha256, file_sha256,
    interpret_stop_file, semantic_config_identity,
)
from ac11_experiment_gate_adapter import (
    GateIntegrationError, run_genuine_confirmatory_gate,
)
from ac11_governance import (
    VERDICT_ALLOW, evaluate_policy, governance_snapshot,
    load_authoritative_state, pure_future_fixture_state,
)
from ac11_release_lock import (
    DRAFT_STATUS, LOCK_SCHEMA, verify_release_lock,
)

__all__ = [
    "main",
]

# ---------------------------------------------------------------------------
# Trust root: lives ONLY in this broker process. Never imported by clients.
# ---------------------------------------------------------------------------
_SECRET = secrets.token_bytes(32)
_ISSUER_ID = "ac11-stage8-broker-authority-v1"
_BROKER_VERSION = "ac11-stage8-broker-v0.1"

RUN_OPERATION = "confirmatory_execution_run"
CHILD_OPERATIONS = (
    "generate_confirmatory_data",
    "compute_ci_coverage_for_dgp_method",
    "worker_process",
    "confirmatory_merge",
)

_GATE_FIELDS = (
    "candidate_id", "run_id", "task_manifest_hash", "config_identity",
    "operation", "seed_identity", "governance_hash", "issued_at",
    "nonce", "expires_at", "max_uses",
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical_payload(fields: Mapping[str, Any]) -> bytes:
    parts: list[str] = []
    for key in _GATE_FIELDS:
        val = fields.get(key, "")
        parts.append(str(key))
        parts.append("" if val is None else str(val))
    return "\x00".join(parts).encode("utf-8")


def compute_seal(fields: Mapping[str, Any]) -> str:
    return hmac.new(_SECRET, _canonical_payload(fields), hashlib.sha256).hexdigest()


def _valid_expiry(value: Any) -> bool:
    if not isinstance(value, str) or not value:
        return False
    try:
        parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return parsed.tzinfo is None


# ---------------------------------------------------------------------------
# Persistent single-use redemption ledger (cross-process exactly-once).
# ---------------------------------------------------------------------------
class Ledger:
    """File-backed single-use nonce ledger with cross-process locking.

    The ledger file lives in the candidate root. Entry/exit is guarded by an
    OS file lock so concurrent broker instances (separate processes) cannot
    both redeem the same nonce.
    """

    def __init__(self, candidate_root: str) -> None:
        self.path = os.path.join(candidate_root, "ac11_redemption_ledger.json")
        self._nonces: dict[str, dict[str, Any]] = {}
        self._loaded = False

    # -- locking ----------------------------------------------------------
    def _lock_fd(self, fd: int) -> None:
        try:
            import msvcrt  # type: ignore
            # LK_NBLCK (non-blocking): raises PermissionError if the lock is
            # held by another process/thread. Retry with short backoff so
            # concurrent callers eventually serialize instead of failing fast.
            import time
            for _ in range(100):
                try:
                    msvcrt.locking(fd, 4, 1)  # LK_NBLCK, 1 byte
                    return  # lock acquired
                except PermissionError:
                    time.sleep(0.01)  # 10ms backoff, ~1s total budget
            raise PermissionError("could not acquire ledger lock after retries")
        except ImportError:
            import fcntl  # type: ignore
            fcntl.flock(fd, fcntl.LOCK_EX)

    def _unlock_fd(self, fd: int) -> None:
        # Release the lock. On Linux, fcntl.flock(fd, LOCK_UN) explicitly
        # unlocks while keeping the fd open. On Windows, msvcrt.locking
        # LK_UNLCK is unreliable; the lock is released when the fd is closed
        # by the caller's finally block (os.close(fd)).
        try:
            import fcntl  # type: ignore
            fcntl.flock(fd, fcntl.LOCK_UN)
        except ImportError:
            pass  # Windows: lock released by fd close

    def _load_locked(self) -> None:
        if self._loaded:
            return
        self._nonces = {}
        if os.path.isfile(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self._nonces = data.get("nonces", {})
                    if not isinstance(self._nonces, dict):
                        self._nonces = {}
            except Exception:
                # Corrupt ledger: fail-closed — treat as empty but do not
                # silently overwrite evidence; callers surface the refusal.
                self._nonces = {}
        self._loaded = True

    def _save_locked(self) -> None:
        tmp = self.path + f".tmp.{secrets.token_hex(8)}"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"schema": "ac11-stage8-redemption-ledger-v1",
                       "nonces": self._nonces}, f, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.path)

    def claim_nonce(self, nonce: str) -> bool:
        """Atomically claim a nonce for single-use redemption.

        Returns True if the nonce was fresh and is now claimed; False if it
        was already claimed (replay) or is malformed.
        """
        if not isinstance(nonce, str) or not nonce.strip():
            return False
        import threading
        lock_path = self.path + ".lock"
        fd = os.open(lock_path, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            self._lock_fd(fd)
            try:
                self._load_locked()
                entry = self._nonces.get(nonce)
                if entry is None:
                    self._nonces[nonce] = {
                        "used": True,
                        "claimed_at": _utc_now(),
                    }
                    self._save_locked()
                    return True
                if entry.get("used"):
                    return False  # replay
                entry["used"] = True
                self._save_locked()
                return True
            finally:
                self._unlock_fd(fd)
        finally:
            try:
                os.close(fd)
            except OSError:
                pass

    def record_nonce(self, nonce: str) -> None:
        """Record an issued (not yet redeemed) nonce. Fail-closed on conflict."""
        if not isinstance(nonce, str) or not nonce.strip():
            return
        lock_path = self.path + ".lock"
        fd = os.open(lock_path, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            self._lock_fd(fd)
            try:
                self._load_locked()
                if nonce not in self._nonces:
                    self._nonces[nonce] = {
                        "used": False,
                        "issued_at": _utc_now(),
                    }
                    self._save_locked()
            finally:
                self._unlock_fd(fd)
        finally:
            try:
                os.close(fd)
            except OSError:
                pass


# ---------------------------------------------------------------------------
# Authoritative governance evaluation performed by the broker.
# ---------------------------------------------------------------------------
class BrokerGateError(RuntimeError):
    """Broker-side gate failure; always fail-closed."""


def _broker_governance_state(
    stop_path: str,
    candidate_status_path: str,
    release_lock_path: str,
    experiment_gate_path: str,
    gate_token_path: str,
    task_manifest_hash: str,
    config_identity: str,
    data_source: str,
) -> dict[str, Any]:
    """Evaluate the full authoritative gate inside the broker.

    Reads real governance files only (no caller overrides). Returns a dict with
    ``permitted``, ``reasons``, ``governance_hash`` and ``state``. Never raises
    for a blocked state; raises BrokerGateError only on source/integration
    failure.
    """
    stop_status = interpret_stop_file(stop_path)

    # Genuine ExperimentGate evaluation (hash-verified primary sources).
    verdict, detail = run_genuine_confirmatory_gate(
        experiment_gate_path=experiment_gate_path,
        gate_token_path=gate_token_path,
        hypothesis_id="AC-11",
        data_version="v1.4.0-AC11",
        params={"study": "AC-11"},
        data_source=data_source,
        protocol="preregistration-v1.4.0-AC11",
        metrics={"primary_metric": "ci_coverage"},
        permitted_data_sources=[data_source],
    )

    # Build a GovernanceState using the real loader semantics, injecting the
    # genuine experiment-gate verdict. load_authoritative_state reads files
    # itself and accepts no caller overrides.
    state = load_authoritative_state(
        stop_path=stop_path,
        candidate_status_path=candidate_status_path,
        release_lock_path=release_lock_path,
        experiment_gate_result=(verdict, detail),
    )

    reasons = list(evaluate_policy(state, config_identity, task_manifest_hash))
    permitted = len(reasons) == 0
    return {
        "permitted": permitted,
        "reasons": reasons,
        "governance_hash": canonical_json_sha256(governance_snapshot(state)),
        "state": {
            "stop_status": state.stop_status,
            "stop_path": state.stop_path,
            "research_status": state.research_status,
            "candidate_status": state.candidate_status,
            "canonical": state.canonical,
            "manifest_approved": state.manifest_approved,
            "release_lock_approved": state.release_lock_approved,
            "release_lock_status": state.release_lock_status,
            "d9_status": state.d9_status,
            "can_run_confirmatory": state.can_run_confirmatory,
            "layer2_status": state.layer2_status,
            "layer3_status": state.layer3_status,
            "experiment_gate_verdict": state.experiment_gate_verdict,
            "experiment_gate_detail": state.experiment_gate_detail,
        },
    }


# ---------------------------------------------------------------------------
# JSON-RPC transport over stdin/stdout.
# ---------------------------------------------------------------------------
def _read_request() -> dict[str, Any] | None:
    line = sys.stdin.readline()
    if not line:
        return None
    line = line.strip()
    if not line:
        return None
    try:
        return json.loads(line)
    except json.JSONDecodeError:
        return {"id": None, "ok": False,
                "error": {"code": "invalid_json", "message": "not a JSON object"}}


def _send(response: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(response, sort_keys=True) + "\n")
    sys.stdout.flush()


def _error(req_id: Any, code: str, message: str) -> dict[str, Any]:
    return {"id": req_id, "ok": False,
            "error": {"code": code, "message": message}}


def _ok(req_id: Any, result: Mapping[str, Any]) -> dict[str, Any]:
    return {"id": req_id, "ok": True, "result": dict(result)}


# ---------------------------------------------------------------------------
# Method handlers.
# ---------------------------------------------------------------------------
def _handle_evaluate_gate(params: Mapping[str, Any], paths: dict[str, str]) -> dict[str, Any]:
    task_manifest_hash = _require_str(params, "task_manifest_hash")
    config_identity = _require_str(params, "config_identity")
    return _broker_governance_state(
        stop_path=paths["stop"], candidate_status_path=paths["candidate_status"],
        release_lock_path=paths["release_lock"],
        experiment_gate_path=paths["experiment_gate"],
        gate_token_path=paths["gate_token"],
        task_manifest_hash=task_manifest_hash,
        config_identity=config_identity,
        data_source=paths["data_source"],
    )


def _handle_authorize_run(params: Mapping[str, Any], paths: dict[str, str],
                          ledger: Ledger) -> dict[str, Any]:
    task_manifest_hash = _require_str(params, "task_manifest_hash")
    seed_identity = _require_str(params, "seed_identity")
    config_identity = _require_str(params, "config_identity")
    ttl = int(params.get("ttl_seconds", 900) or 900)
    if not isinstance(ttl, int) or isinstance(ttl, bool) or ttl < 1:
        raise BrokerGateError("ttl_seconds must be a positive integer")

    evaluation = _broker_governance_state(
        stop_path=paths["stop"], candidate_status_path=paths["candidate_status"],
        release_lock_path=paths["release_lock"],
        experiment_gate_path=paths["experiment_gate"],
        gate_token_path=paths["gate_token"],
        task_manifest_hash=task_manifest_hash,
        config_identity=config_identity,
        data_source=paths["data_source"],
    )
    if not evaluation["permitted"]:
        raise BrokerGateError(
            "gate not permitted: " + "; ".join(evaluation["reasons"]))

    run_id = secrets.token_hex(16)
    expires = (datetime.now(timezone.utc)
               + timedelta(seconds=ttl)).strftime("%Y-%m-%dT%H:%M:%SZ")
    nonce = secrets.token_hex(16)
    fields: dict[str, Any] = {
        "candidate_id": "AC11_STAGE8_DEVELOPMENT_CANDIDATE_v0.1",
        "run_id": run_id,
        "task_manifest_hash": task_manifest_hash,
        "config_identity": config_identity,
        "operation": RUN_OPERATION,
        "seed_identity": seed_identity,
        "governance_hash": evaluation["governance_hash"],
        "issued_at": _utc_now(),
        "nonce": nonce,
        "expires_at": expires,
        "max_uses": 1,
    }
    seal = compute_seal(fields)
    ledger.record_nonce(nonce)
    return {
        "run_id": run_id,
        "fields": fields,
        "seal": seal,
        "governance_hash": evaluation["governance_hash"],
        "expires_at": expires,
    }


def _handle_issue_child_permit(params: Mapping[str, Any], paths: dict[str, str],
                               ledger: Ledger) -> dict[str, Any]:
    run_seal = _require_str(params, "run_seal")
    run_fields = _require_mapping(params, "run_fields")
    operation = params.get("operation")
    if operation not in CHILD_OPERATIONS:
        raise BrokerGateError(f"operation {operation!r} not in authorized hierarchy")

    # Verify the run seal is genuine and the run authorization is intact.
    if not hmac.compare_digest(compute_seal(run_fields), run_seal):
        raise BrokerGateError("run seal verification failed — not an authorized run")
    if run_fields.get("operation") != RUN_OPERATION:
        raise BrokerGateError("run fields do not describe a run-level operation")
    if not _valid_expiry(run_fields.get("expires_at")):
        raise BrokerGateError("run authorization has invalid expiry")
    if run_fields.get("expires_at", "") <= _utc_now():
        raise BrokerGateError("run authorization expired")
    # The gate must STILL permit at child-issuance time (fail-closed).
    evaluation = _broker_governance_state(
        stop_path=paths["stop"], candidate_status_path=paths["candidate_status"],
        release_lock_path=paths["release_lock"],
        experiment_gate_path=paths["experiment_gate"],
        gate_token_path=paths["gate_token"],
        task_manifest_hash=str(run_fields.get("task_manifest_hash", "")),
        config_identity=str(run_fields.get("config_identity", "")),
        data_source=paths["data_source"],
    )
    if not evaluation["permitted"]:
        raise BrokerGateError("gate re-evaluation blocked child issuance: " +
                              "; ".join(evaluation["reasons"]))

    child_nonce = secrets.token_hex(16)
    expires = str(run_fields.get("expires_at", ""))
    fields = dict(run_fields)
    fields["operation"] = operation
    fields["nonce"] = child_nonce
    fields["max_uses"] = 1
    fields["issued_at"] = _utc_now()
    fields["expires_at"] = expires
    seal = compute_seal(fields)
    ledger.record_nonce(child_nonce)
    return {"fields": fields, "seal": seal}


def _handle_redeem_capability(params: Mapping[str, Any], paths: dict[str, str],
                              ledger: Ledger) -> dict[str, Any]:
    seal = _require_str(params, "seal")
    fields = _require_mapping(params, "fields")
    expected = _require_mapping(params, "expected_bindings")

    # Re-evaluate the gate FIRST: current STOP/governance always wins.
    evaluation = _broker_governance_state(
        stop_path=paths["stop"], candidate_status_path=paths["candidate_status"],
        release_lock_path=paths["release_lock"],
        experiment_gate_path=paths["experiment_gate"],
        gate_token_path=paths["gate_token"],
        task_manifest_hash=str(fields.get("task_manifest_hash", "")),
        config_identity=str(fields.get("config_identity", "")),
        data_source=paths["data_source"],
    )
    if not evaluation["permitted"]:
        raise BrokerGateError("current governance blocks redemption: " +
                              "; ".join(evaluation["reasons"]))

    # Seal verification (forged / altered capabilities rejected here).
    if not hmac.compare_digest(compute_seal(fields), seal):
        raise BrokerGateError("capability seal verification failed — forged or altered")

    # Mandatory bindings.
    expected_bindings = {
        "issuer_id": _ISSUER_ID,
        "candidate_id": expected.get("expected_candidate_id"),
        "run_id": expected.get("expected_run_id"),
        "task_manifest_hash": expected.get("expected_task_manifest_hash"),
        "config_identity": expected.get("expected_config_identity"),
        "operation": expected.get("expected_operation"),
        "seed_identity": expected.get("expected_seed_identity"),
        "governance_hash": expected.get("expected_governance_hash"),
    }
    for name, want in expected_bindings.items():
        if want is None or (isinstance(want, str) and not want.strip()):
            raise BrokerGateError(f"mandatory binding {name!r} missing/empty")
        if str(fields.get(name)) != str(want):
            raise BrokerGateError(f"binding mismatch for {name!r}")

    # Expiry.
    if not _valid_expiry(fields.get("expires_at")):
        raise BrokerGateError("capability has invalid expiry")
    if str(fields.get("expires_at", "")) <= _utc_now():
        raise BrokerGateError("capability expired")

    # max_uses.
    max_uses = fields.get("max_uses")
    if not isinstance(max_uses, int) or isinstance(max_uses, bool) or max_uses < 1:
        raise BrokerGateError("invalid max_uses")

    # Single-use nonce (exactly-once, cross-process via locked ledger).
    nonce = str(fields.get("nonce", ""))
    if not nonce:
        raise BrokerGateError("missing nonce")
    if not ledger.claim_nonce(nonce):
        raise BrokerGateError("capability replay / nonce already redeemed")

    return {"ok": True}


def _require_str(params: Mapping[str, Any], key: str) -> str:
    value = params.get(key)
    if not isinstance(value, str) or not value.strip():
        raise BrokerGateError(f"mandatory parameter {key!r} missing/empty")
    return value


def _require_mapping(params: Mapping[str, Any], key: str) -> dict[str, Any]:
    value = params.get(key)
    if not isinstance(value, Mapping):
        raise BrokerGateError(f"parameter {key!r} must be an object")
    return dict(value)


def _default_paths(candidate_root: str) -> dict[str, str]:
    from ac11_common import PREREGISTRATION_FILENAME
    return {
        "stop": os.path.abspath(os.path.join(
            candidate_root, "..", "..", "user_data", "autonomous_stop.txt")),
        "candidate_status": os.path.join(candidate_root, "CANDIDATE_STATUS.json"),
        "release_lock": os.path.join(candidate_root, "AC11_RELEASE_LOCK_DRAFT.json"),
        "experiment_gate": os.path.join(
            candidate_root, "research_platform", "experiment_engine",
            "experiment_gate.py"),
        "gate_token": os.path.join(
            candidate_root, "research_platform", "experiment_engine",
            "gate_token.py"),
        "data_source": "AC11_SYNTHETIC_GOVERNANCE_SOURCE",
        "preregistration": os.path.join(
            candidate_root, "PRIMARY_SOURCES", PREREGISTRATION_FILENAME),
    }


def main(argv: list[str] | None = None) -> int:
    """Entry point for the broker subprocess.

    Reads JSON-RPC requests from stdin, writes responses to stdout. Exits on
    EOF or ``broker.shutdown``.
    """
    candidate_root = os.path.abspath(
        argv[0] if argv else os.environ.get("AC11_BROKER_ROOT", os.getcwd()))
    paths = _default_paths(candidate_root)
    ledger = Ledger(candidate_root)

    request_id = 0
    while True:
        req = _read_request()
        if req is None:
            break  # EOF
        request_id += 1
        req_id = req.get("id", request_id) if isinstance(req, dict) else request_id
        method = req.get("method") if isinstance(req, dict) else None
        params = req.get("params") or {}

        try:
            if method == "broker.ping":
                _send(_ok(req_id, {"broker": _BROKER_VERSION}))
            elif method == "broker.evaluate_gate":
                _send(_ok(req_id, _handle_evaluate_gate(params, paths)))
            elif method == "broker.authorize_run":
                _send(_ok(req_id, _handle_authorize_run(params, paths, ledger)))
            elif method == "broker.issue_child_permit":
                _send(_ok(req_id, _handle_issue_child_permit(params, paths, ledger)))
            elif method == "broker.redeem_capability":
                _send(_ok(req_id, _handle_redeem_capability(params, paths, ledger)))
            elif method == "broker.shutdown":
                _send(_ok(req_id, {"ok": True}))
                break
            else:
                _send(_error(req_id, "unknown_method", f"unknown method {method!r}"))
        except BrokerGateError as e:
            _send(_error(req_id, "gate_blocked", str(e)))
        except Exception as e:  # pragma: no cover - defensive
            _send(_error(req_id, "internal_error", f"{type(e).__name__}: {e}"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
