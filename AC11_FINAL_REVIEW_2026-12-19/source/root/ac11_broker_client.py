"""
ac11_broker_client.py — thin client for the AC-11 trusted authority broker.

Starts the broker as a short-lived subprocess per protected operation and
communicates via JSON-RPC on stdin/stdout. The client module does NOT import
or expose _SECRET, _GATE_TOKEN, or any issuer secret: those live only inside
the broker process.

A normal import of this module provides NO way to mint a capability or permit:
issuance and redemption require a round-trip to the broker, which re-evaluates
the authoritative STOP/governance state on every redemption.

Designed to be safe under Windows spawn and Linux fork: no secrets are
serialized into child processes, and each broker instance holds its own secret
for its lifetime only.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from typing import Any, Mapping

__all__ = [
    "BrokerClient",
    "BrokerError",
    "BrokerBlocked",
]


class BrokerError(RuntimeError):
    """Broker transport or protocol failure."""


class BrokerBlocked(RuntimeError):
    """The broker refused the request (gate blocked / replay / forgery)."""


class BrokerClient:
    """Context-managed broker subprocess client.

    Usage::

        with BrokerClient(candidate_root) as broker:
            result = broker.request("broker.evaluate_gate", {...})

    The broker is started on entry and terminated on exit. Each request is a
    standalone JSON-RPC call; the broker is stateless between requests except
    for its persistent redemption ledger (cross-process exactly-once).
    """

    def __init__(self, candidate_root: str) -> None:
        self.candidate_root = os.path.abspath(candidate_root)
        self._proc: subprocess.Popen[str] | None = None
        self._request_id = 0

    # ------------------------------------------------------------------
    def __enter__(self) -> "BrokerClient":
        self.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def start(self) -> None:
        broker_path = os.path.join(self.candidate_root, "ac11_broker.py")
        if not os.path.isfile(broker_path):
            raise BrokerError(f"broker not found: {broker_path}")
        env = dict(os.environ)
        env["AC11_BROKER_ROOT"] = self.candidate_root
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        # Do NOT inherit any secrets: the broker generates its own.
        self._proc = subprocess.Popen(
            [sys.executable, broker_path],
            cwd=self.candidate_root,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if self._proc.stdin is None or self._proc.stdout is None:
            self.close()
            raise BrokerError("broker stdio could not be opened")

    def close(self) -> None:
        if self._proc is None:
            return
        try:
            if self._proc.stdin and not self._proc.stdin.closed:
                self._proc.stdin.write("{\"id\":0,\"method\":\"broker.shutdown\",\"params\":{}}\n")
                self._proc.stdin.flush()
                self._proc.stdin.close()
        except (OSError, ValueError):
            pass
        try:
            self._proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            try:
                self._proc.kill()
            except OSError:
                pass
        self._proc = None

    # ------------------------------------------------------------------
    def request(self, method: str, params: Mapping[str, Any] | None = None,
                timeout: float = 60.0) -> dict[str, Any]:
        """Send one JSON-RPC request and return the ``result`` on success.

        Raises BrokerBlocked when the broker returns ok:false with a
        gate_blocked/replay/forgery error, and BrokerError on transport or
        internal broker failure.
        """
        if self._proc is None or self._proc.stdin is None or self._proc.stdout is None:
            raise BrokerError("broker is not running")
        self._request_id += 1
        request = {"id": self._request_id, "method": method,
                   "params": dict(params or {})}
        assert self._proc.stdin is not None
        assert self._proc.stdout is not None
        try:
            self._proc.stdin.write(json.dumps(request, sort_keys=True) + "\n")
            self._proc.stdin.flush()
        except (OSError, ValueError) as e:
            raise BrokerError(f"broker request write failed: {e}") from e
        line = self._proc.stdout.readline()
        if not line:
            # Broker exited; surface any stderr for diagnosis.
            err = ""
            try:
                err = self._proc.stderr.read() if self._proc.stderr else ""
            except (OSError, ValueError):
                pass
            raise BrokerError(f"broker closed unexpectedly (exitcode="
                              f"{self._proc.poll()}): {err.strip()}")
        try:
            response = json.loads(line)
        except json.JSONDecodeError as e:
            raise BrokerError(f"broker returned invalid JSON: {e}") from e
        if not isinstance(response, dict) or response.get("id") != request["id"]:
            raise BrokerError("broker response id mismatch")
        if not response.get("ok", False):
            err = response.get("error", {}) or {}
            code = str(err.get("code", "error"))
            message = str(err.get("message", "broker refused"))
            if code == "gate_blocked":
                raise BrokerBlocked(message)
            raise BrokerBlocked(f"[{code}] {message}")
        return response.get("result", {})
